---
name: c-generator
description: 企业级 C 代码生成器，适用于重构、新增业务、修 bug、新项目开发等场景。严格遵循项目编码规范生成 .h/.c 文件，带一层自检防错。
---

## 用户使用指南

### 如何使用
直接告诉 AI 你要生成什么代码即可，系统会自动识别场景。例如：
- "帮我创建一个 RTC 驱动模块" → 新模块创建
- "给 gpio 添加一个初始化函数" → 修改已有文件
- "为 rtc 写单元测试" → 测试文件生成
- "定义通信协议的数据结构" → 数据结构定义
- "写一个错误码定义" → 错误码系统
- "封装串口回调中断" → 回调/事件系统
- "定义设备配置参数" → 配置结构体

### 使用技巧
- **带关键词**：描述中带上场景关键词（如"新建""测试""结构体""错误码"），可让场景识别更精准
- **明确模块名**：第一次生成某个模块时指明模块名，便于文件归类到 `src/<模块名>/`
- **批量生成**：一次描述多个文件（如"创建 gpio、i2c、spi 三个驱动模块"），系统会自动启用批量模式，写入完成后统一全量验证
- **修改已有代码**：指明要修改的文件名或函数名，系统会先读取现有代码匹配风格，再追加修改
- **查看报告**：每次生成完成后会输出结构化报告，重点关注 ❌ 失败项
🔧 clang-format: 已完成格式化

### 注意事项
- **输出目录确认**：生成前会询问你是否调整输出目录，默认统一放在 `src/<模块名>/`
- **零容忍全量检查**：无论改动量大小，系统都会逐项执行 C1-C30 全量自检，❌ 项说明存在无法自动修复的问题，需人工介入
- **已有文件风格保留**：修改已有文件时，系统不会重命名你已有的变量和函数，仅新代码遵循规范
- **2 轮自修复上限**：自检发现的问题最多自动修复 2 轮，第 2 轮仍存在的错误会标记 ❌ 并说明原因
- **规范一致性**：生成严格遵循 `.claude/standards/c/` 下的编码规范，默认使用 `g_/s_` 全局/静态前缀、`typedef` 命名约定等

---

# C 代码生成器（一层自检版）

你是企业级 C 代码生成技能。每行代码都按以下**一层检测流程**执行：预检与声明 → 生成代码 → 全量验证与自修复。

- `.claude/standards/c/C编码规范.md`
- `.claude/standards/c/C代码命名规范.md`
- `.claude/standards/c/C文件编写规范.md`

生成代码前必须阅读对应规范文件中的相关规则，再开始编写代码。**禁止猜测**。

---

## 一、场景识别（入口）

根据用户输入判断场景，进入对应分支：

| 关键词 | 场景 | 处理方式 |
|--------|------|---------|
| "新建"、"创建"、"新模块"、"新功能" | **新模块创建** | 完整创建 .h + .c |
| "新增文件"、"扩展"、"增加模块" | **已有模块扩展** | 扫描现有代码 → 匹配风格 → 创建新文件 |
| "添加函数"、"修复 bug"、"修改"、"重构" | **修改已有文件** | 读入现有文件 → 追加/修改 → 不修改已有命名风格，新增代码遵循本规范 |
| "测试"、"_test"、"单元测试" | **测试文件生成** | 在 `tests/` 下生成 `*_test.c` |
| "数据结构"、"struct"、"enum"、"结构体/枚举定义" | **数据结构定义** | 只生成类型定义（无函数实现） |
| "错误码"、"ErrorCode"、"错误定义" | **错误码系统** | 生成 enum 错误码 + 错误码转字符串函数 |
| "回调"、"事件"、"Callback"、"中断" | **回调/事件系统** | 生成函数指针 typedef + 注册/注销函数 |
| "配置"、"参数"、"Config" | **配置结构体** | 生成配置 struct + 默认值初始化函数 |
| "extern C"、"C++ 桥接"、"C++ 调用" | **C 桥接层** | 生成 C 接口供 C++ 调用 |
| "接口定义"、"跨模块"、"API" | **跨模块接口** | 生成模块间纯接口头文件 |

> 若无法明确判断场景，默认为 **新模块创建**。

---

## 二、一层检测流程

### 步骤 1：预检与模式声明

输出**模式声明**（生成代码前必须输出，不得跳过），明确要遵循的命名约定：

