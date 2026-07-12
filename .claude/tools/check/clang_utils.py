#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
共享 libclang 封装层 — 为 C++ 代码检查工具提供统一的 AST 解析能力。

职责：
  本文件只做一件事：用 libclang 解析 C/C++ 代码，提取每个变量声明的
  类型信息和作用域信息。不包含任何命名规范的规则判断。

核心能力：
  1. ClangParser    — 调用 libclang 解析 .h/.cpp 生成 AST
  2. CursorWalker   — 遍历 AST 节点树，提取变量/函数/类声明
  3. ScopeResolver  — 判定变量属于哪个作用域 (类成员/全局/局部静态/局部)
  4. TypeResolver   — 从 clang.Type 推导类型的编码缩写 (i/cl/vec/str/up/sp/p...)

输出：
  所有变量声明 → list[VarDeclInfo]，每个 VarDeclInfo 包含：
    - 变量名、文件路径、行号
    - 作用域 (Scope 枚举)
    - 类型缩写信息 (TypeAbbrevInfo: type_abbrev + pointer_prefix)
    - 是否为 const / static 等

依赖: pip install clang (需要系统已安装 LLVM/libclang)

使用示例:
  from clang_utils import extract_var_decls
  decls = extract_var_decls("src/demo/demo.h")
  for d in decls:
      print(f"{d.name}: scope={d.scope}, expected_prefix={d.expected_prefix}")
