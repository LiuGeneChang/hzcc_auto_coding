---
name: c-generator
description: 企业级 C 代码生成器，适用于重构、新增业务、修 bug、新项目开发等场景。严格遵循项目编码规范生成 .h/.c 文件，带一层自检防错。
---

## 用户使用指南

直接描述你要的代码（支持中文），例如：
- "帮我创建一个 RTC 驱动模块"
- "给 gpio 添加一个初始化函数"
- "定义通信协议的数据结构"
- "写一个错误码定义"

> 系统自动判断场景。修改已有文件时不重命名已有变量和函数。自检最多 2 轮，修复不了的标记 ❌。**格式化是流程硬规则**：自修复完成后立即执行 `clang-format -i`（幂等操作，执行即保证格式正确，不纳入检查清单）。

---

# C 代码生成流程

编码规范（禁止猜测；优先用本 skill 内联的 C1-C30 检查清单，清单覆盖不到时回查原文）：
- `.claude/standards/c/C编码规范.md`
- `.claude/standards/c/C代码命名规范.md`
- `.claude/standards/c/C文件编写规范.md`

---

## ① 场景识别

| 关键词 | 场景 | 操作 |
|--------|------|------|
| "新建"、"创建"、"新模块" | **新模块创建** | 新建 .h + .c |
| "添加函数"、"修改"、"重构"、"修复" | **修改已有文件** | Read → Edit，保留原有风格 |
| "数据结构"、"struct"、"enum" | **数据结构定义** | 只生成类型定义 |
| "错误码"、"ErrorCode" | **错误码系统** | 生成 enum + 转字符串函数 |
| "回调"、"事件"、"中断" | **回调/事件系统** | 生成函数指针 typedef + 注册/注销 |
| "配置"、"参数"、"Config" | **配置结构体** | 生成 struct + 默认值初始化 |
| "测试"、"单元测试" | **测试文件** | 生成 `tests/<源>_test.c` |

> 无法匹配默认 **新模块创建**。文件路径默认 `src/<模块名>/`，仅用户明确要求对外（含"公共接口"、"API"、"跨模块"等关键词）时头文件放入 `include/<模块名>/`。

---

## ② 预检与模式声明

生成代码前输出模式声明：

```
检测到本模块的命名约定：
  全局变量：g_ + 类型缩写 + PascalCase（如 g_uiValue）
  静态局部：s_ + 类型缩写 + PascalCase（如 s_uiTimeout）
  常量：全局 → 类型缩写+PascalCase（uiMaxCount）；静态局部 → s_+类型缩写+PascalCase（s_uiDefaultTimeout）
  枚举值：E_全大写_下划线（E_STATUS_OK）
  #define 宏：全大写_下划线，参数加括号（仅必要时）
  结构体：typedef struct _名称_T { ... } 名称_T;（成员无 m_）
  函数：PascalCase，空参 (void)
  指针：初始化 = NULL，入口判 NULL
  Author：whoami 获取
  行长度：≤160 字符
以下代码将严格遵循此约定。
```

```
□ 确定输出路径（默认内部，明确才对外）：
   - 头文件 → src/<模块名>/<模块名>.h
   - 源文件 → src/<模块名>/<模块名>.c
   - 仅用户明确要求对外时 → 头文件放入 include/<模块名>/<模块名>.h
□ 新建文件 → 确认版权头模板（.h→c_h.xml, .c→c_c.xml）
□ 修改已有文件 → Read 原文 → 解析结构 → 在正确位置追加/修改，保留原头部
□ Author → whoami（Linux/Mac）或 echo %USERNAME%（Windows）
```

---

## ③ 生成代码

**生成规范（逐项核对）：**

```
□ 结构体 → typedef struct _名称_T { ... } 名称_T;  变量→st/pst
□ 联合体 → typedef union { ... } 名称_U;            变量→un/pun
□ 枚举   → typedef enum _名称_E { ... } 名称_E;     变量→en，值→E_全大写
□ 全局变量 → g_ + 类型缩写 + PascalCase
□ 静态变量 → s_ + 类型缩写 + PascalCase
□ 指针     → p + 类型缩写 + PascalCase，初始化 = NULL
□ 数组     → a + 元素类型缩写 + PascalCase
□ 函数指针 → pfn + PascalCase + _t
□ 空参函数 → (void)
□ 固定宽度类型 → uint32_t / int8_t 等
□ 常量 → const（非 #define），全局：类型缩写+PascalCase，静态局部：s_+类型缩写+PascalCase
□ 宏定义 → 全大写_下划线，参数加括号
□ 函数注释 → doxygen（@brief / @param / @return）
□ 指针参数入口判 NULL
□ malloc 有对应 free，free 后置 NULL
```

---

## ④ 全量验证与自修复

写入代码后逐项验证，发现问题自动修复（最多 2 轮，第 2 轮仍存在的错误标记 ❌ 并说明原因）。

**关键约束：每轮修复后必须 C1~C30 全部重新扫描，严禁只复查报错项。** 修复一个错误时可能引入新错误，只盯旧报错项会漏掉这些级联问题。