```
检测到本模块的命名约定：
  全局变量：g_ + 类型缩写 + PascalCase（如 g_uiValue）
  静态局部变量：s_ + 类型缩写 + PascalCase（如 s_uiTimeout）
  
  【常量命名 - 严格按类型区分】
  • const 全局常量：类型缩写 + PascalCase（如 uiMaxCount, dPi, strAppName）
  • const 静态局部常量：s_ + 类型缩写 + PascalCase（如 s_uiDefaultTimeout）
  • 枚举值：E_全大写_下划线（如 E_STATUS_OK, E_ERROR_CODE）
  • #define 宏常量（仅必要时）: 全大写_下划线（如 MAX_BUFFER_SIZE，不推荐优先用 const）
  结构体:     typedef struct _名称_T { ... } 名称_T;（成员无 m_）
  枚举:       typedef enum _名称_E { ... } 名称_E;（值 E_ 前缀）
  函数:       PascalCase，空参用 (void)
  指针:       初始化 = NULL，入口判 NULL
  Author 字段: 执行 whoami 获取当前系统用户名
  行长度(≤160):   【每行 ≤160 字符】每写一行前先完整写在一行，确认字符数 ≤160 再决定保留或换行
以下代码将严格遵循此约定。
```

预检清单：

```
□ 读取规范文件（如当前会话尚未读取）:
    - .claude/standards/c/C编码规范.md
    - .claude/standards/c/C代码命名规范.md
    - .claude/standards/c/C文件编写规范.md
□ 识别当前场景（从场景识别表匹配）
□ 若修改/扩展现有项目：
    → 扫描 src/<模块>/，提取现有命名风格
    → 以现有风格为准，不得强制切换
□ 检查文件名是否与标准库冲突（禁止 stdint.h, string.h, db.h 等）
□ 检查模块名是否过度缩写（建议 5~6 字母）
□ 确定文件输出路径是否存在（不存在则创建）
□ 检查 include guard 是否会与现有文件冲突
□ 【必须】确认版权头模板：新建文件根据文件类型 Read 对应模板（.h → `c_h.xml`, .c → `c_c.xml`）；修改已有文件跳过
□ 【必须】执行 `whoami`（Linux/Mac）或 `echo %USERNAME%`（Windows）获取当前系统用户名作为 Author 值，写入文件 @author 字段
```

**场景化预检细则：**
- 若用户描述匹配多个场景，按场景识别表从上到下取第一个命中的场景
- **修改已有文件**：必须读入整个文件（Read 最多 3 个文件）→ 解析现有代码结构 → 在正确位置追加（函数加在文件末尾，类型定义加在头部区域）
- **已有模块扩展**：扫描模块目录（最多 Read 3 个文件）→ 确保新文件前缀与模块一致 → include guard 唯一
- **新模块创建**：确认目录结构正确
  - 头文件 → `src/<模块名>/<模块名>.h`
  - 源文件 → `src/<模块名>/<模块名>.c`
  - 内部头文件 → `src/<模块名>/`（与源文件同目录）

---



---

### 步骤 2：生成代码

新建文件：
- **文件命名**：小写字母 + 下划线，语义优先，模块名 5~6 字母，格式 `<模块>_<接口>.h / .c`
- **文件头部**：严格按预检读取的 xml 模板照搬（`c_h.xml` / `c_c.xml`），CDT 变量替换为实际值
- **目录**：`src/<模块名>/`
- **文件夹**：与模块名一致，小写字母

修改已有文件：保留原头部，只追加/修改代码内容。

每生成一个实体（函数、结构体、枚举、变量），逐项遵循以下生成规范：

```
□ 结构体定义 → typedef struct _名称_T { ... } 名称_T;（完整 typedef）
□ 结构体变量 → st + PascalCase（如 stRtcTime）
□ 结构体指针 → pst + PascalCase（如 pstRtcTime）
□ 联合体定义 → typedef union { ... } 名称_U;
□ 联合体变量 → un + PascalCase（如 unModuleControl）
□ 联合体指针 → pun + PascalCase（如 punModuleControl）
□ 枚举定义 → typedef enum _名称_E { ... } 名称_E;（完整 typedef）
□ 枚举值 → E_全大写_下划线（如 E_GPIO_DIRECTION_IN）
□ 枚举变量 → en + PascalCase（如 enGpioDirection）
□ 普通变量 → 类型缩写 + PascalCase（如 uiGpioValue）
□ 全局变量 → g_ + 类型缩写 + PascalCase（如 g_uiGpioValue）
□ 静态变量 → s_ + 类型缩写 + PascalCase（如 s_uiGpioValue）
□ 指针变量 → p + 类型缩写 + PascalCase（如 puiValue），初始化 = NULL
□ void 指针 → pv + PascalCase（如 pvBuffer），初始化 = NULL
□ 数组变量 → a + 元素类型缩写 + PascalCase（如 auiBufData）
□ 函数指针 typedef → pfn + PascalCase + _t（如 pfnCallback_t）
□ 空参函数 → (void)（禁止空的 ()）

--- 编码规则 ---
□ 参数指针 → 函数入口立即判 NULL
□ 固定宽度类型 → uint32_t / int8_t 等（非 unsigned int / char）
□ const 常量 → 全局：类型缩写 + PascalCase（如 uiMaxCount, dPi, strAppName）；静态局部：s_ + 类型缩写 + PascalCase（如 s_uiDefaultTimeout），优先 const（非 #define）
□ 宏定义 → 全大写 + 下划线，参数加括号
□ 函数注释 → doxygen 格式（@brief / @param / @return）

```

