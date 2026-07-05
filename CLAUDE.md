# CLAUDE.md

## 项目概述

企业级 C/C++ 开发工作区。本项目为 C/C++ 软件工程提供多种 AI 辅助能力（skills/agents）。

## 共享参考文档

### C++ 编码规范（`.claude/standards/cpp/`）
- `.claude/standards/cpp/C++编码规范.md` — 通用编码规范（87条规则）
- `.claude/standards/cpp/C++代码命名规范.md` — 标识符命名规范完整参考
- `.claude/standards/cpp/C++文件编写规范.md` — 文件命名、头部模板、目录结构

### C 编码规范（`.claude/standards/c/`）
- `.claude/standards/c/C编码规范.md` — 通用编码规范
- `.claude/standards/c/C代码命名规范.md` — 标识符命名规范完整参考
- `.claude/standards/c/C文件编写规范.md` — 文件命名、头部模板、目录结构

## 技能列表

| 技能 | 路径 | 用途 |
|-------|------|------|
| `cpp-generator` | `.claude/skills/cpp-generator/SKILL.md` | 根据自然语言描述生成 C++ .h/.cpp 文件，严格遵循 C++ 编码规范。支持三阶段自检防错（生成前预检 → 生成中确认 → 生成后扫描修复）|
| `c-generator` | `.claude/skills/c-generator/SKILL.md` | 根据自然语言描述生成 C .h/.c 文件，严格遵循 C 编码规范。支持三阶段自检防错（生成前预检 → 生成中确认 → 生成后扫描修复）|

通过 `/cpp-generator` 或 `/c-generator` 或直接描述要生成的代码类型来调用对应的 skill。

### 如何选择合适的生成器

- 需要 **类、智能指针、STL、命名空间、模板、RAII** → 使用 `cpp-generator`
- 需要 **结构体、枚举、裸指针、宏、嵌入式/系统编程、无运行时依赖** → 使用 `c-generator`

## 文件模板

### C++ 模板（Eclipse CDT 格式）
- `.claude/templates/cpp_h.xml` — C++ 头文件模板
- `.claude/templates/cpp_cpp.xml` — C++ 源文件模板

### C 模板（Eclipse CDT 格式）
- `.claude/templates/c_h.xml` — C 头文件模板
- `.claude/templates/c_c.xml` — C 源文件模板

## 目录约定

```
include/<模块名>/   ← 模块对外头文件(.h/.hpp)
src/<模块名>/        ← 模块源文件(.cpp/.c) + 内部头文件
tests/               ← 测试代码
```