"""

import os
import re
import sys
from enum import Enum, auto as _auto
from dataclasses import dataclass
from typing import Optional

import clang.cindex
from clang.cindex import CursorKind, TypeKind, StorageClass


# ============================================================================
# 常量映射表 — 所有命名规范中的类型→缩写映射
# ============================================================================

# 基础类型 → 缩写 (规范 §3.1)
# 同时覆盖 TypeKind 枚举名 和 实际 spelling (处理 int32_t 等 typedef)
BUILTIN_TYPE_ABBREV = {
    # --- 来自 TypeKind ---
    'BOOL':           'b',
    'CHAR_S':         'c',
    'SCHAR':          'c',
    'UCHAR':          'uc',
    'SHORT':          's',
    'USHORT':         'us',
    'INT':            'i',
    'UINT':           'ui',
    'LONG':           'l',
    'ULONG':          'ul',
    'LONGLONG':       'll',
    'ULONGLONG':      'ull',
    'FLOAT':          'f',
    'DOUBLE':         'd',
    'LONGDOUBLE':     'ld',

    # --- 来自 spelling (固定宽度整数类型) ---
    'int8_t':         'c',
    'int16_t':        's',
    'int32_t':        'i',
    'int64_t':        'll',
    'uint8_t':        'uc',
    'uint16_t':       'us',
    'uint32_t':       'ui',
    'uint64_t':       'ull',

    # --- 特殊类型 (规范 §3.1 专用锁定) ---
    'size_t':         'size',
    'ptrdiff_t':      'diff',
}

# STL 容器类模板名 → 缩写 (规范 §4.1)
CONTAINER_TYPE_ABBREV = {
    'std::basic_string':     'str',
    'std::string':           'str',
    'std::wstring':          'wstr',
    'std::string_view':      'strv',
    'std::vector':           'vec',
    'std::map':              'map',
    'std::unordered_map':    'map',
    'std::set':              'set',
    'std::unordered_set':    'set',
    'std::list':             'list',
    'std::deque':            'dq',
    'std::forward_list':     'flist',
    'std::array':            'arr',
    'std::multiset':         'mset',
    'std::unordered_multiset': 'mset',
    'std::multimap':         'mmap',
    'std::unordered_multimap': 'mmap',
    'std::span':             'span',
}

# 智能指针类模板名 → 修饰前缀 (规范 §3.2)
SMART_PTR_ABBREV = {
    'std::unique_ptr': 'up',
    'std::shared_ptr': 'sp',
    'std::weak_ptr':   'wp',
}

# 复合类型名后缀 → 对象缩写 (规范 §1.2)
COMPOSITE_SUFFIX_TO_ABBREV = {
    '_T': 'st',   # struct
    '_E': 'en',   # enum
    '_U': 'un',   # union
}

# libclang TypeKind → builtin spelling 的补充映射
# 当 canonical type 的 kind 无法通过 spelling 直接得到缩写时使用
TYPEKIND_TO_BUILTIN_SPELLING = {
    TypeKind.BOOL:       'bool',
    TypeKind.CHAR_S:     'char',
    TypeKind.SCHAR:      'char',
    TypeKind.UCHAR:      'unsigned char',
    TypeKind.SHORT:      'short',
    TypeKind.USHORT:     'unsigned short',
    TypeKind.INT:        'int',
    TypeKind.UINT:       'unsigned int',
    TypeKind.LONG:       'long',
    TypeKind.ULONG:      'unsigned long',
    TypeKind.LONGLONG:   'long long',
    TypeKind.ULONGLONG:  'unsigned long long',
    TypeKind.FLOAT:      'float',
    TypeKind.DOUBLE:     'double',
    TypeKind.LONGDOUBLE: 'long double',
}


# ============================================================================
# 数据类 — 类型缩写信息 & 变量声明信息
# ============================================================================

class Scope(Enum):
    """
    变量作用域 (规范 §1.1, §2.1, §2.2)

    CLASS_MEMBER  — 类的非静态成员      → 前缀 m_
    GLOBAL        — 全局/文件作用域      → 前缀 g_
    LOCAL_STATIC  — 函数内 static 变量   → 前缀 s_
    LOCAL         — 函数内普通变量/参数  → 无空间前缀
    STRUCT_MEMBER — 结构体成员          → 无 m_ 前缀
    """
    CLASS_MEMBER   = _auto()
    GLOBAL         = _auto()
    LOCAL_STATIC   = _auto()
    LOCAL          = _auto()
    STRUCT_MEMBER  = _auto()


class SmartPtrKind(Enum):
    """智能指针类型"""
    NONE       = _auto()
    UNIQUE_PTR = _auto()
    SHARED_PTR = _auto()
    WEAK_PTR   = _auto()


@dataclass
class TypeAbbrevInfo:
    """
    从 libclang Type 解析出的类型缩写信息。

    字段说明:
      type_abbrev     — 类型缩写: i, cl, vec, str, en, ...
      pointer_prefix  — 指针/数组/智能指针修饰: p, pp, up, sp, wp, a, ap, ...
      smart_ptr_kind  — 智能指针枚举
      pointer_depth   — 原生 * 的层数 (0=非指针)
      is_array        — 是否为原生数组 T[N]
    """
    type_abbrev: str = ""
    pointer_prefix: str = ""
    smart_ptr_kind: SmartPtrKind = SmartPtrKind.NONE
    pointer_depth: int = 0
    is_array: bool = False


@dataclass
class VarDeclInfo:
    """
    一个变量声明的完整信息。

    字段说明:
      name           — 变量名 (spelling)
      file_path      — 所在文件的绝对路径
      line           — 行号 (1-based)
      column         — 列号 (1-based)
      scope          — 作用域枚举
      type_info      — 类型缩写信息
      storage_class  — libclang 原始 StorageClass
      is_const       — 是否有顶层 const 修饰
      is_constexpr   — 是否为 constexpr
    """
    name: str
    file_path: str
    line: int
    column: int
    scope: Scope
    type_info: TypeAbbrevInfo
    storage_class: int = 0
    is_const: bool = False
    is_constexpr: bool = False

    # ── 推荐前缀 (由作用域+类型信息组合) ──
    @property
    def expected_prefix(self) -> str:
        """
        根据命名规范推导期望的变量名前缀。

        拼接顺序: space_prefix + pointer_prefix + type_abbrev

        示例:
          类内 int*           → m_ + p + i  = m_pi
          全局 unique_ptr<C>  → g_ + up + cl = g_upcl
          局部 static vec     → s_ + "" + vec = s_vec
          局部普通 int        → "" + "" + i  = i
        """
        parts = []

        # 1. 空间前缀
        if self.scope == Scope.CLASS_MEMBER:
            parts.append("m_")
        elif self.scope == Scope.GLOBAL:
            parts.append("g_")
        elif self.scope == Scope.LOCAL_STATIC:
            parts.append("s_")
        # LOCAL / STRUCT_MEMBER → 无空间前缀

        # 2. 指针/数组/智能指针修饰
        if self.type_info.pointer_prefix:
            parts.append(self.type_info.pointer_prefix)

        # 3. 类型缩写
        if self.type_info.type_abbrev:
            parts.append(self.type_info.type_abbrev)

        return "".join(parts)


# ============================================================================
# ClangParser — C++ 文件解析入口
# ============================================================================

class ClangParser:
    """使用 libclang 解析 C/C++ 文件，返回 TranslationUnit"""

    DEFAULT_ARGS = ['-std=c++17']

    # 常见的 C++ 标准库 include 搜索路径 (按优先级)
    _STDLIB_INCLUDE_CANDIDATES = []

    def __init__(self, extra_compile_args: list[str] | None = None):
        """
        Args:
          extra_compile_args: 额外的编译参数 (如 -I 路径)
        """
        args = list(self.DEFAULT_ARGS)
        if extra_compile_args:
            args.extend(extra_compile_args)
        self.compile_args = args
        self._index = clang.cindex.Index.create()

    def parse(self, filepath: str) -> clang.cindex.TranslationUnit:
        """
        解析单个 C++ 文件。

        策略：先用完整编译流水线解析；若因标准库兼容性问题失败，
        则用预编译头 + unsaved_files 模式重新解析（绕过 include path 问题）。

        Returns:
          TranslationUnit 对象 (其 .cursor 为根节点)
        """
        filepath_abs = os.path.abspath(filepath)

        # 方式 1: 正常编译模式 (含自动检测的系统 include)
        args = list(self.compile_args)
        if filepath.endswith(('.h', '.hpp')):
            args.extend(['-x', 'c++-header'])
        else:
            args.extend(['-x', 'c++'])
        args.extend(['-I', os.path.dirname(filepath_abs)])

        cwd = os.getcwd()
        src_dir = os.path.join(cwd, 'src')
        if os.path.isdir(src_dir):
            args.extend(['-I', src_dir])

        for inc in self._get_stdlib_includes():
            args.extend(['-I', inc])

        options = (clang.cindex.TranslationUnit.PARSE_INCOMPLETE
                   | clang.cindex.TranslationUnit.PARSE_SKIP_FUNCTION_BODIES)

        try:
            return self._index.parse(filepath_abs, args=args, options=options)
        except clang.cindex.TranslationUnitLoadError:
            pass

        # 方式 2 (fallback): 用 unsaved_files 方式传入文件内容，
        # 避免因 include 链中的 stdlib 文件语法不兼容导致解析失败。
        try:
            with open(filepath_abs, 'r', encoding='utf-8') as fh:
                content = fh.read()
        except Exception:
            raise clang.cindex.TranslationUnitLoadError(
                f"Failed to read {filepath_abs} for fallback parse")

        # fallback 模式下不使用系统 include — 任何找不到的头文件
        # clang 都只报 warning 然后继续 (因为我们传了 PARSE_INCOMPLETE)
        fallback_args = ['-std=c++17', '-x', 'c++-header']
        fallback_args.extend(['-I', os.path.dirname(filepath_abs)])
        if os.path.isdir(src_dir):
            fallback_args.extend(['-I', src_dir])

        # 再次尝试系统 include (万一有用)
        for inc in self._get_stdlib_includes():
            fallback_args.extend(['-I', inc])

        return self._index.parse(filepath_abs,
                                 args=fallback_args,
                                 options=options,
                                 unsaved_files=[(filepath_abs, content)])

    @classmethod
    def _get_stdlib_includes(cls) -> list[str]:
        """自动发现系统 C++ 标准库头文件路径 (缓存结果)"""
        if cls._STDLIB_INCLUDE_CANDIDATES:
            return cls._STDLIB_INCLUDE_CANDIDATES

        candidates = []

        # 1. 尝试通过 g++ 获取 include 路径 (MinGW)
        import subprocess
        try:
            result = subprocess.run(
                ['g++', '-E', '-x', 'c++', '-std=c++17', '-', '-v'],
                input='int main(){}', capture_output=True, text=True, timeout=10
            )
            for line in result.stderr.split('\n'):
                line = line.strip()
                if line and os.path.isdir(line):
                    candidates.append(line)
        except Exception:
            pass

        # 2. 如果 g++ 没找到，尝试 LLVM 安装目录
        if not candidates:
            for llvm_root in [r'D:\Program Files\LLVM', r'C:\Program Files\LLVM']:
                if os.path.isdir(llvm_root):
                    # 查找 lib/clang/*/include
                    clang_lib = os.path.join(llvm_root, 'lib', 'clang')
                    if os.path.isdir(clang_lib):
                        for ver_dir in os.listdir(clang_lib):
                            inc = os.path.join(clang_lib, ver_dir, 'include')
                            if os.path.isdir(inc):
                                candidates.append(inc)
                    # LLVM 自带的 include 可能不包含 C++ stdlib...
                    # 尝试同级 include 目录
                    inc_dir = os.path.join(llvm_root, 'include')
                    if os.path.isdir(inc_dir):
                        candidates.append(inc_dir)

        # 3. 尝试常见的 MinGW include 路径
        mingw_patterns = [
            r'C:\msys64\mingw64\include',
            r'C:\msys64\mingw64\include\c++\**',
            r'C:\mingw64\include',
            r'C:\mingw64\include\c++\**',
        ]
        import glob
        for pattern in mingw_patterns:
            for p in glob.glob(pattern, recursive=True):
                if os.path.isdir(p):
                    candidates.append(p)

        cls._STDLIB_INCLUDE_CANDIDATES = candidates
        return candidates


# ============================================================================
# CursorWalker — AST 节点遍历
# ============================================================================

class CursorWalker:
    """遍历 libclang AST，按类型提取节点。默认仅收集项目源码目录下的节点。"""

    # 变量相关 CursorKind
    VAR_KINDS = {CursorKind.VAR_DECL, CursorKind.FIELD_DECL, CursorKind.PARM_DECL}

    def __init__(self, root_cursor: clang.cindex.Cursor,
                 source_roots: list[str] | None = None):
        """
        Args:
          root_cursor: TranslationUnit 的 cursor (tu.cursor)
          source_roots: 项目源码根目录列表 (如 ['src/'])，只收集这些目录下的 AST 节点。
                        None 表示自动使用当前工作目录下的 src/。
        """
        self.root = root_cursor
        cwd = os.getcwd()
        if source_roots is None:
            self.source_roots = [os.path.join(cwd, 'src')]
        else:
            self.source_roots = [os.path.abspath(r) for r in source_roots]

        # 额外允许: 直接传给 libclang 的文件本身 (可能不在 src/ 下)
        main_file = str(root_cursor.location.file) if root_cursor.location.file else ''
        if main_file:
            self.source_roots.append(os.path.dirname(os.path.abspath(main_file)))

    def walk_variables(self) -> list[clang.cindex.Cursor]:
        """遍历 AST，返回所有用户代码中的变量声明节点"""
        results: list[clang.cindex.Cursor] = []
        self._walk(self.root, self.VAR_KINDS, results)
        return results

    def walk_nodes(self, kind_filter: set[CursorKind] | None = None) -> list[clang.cindex.Cursor]:
        """遍历 AST，返回所有匹配类型的节点"""
        results: list[clang.cindex.Cursor] = []
        self._walk(self.root, kind_filter, results)
        return results

    def _is_project_file(self, filepath: str) -> bool:
        """判断文件是否属于项目源码"""
        if not filepath:
            return False
        abs_path = os.path.abspath(filepath).replace('\\', '/')
        for root in self.source_roots:
            root_norm = os.path.abspath(root).replace('\\', '/')
            if abs_path.startswith(root_norm):
                return True
        return False

    def _walk(self, cursor: clang.cindex.Cursor,
              kind_filter: set[CursorKind] | None,
              results: list[clang.cindex.Cursor]) -> None:
        """递归遍历 AST 树，仅收集项目源码目录中的节点"""
        for child in cursor.get_children():
            loc = child.location

            # 节点位置在项目文件中 → 收集 & 递归
            if loc.file and self._is_project_file(str(loc.file)):
                if kind_filter is None or child.kind in kind_filter:
                    results.append(child)
                self._walk(child, kind_filter, results)
            # 节点位置不在项目文件中，但有子节点 → 仍需递归 (可能是命名空间包装)
            elif loc.file is None:
                self._walk(child, kind_filter, results)
            # 来自外部文件 → 跳过，不递归


# ============================================================================
# ScopeResolver — 变量作用域判定 (基于 AST 层级)
# ============================================================================

class ScopeResolver:
    """
    基于 libclang AST 元数据精确判定变量的作用域。

    判定依据 (规范 §1.1, §2.1, §2.2):

    判别顺序:
      1. FIELD_DECL + parent 是 STRUCT_DECL  → STRUCT_MEMBER  (无 m_)
      2. FIELD_DECL + parent 是 CLASS_DECL   → CLASS_MEMBER   (m_)
      3. VAR_DECL   + parent 是 TRANSLATION_UNIT → GLOBAL    (g_)
      4. VAR_DECL   + 在函数内 + static       → LOCAL_STATIC  (s_)
      5. VAR_DECL   + 在函数内 + 非 static     → LOCAL         (无前缀)
      6. PARM_DECL                            → LOCAL         (无前缀)
    """

    def resolve(self, cursor: clang.cindex.Cursor) -> Scope:
        """
        判定单个变量 cursor 的作用域。

        Args:
          cursor: libclang Cursor (必须是 VAR_DECL / FIELD_DECL / PARM_DECL)

        Returns:
          Scope 枚举值
        """
        kind = cursor.kind
        parent = cursor.semantic_parent
        parent_kind = parent.kind
        storage = cursor.storage_class

        # ── FIELD_DECL: 类/结构体的成员变量 ──
        if kind == CursorKind.FIELD_DECL:
            if parent_kind == CursorKind.STRUCT_DECL:
                return Scope.STRUCT_MEMBER
            # CLASS_DECL 或 UNION_DECL → 类成员
            return Scope.CLASS_MEMBER

        # ── PARM_DECL: 函数参数 → 局部 ──
        if kind == CursorKind.PARM_DECL:
            return Scope.LOCAL

        # ── VAR_DECL: 需根据所在上下文判断 ──
        if kind == CursorKind.VAR_DECL:
            # 全局作用域: 直接在 translation unit 下
            if parent_kind == CursorKind.TRANSLATION_UNIT:
                return Scope.GLOBAL

            # 函数/方法体内: 检查是否为静态
            if parent_kind in _FUNCTION_LIKE_KINDS:
                if storage == StorageClass.STATIC:
                    return Scope.LOCAL_STATIC
                return Scope.LOCAL

            # 嵌套在 compound statement 中 (例如 lambda 内的变量)
            # 往上查找最近的函数或 TU
            ancestor = self._find_enclosing_function_or_tu(parent)
            if ancestor is not None:
                if ancestor.kind == CursorKind.TRANSLATION_UNIT:
                    return Scope.GLOBAL
                if storage == StorageClass.STATIC:
                    return Scope.LOCAL_STATIC
                return Scope.LOCAL

        # Fallback
        return Scope.LOCAL if storage != StorageClass.STATIC else Scope.LOCAL_STATIC

    @staticmethod
    def _find_enclosing_function_or_tu(cursor: clang.cindex.Cursor) -> clang.cindex.Cursor | None:
        """向上查找最近的函数或 translation unit"""
        current = cursor
        while current.kind not in (CursorKind.FUNCTION_DECL, CursorKind.CXX_METHOD,
                                    CursorKind.CONSTRUCTOR, CursorKind.DESTRUCTOR,
                                    CursorKind.TRANSLATION_UNIT):
            parent = current.semantic_parent
            if parent is None or parent == current:
                return None
            current = parent
        return current


# 函数类 CursorKind 集合 (用于作用域判断)
_FUNCTION_LIKE_KINDS = {
    CursorKind.FUNCTION_DECL,
    CursorKind.CXX_METHOD,
    CursorKind.CONSTRUCTOR,
    CursorKind.DESTRUCTOR,
    CursorKind.COMPOUND_STMT,
    CursorKind.LAMBDA_EXPR,
}


# ============================================================================
# TypeResolver — 从 libclang Type 推导类型缩写 (核心)
# ============================================================================

class TypeResolver:
    """
    从 clang.cindex.Type 推导变量命名的类型缩写。

    推导顺序 (由外向内):
      1. 检测是否为数组     → a 前缀, 剥一层拿元素类型
      2. 检测指针层级       → p/pp/ppp 前缀, 剥到 pointee
      3. 检测智能指针       → up/sp/wp 前缀, 递归解析模板参数
      4. 检测 STL 容器      → vec/map/set/str/... 缩写
      5. 检测复合类型       → cl/st/en/un 缩写
      6. 检测基础类型       → i/f/b/c/... 缩写
    """

    # ── 入口 ──

    def resolve(self, clang_type: clang.cindex.Type) -> TypeAbbrevInfo:
        """
        从任意 clang Type 推导类型缩写信息。

        Args:
          clang_type: libclang Type 对象 (cursor.type)

        Returns:
          TypeAbbrevInfo (type_abbrev + pointer_prefix + ...)
        """
        info = TypeAbbrevInfo()

        # 使用 canonical type 消除所有 typedef / using alias
        canonical = clang_type.get_canonical()

        # ── Step 1: 检测原生数组 T[N] ──
        # 通过 get_array_element_type() 判断 (比正则拼写更可靠)
        elem_type = canonical.get_array_element_type()
        if elem_type.kind != TypeKind.INVALID:
            info.is_array = True
            info.pointer_prefix = "a"
            canonical = elem_type.get_canonical()

        # ── Step 2: 检测原生指针层级 ──
        ptr_depth = self._count_pointer_depth(canonical)
        info.pointer_depth = ptr_depth
        if ptr_depth > 0:
            # 如果已经设置了数组前缀，补上指针
            info.pointer_prefix = info.pointer_prefix + "p" * ptr_depth

        # 剥离所有指针层到最内层类型
        inner = canonical
        for _ in range(ptr_depth):
            inner = inner.get_pointee()

        # ── Step 3: 检测智能指针 ──
        smart_kind = self._detect_smart_ptr(inner)
        info.smart_ptr_kind = smart_kind
        if smart_kind != SmartPtrKind.NONE:
            smart_abbrev = SMART_PTR_ABBREV.get(self._base_template_name(inner), "")
            # 递归解析模板参数 (智能指针内层类型)
            inner_info = self._resolve_template_arg(inner, 0)
            if inner_info.type_abbrev:
                # up + vec = upvec
                info.pointer_prefix = smart_abbrev + inner_info.pointer_prefix
                info.type_abbrev = inner_info.type_abbrev
            else:
                info.pointer_prefix = smart_abbrev
                info.type_abbrev = self._classify_leaf(inner)
            return info

        # ── Step 4: 分类最内层 (非指针) 类型 ──
        leaf_abbrev = self._classify_leaf(inner)
        # 如果是指针，但之前没设 pointer_prefix (edge case)
        if info.pointer_depth > 0 and not info.pointer_prefix.endswith("p"):
            info.pointer_prefix = info.pointer_prefix + "p" * info.pointer_depth
        info.type_abbrev = leaf_abbrev
        return info

    # ── 指针层级 ──

    @staticmethod
    def _count_pointer_depth(canonical: clang.cindex.Type) -> int:
        """计算原生指针层级深度 (0=非指针, 1=*, 2=**, ...)"""
        depth = 0
        t = canonical
        while t.kind == TypeKind.POINTER:
            depth += 1
            t = t.get_pointee()
        return depth

    # ── 智能指针检测 ──

    @staticmethod
    def _detect_smart_ptr(canonical: clang.cindex.Type) -> SmartPtrKind:
        """检测类型是否为标准智能指针"""
        base = TypeResolver._base_template_name(canonical)
        if base == 'std::unique_ptr':
            return SmartPtrKind.UNIQUE_PTR
        if base == 'std::shared_ptr':
            return SmartPtrKind.SHARED_PTR
        if base == 'std::weak_ptr':
            return SmartPtrKind.WEAK_PTR
        return SmartPtrKind.NONE

    def _resolve_template_arg(self, clang_type: clang.cindex.Type, idx: int) -> TypeAbbrevInfo:
        """
        递归解析模板的第 idx 个参数的类型缩写。
        用于智能指针的 inner type 解析。
        """
        try:
            num = clang_type.get_num_template_arguments()
            if idx < num:
                arg_type = clang_type.get_template_argument_type(idx)
                if arg_type.kind != TypeKind.INVALID:
                    return self.resolve(arg_type)
        except Exception:
            pass
        return TypeAbbrevInfo()

    # ── 叶节点类型分类 ──

    def _classify_leaf(self, canonical: clang.cindex.Type) -> str:
        """
        对非指针/非智能指针的最内层类型做分类。

        优先级: 容器 > 复合类型 > 基础类型 > fallback
        """
        # 1. 容器
        c = self._classify_container(canonical)
        if c:
            return c

        # 2. 复合类型 (class/struct/enum/union)
        c = self._classify_composite(canonical)
        if c:
            return c

        # 3. void (如 void* → pv, 但这里是最内层，保留空)
        if canonical.kind == TypeKind.VOID:
            return ""

        # 4. 基础类型
        c = self._classify_builtin(canonical)
        if c:
            return c

        # fallback
        return ""

    # ── 容器分类 ──

    @staticmethod
    def _classify_container(canonical: clang.cindex.Type) -> str:
        """检测是否为 STL 容器，返回缩写"""
        base = TypeResolver._base_template_name(canonical)
        if base in CONTAINER_TYPE_ABBREV:
            return CONTAINER_TYPE_ABBREV[base]
        return ""

    # ── 复合类型分类 ──

    @staticmethod
    def _classify_composite(canonical: clang.cindex.Type) -> str:
        """
        检测复合类型 (class/struct/enum/union) 缩写。

        规则 (规范 §1.2):
          · 类名以 'C' + 大写字母开头 → cl
          · 类型名以 _T 结尾 → st
          · 类型名以 _E 结尾 → en
          · 类型名以 _U 结尾 → un
        """
        if canonical.kind == TypeKind.ENUM:
            return 'en'

        if canonical.kind == TypeKind.RECORD:
            decl = canonical.get_declaration()
            if decl and decl.spelling:
                name = decl.spelling
                # 优先检查后缀 (struct/enum/union 有确定后缀)
                for suffix, abbrev in COMPOSITE_SUFFIX_TO_ABBREV.items():
                    if name.endswith(suffix):
                        return abbrev
                # 类名检查: C + 大写字母
                if (len(name) >= 2 and name[0] == 'C'
                        and name[1].isupper() and name[1].isascii()):
                    return 'cl'
                # 其他 record → cl (默认)
                return 'cl'

        return ""

    # ── 基础类型分类 ──

    @staticmethod
    def _classify_builtin(canonical: clang.cindex.Type) -> str:
        """
        检测基础类型缩写。

        优先用 spelling 查表 (处理 fixed-width types),
        其次用 TypeKind 查表 (处理原生 C 类型).
        """
        spelling = canonical.spelling
        kind = canonical.kind

        # spelling 优先 (处理 typedef 如 int32_t, size_t 等)
        if spelling in BUILTIN_TYPE_ABBREV:
            return BUILTIN_TYPE_ABBREV[spelling]

        # TypeKind 枚举名查表
        kind_name = str(kind).replace('TypeKind.', '')
        if kind_name in BUILTIN_TYPE_ABBREV:
            return BUILTIN_TYPE_ABBREV[kind_name]

        return ""

    # ── 工具方法 ──

    @staticmethod
    def _base_template_name(clang_type: clang.cindex.Type) -> str:
        """
        从类型拼写中提取模板基础名称。

        例:
          'std::unique_ptr<CUser>' → 'std::unique_ptr'
          'std::vector<int>'       → 'std::vector'
          'int'                    → 'int'
        """
        spelling = clang_type.spelling
        m = re.match(r'^([\w:]+)<', spelling)
        if m:
            return m.group(1)
        return spelling


# ============================================================================
# 便捷函数
# ============================================================================

def extract_var_decls(filepath: str,
                      parser: ClangParser | None = None) -> list[VarDeclInfo]:
    """
    解析单个 C++ 文件并提取所有变量声明的完整信息。

    这是外部调用的主要入口，一行代码完成解析+提取:
      decls = extract_var_decls("src/demo/demo.h")

    Args:
      filepath: C/C++ 文件路径
      parser: (可选) 复用的 ClangParser 实例

    Returns:
      VarDeclInfo 列表，已包含 scope + type_info
    """
    if parser is None:
        parser = ClangParser()

    try:
        tu = parser.parse(filepath)
    except Exception as exc:
        print(f"[clang_utils] Parse error for {filepath}: {exc}", file=sys.stderr)
        return []

    walker = CursorWalker(tu.cursor)
    scope_resolver = ScopeResolver()
    type_resolver = TypeResolver()

    result: list[VarDeclInfo] = []
    for var_cursor in walker.walk_variables():
        try:
            loc = var_cursor.location
            if not loc.file:
                continue

            fpath = str(loc.file)
            if _is_system_path(fpath):
                continue

            scope = scope_resolver.resolve(var_cursor)
            type_info = type_resolver.resolve(var_cursor.type)

            info = VarDeclInfo(
                name=var_cursor.spelling,
                file_path=fpath,
                line=loc.line,
                column=loc.column,
                scope=scope,
                type_info=type_info,
                storage_class=var_cursor.storage_class,
                is_const=var_cursor.type.is_const_qualified(),
                # is_constexpr 在 libclang 中没有直接 API，
                # 对于常量检测通过 storage_class 结合类型判断
            )
            result.append(info)
        except Exception:
            # 单个变量解析失败不阻塞整体
            continue

    return result


# ============================================================================
# 内部工具函数
# ============================================================================

def _is_system_path(filepath: str) -> bool:
    """判断路径是否为系统头文件"""
    lower = filepath.lower().replace('\\', '/')
    patterns = [
        'program files', 'microsoft visual studio',
        'windows kits', '/usr/include', '/usr/local/include',
        'lib/clang', 'lib\\clang', '/lib/clang/',
    ]
    for p in patterns:
        if p.replace('\\', '/') in lower:
            return True
    return False


# ============================================================================
# 自测
# ============================================================================

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='clang_utils 自测: 解析 C++ 文件并打印变量信息')
    ap.add_argument('file', nargs='?', default='src/AllTypeDemo/AllTypeDemo.h',
                    help='C++ 文件路径 (默认: src/AllTypeDemo/AllTypeDemo.h)')
    args = ap.parse_args()

    if not os.path.exists(args.file):
        print(f"[Error] 文件不存在: {args.file}")
        sys.exit(1)

    print(f"解析: {args.file}")
    print("=" * 78)

    decls = extract_var_decls(args.file)
    print(f"\n找到 {len(decls)} 个变量声明:\n")

    scope_labels = {
        Scope.CLASS_MEMBER:   '成员',
        Scope.GLOBAL:         '全局',
        Scope.LOCAL_STATIC:   '局部静态',
        Scope.LOCAL:          '局部',
        Scope.STRUCT_MEMBER:  '结构体成员',
    }

    for d in decls:
        print(f"  [{scope_labels.get(d.scope, '?')}] "
              f"L{d.line:>4}:{d.column:<3}  "
              f"`{d.name}`  "
              f"expected_prefix=\"{d.expected_prefix}\"  "
              f"type_abbrev=\"{d.type_info.type_abbrev}\"  "
              f"ptr_prefix=\"{d.type_info.pointer_prefix}\"  "
              f"ptr_depth={d.type_info.pointer_depth}  "
              f"is_array={d.type_info.is_array}")
