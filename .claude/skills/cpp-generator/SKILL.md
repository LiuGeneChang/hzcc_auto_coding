---
name: cpp-generator
description: C++ 代码生成器。当用户要求写 C++ 代码、创建类/模块/接口、新增 .h/.cpp 文件时自动匹配。严格遵循项目 C++ 编码规范，支持新建模块、纯头文件、修改已有文件三种场景，含自动验证与格式化。
---

## 用户使用指南

### 用法
直接描述你要的代码（支持中文），例如：
- "创建一个用户管理模块"
- "给 RtcManager 加一个 SetAlarm 方法"
- "写一个纯头文件定义接口"
- "删除 Foo 类中的 Bar 方法"
- "修改 DoSomething 的返回值类型"

> 系统会自动判断是新建模块、修改已有文件还是纯头文件。

### 注意事项
- **修改已有文件时**：不要重命名已有变量和函数，仅新增/修改代码遵循规范。**修改后如果涉及代码变更，必须重新执行 clang-format 格式化。**
- **自检上限 2 轮**：修复不了的错误会标记 ❌，需人工介入

---

# C++ 代码生成流程

编码规范（禁止猜测；优先用本 skill 内联的 C1-C38 检查清单，清单覆盖不到时回查原文）：
- `.claude/standards/cpp/C++ 编码规范.md`
- `.claude/standards/cpp/C++ 代码命名规范.md`
- `.claude/standards/cpp/C++ 文件编写规范.md`

---

## ① 场景识别

| 场景 | 关键词 | 操作 |
|------|--------|------|
| **新建** | 新建、创建、新模块、新类、新增文件、扩展 | 新建 .h + .cpp，调脚本生成 |
| **纯头文件** | 头文件、header-only、接口、interface、跨模块 | 只新建 .h |
| **修改已有文件** | 添加、增加方法、修改、修复、重构、删除、移除、去掉 | Read 原文件 → Edit（增/删/改）。**严禁调用模板脚本。** |

> 若无法匹配关键词，默认为 **新建**。

---

## ② 生成前准备

```
□ 编码规范引用（优先使用本 skill 内联的 C1-C38 检查清单，清单无法判定时回查原文）：
   - C++ 编码规范.md
   - C++ 代码命名规范.md
   - C++ 文件编写规范.md
□ 不同场景准备动作
   - 新建 / 纯头文件 → 确定模块名，确认目标文件是否已存在，设计模块对外接口
   - 修改已有文件 → Read 原文件，解析声明/定义位置（public/protected/private）。**禁止调 gen_from_template.py，禁止改写原文头部/版权头/include guard。用 Edit 在原文件内增/删/改。**
     - 修改已有文件 → **Edit 前对原文件做快照（Read 全文），Edit 后再次 Read 全文，逐行对比确认变更仅限于预期位置和内容。** diff 结果写入步骤⑥报告的"修改详情"区域。
□ 确定输出路径（AI 生成文件统一放入 src/，include/ 由人工维护）：
   - 模块头文件（始终）→ `src/<模块名>/<模块名>.h`
   - 实现源文件（始终）→ `src/<模块名>/<模块名>.cpp`
```

---

## ③ 生成 .h/.cpp 文件

**新建文件（调用脚本生成）：** 运行 `.claude/tools/template/gen_from_template.py` 脚本。脚本从 XML 模板提取文件结构（版权头、元数据、History、include guard），将 `--declarations` 参数中的代码填入文件。

| 脚本参数 | 说明 |
|---------|------|
| `--type` | 模板类型：`cpp_h` / `cpp_cpp` / `c_h` / `c_c` |
| `--output` | 输出文件路径（`.h` / `.cpp` 均放入 `src/<模块名>/`） |
| `--namespace` | 命名空间名称。**取 `.claude/` 所在文件夹的名字**（即项目根目录名）。例如项目在 `D:\claude_code_ai_agent\`，则 `--namespace claude_code_ai_agent`。 |
| `--includes` | `#include` 头文件，多个用 `|` 分隔（如 `"<cstdint>|<vector>"`） |
| `--declarations` | 类型声明/实现代码（AI 按命名和编码规范编写） |
| `--author` | 作者名（可选，默认自动检测系统用户名） |

示例：
```
python .claude/tools/template/gen_from_template.py \
  --type cpp_h \
  --output src/module/module.h \
  --namespace <项目根目录名> \
  --includes "<cstdint>|<string>" \
  --declarations ""
```