```
□ C1:  include guard 格式正确（FILENAME_H_ 全大写）
□ C2:  新建文件头部与模板一致（.h→c_h.xml, .c→c_c.xml）；修改已有文件跳过
□ C3:  结构体使用 typedef struct _X_T { ... } X_T; 完整形式
□ C4:  枚举使用 typedef enum _X_E { ... } X_E; 完整形式
□ C5:  联合体使用 typedef union { ... } X_U; 完整形式
□ C6:  结构体/联合体成员无 m_ 前缀
□ C7:  全局变量 g_ 前缀
□ C8:  静态变量 s_ 前缀
□ C9:  指针有 p 前缀且初始化 = NULL
□ C10: 函数空参 (void)
□ C11: stdint.h 固定宽度类型
□ C12: const（非 #define）常量，命名符合类型缩写规则
□ C13: 宏全大写_下划线，参数加括号
□ C14: 指针参数入口判 NULL
□ C15: malloc/free 配对，free 后置 NULL
□ C16: 所用类型有对应 #include
□ C17: 函数有 doxygen 注释
□ C18: 结构体/枚举/联合体有类型注释
□ C19: .h 与 .c 函数签名一致
□ C20: .c 中无 extern（应通过头文件）
□ C21: 内部函数 static
□ C22: 返回错误码统一（0=成功）
□ C23: 只读指针参数 const
□ C24: switch 有 default，if...else if 以 else 收尾
□ C25: 禁止局部与全局同名
□ C26: .h 中只放声明不放定义
□ C27: 禁止局部变量与全局变量同名
□ C28: malloc 失败检查
□ C29: memcpy/memset 仅用于 POD
□ C30: Author 为系统用户名（whoami）
```

**可自动修复：** 缺 (void)、指针未初始化、缺 #include、#define 常量→const、缺 typedef、.c 中 extern→#include、内部函数缺 static、只读指针缺 const、Author 修正。

**批量生成（≥ 5 文件）：** 全部写入后统一验证，不减免检查项。

---

## ⑤ clang-format 格式化（自修复完成后立即执行）

**自修复完成后，必须立即对所有涉及文件执行格式化（新建文件 + 修改已有文件均须格式化）。团队统一使用 clang-format v16.0.6。**

```
clang-format -i <文件1> <文件2> ...
```
或：
```
python format.py -i <文件>
```

> `clang-format -i` 是幂等操作，执行即保证格式正确，不纳入检查清单。

---

## ⑥ 生成报告

```
=== C 生成报告 ===

📂 场景：<场景名称>
📁 文件路径：
  - 头文件：src/<模块名>/<模块名>.h（默认）；include/<模块名>/<模块名>.h（仅明确对外时）
  - 源文件：src/<模块名>/<模块名>.c
📁 文件操作：
  - 创建：<文件名>（<行数> 行）
  - 修改：<文件名>
  - 跳过：<文件名及原因>

✅ 后检结果：<通过数>/<总项数>
  - 通过：C1, C2, ...
  - ⚠️ 警告：Cx - <问题描述> → 已自动修复
  - ❌ 失败：Cy - <问题描述> → 无法自动修复，原因：...

🔧 clang-format：已完成（步骤⑤）

📋 设计决策：<接口设计、边界条件、资源管理等>
```

**任何 ❌ 必须说明原因，不得静默忽略。**

---

## 强制命名速查

| 类别 | 格式 | 变量前缀 |
|------|------|---------|
| 结构体 | `typedef struct _X_T { ... } X_T;` | `st` / `pst` |
| 联合体 | `typedef union { ... } X_U;` | `un` / `pun` |
| 枚举 | `typedef enum _X_E { ... } X_E;`（值 `E_`） | `en` |
| 函数指针 | `typedef 返回 (*pfnX_t)(...);` | `pfn` |

| 变量类别 | 前缀 | 示例 |
|---------|------|------|
| 全局 | `g_` 类型缩写+PascalCase | `g_uiValue` |
| 静态 | `s_` 类型缩写+PascalCase | `s_uiValue` |
| 普通 | 类型缩写+PascalCase | `uiValue` |
| 指针 | `p` 类型缩写+PascalCase | `puiValue`, `pstData` |
| 数组 | `a` 元素类型缩写+PascalCase | `auiBufData` |
| void 指针 | `pv` PascalCase | `pvBuffer` |

| 类型 | 缩写 | 类型 | 缩写 |
|------|------|------|------|
| `char/int8_t` | `c` | `uint8_t` | `uc` |
| `int16_t` | `s` | `uint16_t` | `us` |
| `int32_t` | `i` | `uint32_t` | `ui` |
| `int64_t` | `ll` | `uint64_t` | `ull` |
| `float` | `f` | `double` | `d` |
| `bool` | `b` | `void*` | `pv` |

## 常见错误

| # | ❌ 错误 | ✅ 正确 |
|---|--------|--------|
| 1 | `struct _X_T { ... };`（无 typedef） | `typedef struct _X_T { ... } X_T;` |
| 2 | `int *piValue;` | `int *piValue = NULL;` |
| 3 | 函数内直接 `*pstData` | `if (NULL == pstData) return ERROR;` |
| 4 | `void Func()` | `void Func(void)` |
| 5 | 文件作用域 `int iCount;` | `int g_iCount;` |
| 6 | `#define PI 3.14` | `const double dPi = 3.14;` |
| 7 | struct 成员 `m_iCount` | `iCount` |
| 8 | .c 中 `extern void Func();` | `#include "header.h"` |
| 9 | `unsigned int uiVal;` | `uint32_t uiVal;` |
| 10 | `#define SQR(x) x*x` | `#define SQR(x) ((x)*(x))` |

## 致命错误（必须重写整个文件）

1. include guard 遗漏或格式错误
2. 结构体/枚举/联合体缺完整 typedef
3. .h 与 .c 函数签名不一致
4. 头文件中定义变量

---

## 工作流程速查

```
用户输入
  ↓
① 场景识别（匹配关键词 → 确定场景）
  ↓
② 预检与模式声明（读规范 / 确定路径 / Read 原文件 / 输出命名约定）
  ↓
③ 生成代码（逐项遵循生成规范）
  ↓
④ 全量验证与自修复（C1~C30，最多 2 轮）
  ↓
⑤ clang-format 格式化（自修复完成后立即执行，覆盖所有涉及文件）
  ↓
⑥ 输出报告
```