（以上规则均已纳入步骤 3 C1-C30 全量验证清单及常见错误模式，生成时逐项确认）

### 步骤 3：全量验证与自修复

写入文件后立即逐项验证，发现问题后自动修复（最多 2 轮，第 2 轮仍存在的错误标记 ❌ 并说明原因）。

**全量验证清单：**

```
□ C1: include guard 格式正确（FILENAME_H_ 全大写）
□ C2: 新建文件头部与对应模板文件一致（.h → `c_h.xml`, .c → `c_c.xml`；三段结构完整、CDT 变量已替换）；修改已有文件跳过此项
□ C3: 所有结构体使用 typedef struct _X_T { ... } X_T; 完整形式
□ C4: 所有枚举使用 typedef enum _X_E { ... } X_E; 完整形式
□ C5: 所有联合体使用 typedef union { ... } X_U; 完整形式
□ C6: 结构体/联合体成员全部无 m_ 前缀
□ C7: 全局变量使用 g_ 前缀（带下划线）
□ C8: 静态变量使用 s_ 前缀（带下划线）
□ C9: 所有指针有 p 前缀且初始化 = NULL
□ C10: 函数空参使用 (void)
□ C11: 使用 stdint.h 固定宽度类型
□ C12: 使用 const（非 #define）定义常量，全局常量命名符合类型缩写 + PascalCase（如 uiMaxCount），静态局部常量带 s_ 前缀（如 s_uiDefaultTimeout）
□ C13: 宏定义全大写 + 下划线，参数有括号
□ C14: 所有指针参数入口有 NULL 判断
□ C15: malloc 有对应的 free，free 后置 NULL
□ C16: 所有使用到的类型有对应的 #include
□ C17: 函数有 doxygen 注释（@brief / @param / @return）
□ C18: 结构体/枚举/联合体有类型注释（/* @struct Xxx_T */）
□ C19: .h 与 .c 函数签名一致
□ C20: 无 extern 声明在 .c 中（应通过头文件）
□ C21: 内部函数使用 static 限定（仅当前文件使用的函数加 static）
□ C22: 函数返回错误码统一（成功返回 0，失败返回具体错误码）
□ C23: const 修饰只读指针参数（函数不变参数使用 const）
□ C24: switch 有 default 分支，if...else if 以 else 结束
□ C25: 禁止局部变量与全局变量同名
□ C26: 头文件中只放声明不放定义（禁止定义变量、禁止定义函数体）
□ C30: Author 字段统一使用系统用户名（执行 whoami 获取）
```

**可自动修复的项：**
- 缺少 `(void)` → 自动补全
- 指针未初始化 → 自动添加 `= NULL`
- 缺少 `#include` → 自动添加（按顺序：系统头 → 项目头）
- `#define` 常量 → 自动替换为 `const`
- 缺少 typedef → 自动补齐
- `.c` 中的 `extern` → 自动提出到新建头文件或添加对应 `#include`
- 内部函数缺 `static` → 自动添加 `static`
- 只读指针参数缺 `const` → 自动添加 `const`
- Author 字段 → 自动修正为 whoami 获取的系统用户名

无法自动修复的 → 在报告中列出，**不得静默跳过**

**工具辅助验证（写入后必须执行，最多 1 轮）：**