> **脚本+Write 分工**：脚本负责生成版权头、元数据、History、include guard、命名空间壳（这些是固定模板内容，AI 不应手写版权头）。`--declarations` 传空字符串 `""` 即可，AI 随后用 Write 在 `${declarations}` 占位处写入实际代码。**禁止 AI 手写版权头**——版权头和 History 表只能用脚本生成。

**修改已有文件（不调脚本，不用 Write）：** 始终用 Read + Edit。保留原文版权头、include guard、命名空间。支持在正确位置增/删/改声明或实现。**修改后必须对该文件重新执行 `clang-format -i` 格式化。**

**命名与编码规则（逐项核对，禁止猜测）：**
- 命名规则 → `C++ 代码命名规范.md`
- 编码规则 → `C++ 编码规范.md`
- doxygen 注释 → 遵循 Doxygen 标准，使用 `/** */` 多行注释风格

---

## ④ 全量验证与自修复

写入文件后逐项验证，发现问题自动修复（最多 2 轮，第 2 轮仍存在的错误标记 ❌ 并说明原因）。

**关键约束：每轮修复后必须 C0~C38 全部重新扫描，严禁只复查报错项。** 修复一个错误时可能引入新错误（如补 make_unique 后忘 #include <memory>），只盯旧报错项会漏掉这些级联问题。
**特别约束：步骤④自修复过程中，每次修改代码后必须重新执行 `clang-format -i` 格式化，再继续 C0~C38 扫描。** 否则修复引入的新代码可能不符合格式规范。

```
□ 文件结构类
   C0:  所有涉及文件已执行 clang-format 格式化（`clang-format -i <文件>`），此条为阻断项——C0 未通过不得输出报告
   C1:  include guard 格式正确（模块名_组件名_H_ 全大写）
   C2:  新建文件头部与模板结构一致；修改已有文件跳过头部校验，但须在 History 表追加一行：`${当前日期}   ${user}     V1.0        <本次改动简述>`
   C3:  Author 字段为系统用户名
   C4:  .h 与 .cpp 函数签名一致
   C5:  所有使用到的类型有对应的 #include
   C6:  声明顺序 public → protected → private
   C7:  doxygen 注释齐全，遵循 Doxygen 标准，使用 /** */ 风格

□ 命名规则类（按 C++ 代码命名规范.md 核对，以下速查表已提取自规范原文）
   C8:  struct _X_T 有 using X_T = _X_T
   C9:  enum _X_E 有 using X_E = _X_E
   C10: union _X_U 有 using X_U = _X_U
   C11: 类成员变量（含静态成员）统一用 m_ 前缀，禁止在类作用域内使用 s_ 或 g_
   C12: 结构体/共用体成员无 m_ 前缀
   C13: 变量命名严格按叠加链公式： [空间前缀m_/g_] + [局部静态s_] + [智能/原生指针up/sp/wp/p] + [对象缩写cl/st/en/un] + [类型缩写i/ui/str/size/…] + PascalCase
        C13a: 作用域前缀三域法则（严格互斥，禁止混用）：
              - 类作用域（含静态成员、静态常量）→ 统一 m_（例: m_iCount, static CLogger m_clLogger）
              - 全局/命名空间/文件作用域（含文件级 static、全局常量）→ 统一 g_（例: g_iTotal, static Config_T g_stConfig）
              - 局部作用域 → 无前缀（例: iIndex, stData）；局部 static/static constexpr → s_（例: s_iCallCount）
              - s_ 仅允许出现在局部 static 场景，类内和全局/文件作用域一律禁止
        C13b: 基础类型缩写速查：
              - bool→b, char/int8_t→c, uint8_t→uc, int16_t→s, uint16_t→us
              - int/int32_t→i, uint32_t→ui, int64_t→ll, uint64_t→ull
              - float→f, double→d, std::string→str, void*→pv
        C13c: size_t 强制以 size 开头（如 sizeLength），禁止 ull/ul 前缀
        C13d: 复合对象前缀速查：
              - 类对象(CXxx)→cl, 结构体对象(Xxx_T)→st, 枚举对象(Xxx_E)→en, 共用体对象(Xxx_U)→un
              - STL 容器变量前缀：std::vector→vec, std::map→map, std::list→list, std::set→set
        C13e: 指针修饰叠加顺序正确 — m_spclXxx 而非 m_clspXxx（sp 在 cl 前）
        C13f: STL 迭代器命名 — auto 接收迭代器时变量名必须含容器+Iter 前缀：
              std::vector→vecIter, std::map→mapIter, std::list→listIter, std::set→setIter
              （例: auto vecIterPos = vecData.begin();）
              auto 禁止用于基本类型（int/bool/float 等），基本类型必须显式声明
   C14: 无 #define 常量，constexpr 命名符合规范

□ 编码规则类（按 C++ 编码规范.md 核对）
   C15: 无裸 new/delete（用 make_unique/make_shared）
   C16: 无 C 风格转换（用 static_cast）
   C17: 使用固定宽度整数类型
   C18: 只读非基本类型参数用 const T&
   C19: 单参数构造函数有 explicit
   C20: 基类有 virtual 析构函数
   C21: 派生类虚函数有 override
   C22: 数据成员全部 private（struct 除外）
   C23: 禁止返回非 const 成员引用
   C24: Rule of Zero / 五法则 按需正确（无资源管理的类用 Rule of Zero，有资源管理的类五法则完整）
   C25: RAII 管理资源（智能指针/容器）
   C26: 构造函数用初始化列表
   C27: std::string 替代 char*
   C28: 无友元（运算符重载除外）
   C29: dynamic_cast 仅限多态基类下行转换且判空；禁止 typeid 分支/const_cast/reinterpret_cast
   C30: sizeof(变量) 优先
   C31: enable_shared_from_this 继承
   C32: 指针参数判 NULL
   C33: 禁止返回局部对象指针/引用
   C34: 构造/析构不调虚函数
   C35: 虚函数不用默认参数
   C36: 跨模块不抛异常
   C37: memcpy/memset 仅用于 POD
   C38: 迭代器失效检查
```

**可自动修复的项：** m_ 遗漏、using 别名补齐、C 风格转换→static_cast、裸 new→make_unique、#define→constexpr、缺 #include、char*→string、非 const 引用返回、Author 修正、指针参数判空、裸 mutex→RAII 锁。无法自动修复的标记 ❌ 并说明原因。

**批量生成优化（≥ 5 个文件）：** 全部写入完成后统一验证，不减免检查项。

---

## ⑤ clang-format 格式化（代码写入后立即执行）

**必须在步骤④全量验证之后对所有涉及文件执行格式化（新建文件 + 修改已有文件均须格式化），格式化后再验证 C0。团队统一使用 clang-format v16.0.6。**

```
python format.py -i <文件>
```
或直接调用：
```
clang-format -i <文件1> <文件2> ...
```
> ⚠️ **格式化是阻断项**：未执行格式化的文件不得进入 C0~C38 自检流程。`format.py` 内置版本检查，非 16.0.6 会直接拒绝执行——请确保本地安装版本匹配。
> ⚠️ **执行 clang-format 前，确认项目根目录存在 `.clang-format` 配置文件。** 若不存在，必须先提示用户配置（`clang-format --dump-config > .clang-format`），不得用默认风格格式化。

---

## ⑥ 生成报告格式

```
=== C++ 生成报告 ===

📂 场景：<场景名称>
📁 文件路径:
  - 头文件：src/<模块名>/<模块名>.h
  - 源文件：src/<模块名>/<模块名>.cpp
📁 文件操作:
  - 创建：<文件名>（<行数> 行）
  - 修改：<文件名>
    ┃ 修改详情（diff 确认）：
    ┃   文件 <xxx.h>：第 N 行新增 <函数声明>，第 M 行新增 <include>
    ┃   文件 <xxx.cpp>：第 N 行新增 <函数实现>
    ┃   ⚠️ 仅以上预期行发生变更，无意外改动
  - 跳过：<文件名及原因>

✅ 后检结果：<通过数>/<总项数>
  - 通过：C0, C1, C2, ...
  - ⚠️ 警告：Cx - <问题描述> → 已自动修复
  - ❌ 失败：Cy - <问题描述> → 无法自动修复，原因：...

🔧 clang-format: 已完成格式化

📋 设计决策:
  - <为什么选择某个模式/方案>
  - <边界条件、错误处理、资源管理等设计考量>
```

**任何 ❌ 失败项都必须说明原因，不得静默忽略。**

---

## 工作流程速查

```
用户输入
  ↓
① 场景识别（匹配关键词 → 确定新建/纯头文件/修改）
  ↓
② 生成前准备（读取规范 / 检查路径和命名冲突 / Read 原文件）
  ↓
③ 新建→ gen_from_template.py（骨架） + Write（代码）；修改已有文件→ Read + Edit（增/删/改），禁止脚本/Write
  ↓
④ 全量验证与自修复（C1-C38 + 自动修复，最多 2 轮；每轮修复后重新 clang-format；修改已有文件跳过头部校验但须更新 History 表）
  ↓
⑤ clang-format 格式化所有涉及文件（v16.0.6，阻断步骤，完成后再次验证 C0）
  ↓
⑥ 输出报告
```