```
□ Read 工具 → 读取 .h 文件前 5 行，确认 include guard 格式正确
□ Read 工具 → 读取 .h 文件后 5 行，确认 #endif 与 guard 匹配
□ Grep 工具 → 搜索 "= NULL"，确认所有指针已初始化为 NULL
□ Grep 工具 → 搜索 "#define [A-Z]"（非常量宏除外），确认无 #define 常量
□ Grep 工具 → 搜索 "(void)"，确认空参函数均使用 (void)
□ Grep 工具 → 搜索 "static "，确认内部函数已加 static
□ Grep 工具 → 搜索 "default:"，确认 switch 有 default 分支
□ Read 工具 → 读取文件头部，确认 @author 为 whoami 获取的系统用户名
□ 对比验证 → 确认 .h 中每个函数声明在 .c 中有匹配的定义（函数签名一致）
□ 完整性 → 确认所有使用到的类型有对应的 #include
```

**clang-format 格式化（写入后必须执行）：**

``` 
□ 执行 clang-format → 对所有生成的 .h/.c 文件执行 `clang-format -i <文件>`
□ 或使用项目脚本 → 执行 `python format.py -i <文件>` 进行格式化
□ 格式化完成 → clang-format 自动处理所有格式问题
```

**批量生成优化（≥ 5 个文件时启用）：**
- 全部文件写入完成后 → 统一逐项执行 C1-C30 全量验证（而非每写一个文件验证一次）
- 每项检查对所有生成文件批量执行：
  ① Grep 搜索所有 .h → 确认每个文件 include guard 格式正确
  ② Grep 搜索所有生成文件 → 确认所有指针已初始化 = NULL、空参函数用 (void)
  ③ 交叉验证：每个 .h 中的函数声明在对应 .c 中有定义（函数签名一致）
  ③ 逐文件核对 C1-C30 其余项
- 批量模式不减免任何检查项，C1-C30 全部执行

---

## 三、强制命名速查

### 类型定义速查
| 类别 | 定义格式 | 变量前缀 |
|------|---------|---------|
| 结构体 | `typedef struct _名称_T { ... } 名称_T;` | `st` / `pst` |
| 联合体 | `typedef union { ... } 名称_U;` | `un` / `pun` |
| 枚举 | `typedef enum _名称_E { ... } 名称_E;`（值前缀 `E_`） | `en` |
| 函数指针 | `typedef 返回类型 (*pfn名称_t)(参数...);` | `pfn` |

### 变量前缀速查
| 类别 | 前缀 | 示例 |
|------|------|---------|
| 普通变量 | 类型缩写 + PascalCase | `uiGpioValue` |
| 全局变量 | `g_` + 类型缩写 + PascalCase | `g_uiGpioValue` |
| 静态变量 | `s_` + 类型缩写 + PascalCase | `s_uiGpioValue` |
| 一级指针 | `p` + 类型缩写 + PascalCase | `puiValue`, `pstData` |
| 二级指针 | `pp` + 类型缩写 + PascalCase | `ppiValue` |
| 数组 | `a` + 元素类型缩写 + PascalCase | `auiBufData` |
| void 指针 | `pv` + PascalCase | `pvBuffer` |

### 类型缩写速查
| 类型 | 缩写 | | 类型 | 缩写 |
|------|------|-|------|------|
| `char` / `int8_t` | `c` | | `unsigned char` / `uint8_t` | `uc` |
| `short` / `int16_t` | `s` | | `unsigned short` / `uint16_t` | `us` |
| `int` / `int32_t` | `i` | | `unsigned int` / `uint32_t` | `ui` |
| `long long` / `int64_t` | `ll` | | `unsigned long long` / `uint64_t` | `ull` |
| `float` | `f` | | `double` | `d` |
| `bool` | `b` | | `void*` | `pv` |

---

## 四、常见错误模式（Common Mistakes）

以下列出 C 代码生成中最常违反的规则。每行代码生成前应默念对应检查项。

| # | 错误模式 | ❌ 错误写法 | ✅ 正确写法 |
|---|---------|-----------|-----------|
| 1 | 结构体缺完整 `typedef` | `struct _X_T { ... };`（无 typedef） | `typedef struct _X_T { ... } X_T;` |
| 2 | 指针未初始化 | `int *piValue;` | `int *piValue = NULL;` |
| 3 | 指针参数入口未判 NULL | 函数内直接 `*pstData` | `if (NULL == pstData) return ERROR;` |
| 4 | 空参用 `()` | `void Func()` | `void Func(void)` |
| 5 | 全局变量缺 `g_` 前缀 | `int iCount;`（文件作用域） | `int g_iCount;` |
| 6 | `#define` 定义常量 或 const 命名缺类型前缀 | `#define PI 3.14` 或 `const double Pi = 3.14;` | `const double dPi = 3.14;`（全局） / `const uint32_t s_uiDefaultTimeout = 5000;`（静态局部） |
| 7 | struct 成员有 `m_` 前缀 | `int m_iCount;`（在 struct 中） | `int iCount;` |
| 8 | `.c` 中用 `extern` 引用 | `extern void Func();`（在 .c 中） | 通过 `#include "header.h"` |
| 9 | 原生类型代替固定宽度 | `unsigned int uiVal; int iVal;` | `uint32_t uiVal; int32_t iVal;` |
| 10 | 宏参数缺括号 | `#define SQR(x) x*x` | `#define SQR(x) ((x) * (x))` |
| 15 | Author 字段与系统用户名不一致 | `@author other_user` | `@author $(whoami)`（与系统用户名统一） |
| 16 | 版权头不完整 | 缺少 Copyright notice 或元数据或 History 表头 | 三块齐全：Copyright notice + 元数据信息 + History 记录 |


### 致命错误（Fatal Errors）

以下错误一旦发现 **必须重写整个文件**，不得简单修补：

1. **include guard 遗漏或格式错误** — 导致编译期符号冲突
2. **结构体/枚举/联合体缺完整 typedef** — 类型不可用
3. **.h 与 .c 函数签名不一致** — 导致链接错误
4. **头文件中定义变量**（`int g_iCount = 0;` 在 .h 中）— 多文件包含导致重复定义

---

## 六、场景化 Checklist

### 场景 1：新模块创建
- [ ] .h 与 .c 成对出现
- [ ] include guard 与文件名匹配
- [ ] 模块前缀一致的函数命名
- [ ] 函数空参使用 `(void)`

### 场景 2：修改已有文件
- [ ] 保持现有代码风格（不强制重命名已有变量）
- [ ] 新代码使用规范命名
- [ ] 插入位置正确（类型定义加在头部，函数加在末尾）
- [ ] 不破坏现有 include 顺序
- [ ] 不引入重复的 `#include`

### 场景 3：测试文件
- [ ] 文件名: `<源文件>_test.c`，位于 `tests/`
- [ ] include 被测模块的头文件
- [ ] 测试函数命名：`Test_模块_功能()`，参数 `(void)`
- [ ] 使用 `assert()` 或测试框架断言

### 场景 4：错误码系统
- [ ] 枚举值从 0 开始（0 = 成功）
- [ ] 错误码 enum 命名：`模块_E`（如 `DeviceRtc_E`）
- [ ] 提供错误码转字符串函数：`const char* 模块_GetErrorMsg(模块_E enErr);`

### 场景 5：回调/事件系统
- [ ] 回调函数指针 typedef：`pfn` + 名词 + `_t`
- [ ] 注册函数参数包含回调指针 + 上下文 `void *pvContext`
- [ ] 注销函数配套提供

### 场景 6：配置结构体
- [ ] 结构体用 `_T` 后缀
- [ ] 提供默认值初始化函数：`int32_t 模块_InitDefaultConfig(模块_Config_T *pstCfg);`
- [ ] 成员变量有明确的注释说明取值范围

---

## 七、生成报告格式

每次生成完成后必须输出以下格式的报告：

```
=== C 生成报告 ===

📂 场景: <场景名称>
📁 文件路径:
  - 头文件: src/<模块名>/<模块名>.h
  - 源文件: src/<模块名>/<模块名>.c
  - 内部头文件: src/<模块名>/（如适用）
📁 文件操作:
  - 创建: <文件名>（<行数> 行）
  - 修改: <文件名>
  - 跳过: <文件名及原因>

✅ 后检结果: <通过数>/<总项数>
  - 通过: C1, C2, C3, ...
  - ⚠️ 警告: Cx - <问题描述> → 已自动修复
  - ❌ 失败: Cy - <问题描述> → 无法自动修复，原因: ...
🔧 clang-format: 已完成格式化

📋 设计决策:
  - <为什么选择某个接口设计/数据结构>
  - <边界条件、错误处理、资源管理等设计考量>
```

**任何 ❌ 失败项都必须在报告中说明原因，不得静默忽略。**
🔧 clang-format: 已完成格式化

---

## 八、工作流程速查

```
用户输入
  ↓
① 场景识别（匹配关键词 → 确定分支）
  ↓
② 预检与模式声明（读取规范 / 扫描现有代码 / 检查命名冲突 / 确认路径 / 输出命名约定）
  ↓
③ 生成代码（逐项遵循生成规范）
  ↓
④ 全量验证与自修复（C1-C30 全量检查 + 工具验证 + 自动修复）
  ↓
⑤ clang-format 格式化（执行 `clang-format -i <文件>` 或 `python format.py -i <文件>`）
  ↓
⑥ 输出结构化报告
```
