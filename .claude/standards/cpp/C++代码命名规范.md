# C++ 代码命名规范 (C++ Naming Standard)

> **版本**：V3.5 (全面消除 AI 幻觉与内存驱动精炼版)
> **状态**：正式发布
> **适用对象**：全体开发人员 及 内部接入的所有 AI 编码助手 (Claude Code, Copilot 等)

---

## 🧭 第一部分：核心判定算法（AI/开发人员必读）

任何变量、常量的命名，必须严格遵循以下**黄金物理拼接公式**，禁止自行组合或省略中间步骤：

$$\text{变量名} = \text{[1. 空间前缀]} + \text{[2. 局部静态]} + \text{[3. 指针修饰]} + \text{[4. 类型/复合对象缩写]} + \text{[5. PascalCase名词]}$$

### 1. 主作用域/空间所有权绝对排他律

任何变量**有且仅能**属于以下三种主作用域之一，前缀**绝对禁止堆叠或自行发明**：

* **类内部 (Class Scope)**：强制统一以 `m_` 开头。
* **全局/文件域 (Global / Namespace Scope)**：强制统一以 `g_` 开头（带下划线）。
* **局部作用域 (Local Scope / 函数内)**：**绝对禁止** `m_` 和 `g_` 前缀。若非静态，直接以类型/复合对象缩写开头。

### 2. 复合对象四大基础映射表（类型看后缀，对象看前缀）

为了防止 AI 混淆复合对象的“自定义类型别名”与“实例化对象前缀”，硬性规定必须严格成对出现：

| 复合对象类型        | 类型名称规范            | 类型别名定义规范          | 实例化对象唯一前缀 |
| ------------------- | ----------------------- | ------------------------- | ------------------ |
| **类 (class)**      | `C` + PascalCase        | *无别名要求*              | **`cl`**           |
| **结构体 (struct)** | `_` + PascalCase + `_T` | `using 名词_T = _名词_T;` | **`st`**           |
| **枚举 (enum)**     | `_` + PascalCase + `_E` | `using 名词_E = _名词_E;` | **`en`**           |
| **共用体 (union)**  | `_` + PascalCase + `_U` | `using 名词_U = _名词_U;` | **`un`**           |

---

## 🛠️ 第二部分 A：变量命名——类内、全局、局部作用域唯一判定表

> ⚠️ **防幻觉红线（全网隔离令）**：特种静态修饰 `s_` **只能且必须**在函数/局部大括号 `{}` 内部使用。类内和全局绝对禁止出现 `s_`，其静态生命周期纯靠 C++ 关键字 `static` 表达。

### 表格 1：变量（Variables）命名规范

| 场景位置   | 变量类型                   | C++ 关键字  | 唯一空间前缀 | 黄金代码示例                                      | 判定线逻辑（AI/开发者必背）                                   |
| ---------- | -------------------------- | ----------- | ------------ | ------------------------------------------------- | ------------------------------------------------------------- |
| **类内部** | 普通成员变量               | *无*        | `m_`         | `int m_iCount;`                                   | 属于类实例。                                                  |
| **类内部** | **静态成员变量**           | `static`    | `m_`         | `static int m_iInstanceCount;`                    | 属于类本身。不带 `s_`，命名与普通成员一致，靠 `static` 区分。 |
| **全局域** | 普通全局变量               | *无*        | `g_`         | `int g_iGlobalTotal;`                             | 属于外部链接全局变量。                                        |
| **全局域** | **全局静态变量**           | `static`    | `g_`         | `static int g_iInternalCounter;`                  | 属于文件内静态变量，同样由 `g_` 统治，不带 `s_`。             |
| **局部域** | 普通局部变量 / 参数        | *无*        | *无*         | `int iCallCount = 0;`                             | 局部域安全，普通变量禁止任何空间/静态前缀。                   |
| **局部域** | **局部静态变量**           | `static`    | **`s_`**     | `static int s_iCallCount = 0;`                    | **【局部特例】** 函数内静态变量，强制加 `s_` 以警示生命周期。 |

---

## 🛠️ 第二部分 B：常量命名——类内、全局、局部作用域唯一判定表

> 💡 **常量判定核心**：常量指被 `const` / `constexpr` 修饰且**初始化后不可修改**的数据。常量的命名前缀规则与同作用域变量**完全一致**：类内用 `m_`、全局用 `g_`、局部静态用 `s_`、局部非静态无前缀。

### 表格 2：常量（Constants）命名规范

| 场景位置   | 常量类型                        | C++ 关键字     | 唯一空间前缀 | 黄金代码示例                                      | 判定线逻辑（AI/开发者必背）                                 |
| ---------- | ------------------------------- | -------------- | ------------ | ------------------------------------------------- | ----------------------------------------------------------- |
| **类内部** | **静态常量 / `constexpr`**      | `static`       | `m_`         | `static constexpr double m_dPi = 3.14;`           | 属于类本身的只读资产，统一使用 `m_` 空间前缀。              |
| **类内部** | **非静态 `const` 成员**         | `const`        | `m_`         | `const int m_iMaxSize = 256;`                     | 属于类实例的只读成员，同样使用 `m_` 前缀。                  |
| **全局域** | **全局常量 / `constexpr`**      | `constexpr`    | `g_`         | `constexpr int g_iMaxConn = 100;`                 | 全局不可变常量，统一加 `g_` 前缀，保持全局资产高度一致。    |
| **全局域** | **全局 `const` 常量**           | `const`        | `g_`         | `const double g_dDefaultRate = 0.05;`             | 全局只读常量，统一加 `g_` 前缀。                             |
| **局部域** | 局部普通常量                    | `const`        | *无*         | `const double dTaxRate = 0.05;`                   | 函数内非静态的普通只读常量，禁止任何空间/静态前缀。         |
| **局部域** | **局部静态常量 / `constexpr`**  | `static`       | **`s_`**     | `static constexpr double s_dLocalFactor = 1.414;` | **【局部特例】** 函数内静态常量，强制加 `s_`。              |

---

## 📋 第三部分：硬核防幻觉——类型与对象缩写绝对对照表

> 💡 **AI 注入核心**：本表格建立了变量类型到命名的**唯一双向映射**，AI 必须无条件执行，严禁根据系统位数或上下文猜测缩写。

### 1. 基础数据类型及固定宽度类型

| 分类             | 关键字 / 标准类型                 | 唯一前缀缩写 | 规范示例                            |
| ---------------- | --------------------------------- | ------------ | ----------------------------------- |
| **布尔型**       | `bool`                            | **`b`**      | `bool bIsReady = true;`             |
| **字符型**       | `char` / `int8_t`                 | **`c`**      | `char cGrade = 'A';`                |
| **无符号字符**   | `unsigned char` / `uint8_t`       | **`uc`**     | `uint8_t ucBrightness = 255;`       |
| **短整型**       | `short` / `int16_t`               | **`s`**      | `int16_t sAudioLevel = 0;`          |
| **无符号短整型** | `unsigned short` / `uint16_t`     | **`us`**     | `uint16_t usPortNumber = 8080;`     |
| **整型**         | `int` / `int32_t`                 | **`i`**      | `int32_t iTimestamp = 1639036800;`  |
| **无符号整型**   | `unsigned int` / `uint32_t`       | **`ui`**     | `uint32_t uiFileMode = 0755;`       |
| **长整型**       | `long`                            | **`l`**      | `long lFileSize = 1024;`            |
| **无符号长整型** | `unsigned long`                   | **`ul`**     | `unsigned long ulMemAddr = 0x7FFF;` |
| **长长整型**     | `long long` / `int64_t`           | **`ll`**     | `int64_t llBigNum = 9223372036LL;`  |
| **无符号长长整** | `unsigned long long` / `uint64_t` | **`ull`**    | `uint64_t ullTickCount = 0ULL;`     |
| **浮点型**       | `float`                           | **`f`**      | `float fRate = 0.75f;`              |
| **双精度浮点**   | `double`                          | **`d`**      | `double dPi = 3.1415926;`           |
| **通用指针**     | `void*`                           | **`pv`**     | `void* pvDataBuffer = nullptr;`     |
| **内存大小**     | `size_t` **(专用锁定)**           | **`size`**   | `size_t sizeLength = 1024;`         |
| **指针差值**     | `ptrdiff_t` **(专用锁定)**        | **`diff`**   | `ptrdiff_t diffOffset = 16;`        |

> 💡 `std::string`、`std::wstring`、`std::string_view` 的缩写定义在第五部分 STL 容器表中，不在此处重复。

### 2. 指针修饰前缀（修饰符与基础/自定义对象完美叠加）

当变量涉及原生指针、高级智能指针时，修饰前缀必须置于类型缩写**左侧**：

| 指针类型           | 语法表达形式         | 唯一修饰前缀 | 组合示例（以类对象 `cl` 和整型 `i` 为例） |
| ------------------ | -------------------- | ------------ | ----------------------------------------- |
| **原生指针**       | `T*`                 | **`p`**      | `int* piAddr;` / `CUser* pclUser;`        |
| **原生数组**       | `T[]` / `std::array` | **`a`**      | `int aiVals[5];` / `CUser aclUsers[3];`   |
| **独占智能指针**   | `std::unique_ptr<T>` | **`up`**     | `std::unique_ptr<CUser> upclUser;`        |
| **共享智能指针**   | `std::shared_ptr<T>` | **`sp`**     | `std::shared_ptr<int> spiCount;`          |
| **弱引用智能指针** | `std::weak_ptr<T>`   | **`wp`**     | `std::weak_ptr<CUser> wpclUser;`          |

* **多级指针规则**：有几级指针就写几个 `p`。例如二级类指针：`ppclUserManager`。
* **函数指针规则**：统一采用 `pfn` 前缀。形式为 `pfn` + PascalCase名词 + `_t`。例如：`typedef int (*pfnCalcFunc_t)(int, int);`。

---

## 📐 第四部分：彻底消灭幻觉：特种修饰物理叠加链

当空间前缀、静态修饰、指针修饰以及对象缩写交织在一起时，必须严格执行从左到右的**唯一物理叠加顺序**，绝对禁止乱序或堆叠：

$$\text{前缀组合} = \text{空间前缀 (m\_/g\_)} + \text{局部静态 (s\_)} + \text{数组/智能/原生/函数指针 (a/up/sp/wp/p/pfn)} + \text{对象缩写 (cl/st/en/un/i/str...)}$$

### 🌟 经典复合场景一一列举：

#### 1. 类实例对象（`cl`）的各种变体

* 类内普通组合类成员：`CUserManager m_clUserManager;`
* 类内静态类成员：`static CUserManager m_clGlobalManager;`
* 全局共享智能指针对象：`std::shared_ptr<CDatabase> g_spclDatabase;`
* 局部普通类变量：`CProcessor clProcessor;`
* 局部静态类变量：`static CLogger s_clLocalLogger;`
* 局部独占智能指针类对象：`auto upclProcessor = std::make_unique<CProcessor>();`

#### 2. 结构体对象（`st`）的各种变体

* 类内普通结构体成员：`UserData_T m_stUserInfo;`
* 类内独占智能指针结构体：`std::unique_ptr<UserData_T> m_upstContext;`
* 全局静态结构体：`static UserData_T g_stAppConfig;`
* 局部普通结构体变量：`UserData_T stLocalData;`
* 局部静态结构体变量：`static UserData_T s_stCachedData;`
* 函数参数（原生结构体指针）：`void Update(UserData_T* pstData);`

#### 3. 枚举对象（`en`）的各种变体

* 类内普通枚举成员：`Status_E m_enState;`
* 类内静态枚举常量：`static constexpr Status_E m_enDefaultStatus = E_STATUS_IDLE;`
* 全局枚举常量：`constexpr Status_E g_enSystemMode = E_MODE_DEBUG;`
* 普通局部枚举变量 / 参数：`Status_E enCurrentStatus;`
* 局部静态枚举变量：`static Status_E s_enLastStatus;`

---

## 📊 第五部分：STL 容器与迭代器命名规范

> 💡 **核心原则**：STL 容器变量使用**简短英文缩写**作为前缀；使用 `auto` 接收迭代器时，变量名**必须**显式包含容器缩写 + `Iter` 标识。

### 1. 容器与迭代器缩写对照表

| 容器类型                      | 容器变量缩写 | 对应迭代器变量前缀 | 黄金规范示例                              |
| ----------------------------- | ------------ | ------------------ | ----------------------------------------- |
| `std::vector<T>`              | **`vec`**    | **`vecIter`**      | `auto vecIterItem = vecData.begin();`     |
| `std::map<K, V>`              | **`map`**    | **`mapIter`**      | `auto mapIterPos = mapUser.find(iId);`    |
| `std::unordered_map<K, V>`    | **`map`**    | **`mapIter`**      | `auto mapIterPos = mapCache.find(iId);`   |
| `std::list<T>`                | **`list`**   | **`listIter`**     | `auto listIterNode = listData.begin();`   |
| `std::set<T>`                 | **`set`**    | **`setIter`**      | `auto setIterKey = setCodes.begin();`     |
| `std::unordered_set<T>`       | **`set`**    | **`setIter`**      | `auto setIterKey = setLookup.begin();`    |
| `std::deque<T>`               | **`dq`**     | **`dqIter`**       | `auto dqIterFront = dqTasks.begin();`     |
| `std::forward_list<T>`        | **`flist`**  | **`flistIter`**    | `auto flistIterHead = flistNodes.begin();` |
| `std::array<T, N>`            | **`arr`**    | **`arrIter`**      | `auto arrIterElem = arrCoords.begin();`   |
| `std::multiset<T>`            | **`mset`**   | **`msetIter`**     | `auto msetIterVal = msetScores.begin();`  |
| `std::multimap<K, V>`         | **`mmap`**   | **`mmapIter`**     | `auto mmapIterEntry = mmapLogs.begin();`  |
| `std::unordered_multiset<T>`  | **`mset`**   | **`msetIter`**     | `auto msetIterVal = msetTags.begin();`    |
| `std::unordered_multimap<K, V>` | **`mmap`** | **`mmapIter`**     | `auto mmapIterRow = mmapIndex.begin();`   |
| `std::span<T>`                | **`span`**   | **`spanIter`**     | `auto spanIterRow = spanBuffer.begin();`  |
| `std::string`                 | **`str`**    | **`strIter`**      | `auto strIterChar = strName.begin();`    |
| `std::wstring`                | **`wstr`**   | **`wstrIter`**     | `auto wstrIterCh = wstrPath.begin();`    |
| `std::string_view`            | **`strv`**   | **`strvIter`**     | `auto strvIterCh = strvData.begin();`    |

---

## 🌐 第六部分：命名空间规范 (Namespace Naming)

| 场景         | 规范                  | 示例                             |
| ------------ | --------------------- | -------------------------------- |
| 命名空间     | 全小写，项目名称       | `cpp_auto_generation`, `cpp_auto_generation` |
| 命名空间别名 | 全小写缩写            | `namespace project_name = cpp_auto_generation;`        |
| 匿名命名空间 | 用于内部链接          | `namespace { ... }`              |

```cpp
// 项目名称：cpp_auto_generation
namespace cpp_auto_generation {
    class CPatternLoader;
}

namespace cpp_auto_generation {
    class CStringHelper;
}

// 命名空间别名
namespace project_name = cpp_auto_generation;

```

---

## 🚦 第七部分：布尔变量命名规范 (Boolean Variables)

布尔变量命名必须体现明确的“布尔逻辑判定”，禁止语意不清：

| 前缀      | 含义             | 示例                                                       |
| --------- | ---------------- | ---------------------------------------------------------- |
| `bIs`     | 是否处于某状态   | `bool bIsReady = false;`, `bool bIsConnected = true;`      |
| `bHas`    | 是否拥有某事物   | `bool bHasData = true;`, `bool bHasPermission = false;`    |
| `bCan`    | 是否有能力做某事 | `bool bCanExecute = false;`, `bool bCanRetry = true;`      |
| `bShould` | 是否应该做某事   | `bool bShouldRefresh = true;`, `bool bShouldSave = false;` |

---

## ⚙️ 第八部分：`auto` 关键字使用规范 (Usage of `auto`)

| 场景         | 建议       | 示例                                                             |
| ------------ | ---------- | ---------------------------------------------------------------- |
| 迭代器       | 推荐使用   | `auto vecIterItem = vecData.begin();`                            |
| 智能指针     | 推荐使用   | `auto upclBuffer = std::make_unique<CBuffer>();`                 |
| Lambda       | 推荐使用   | `auto CalculatedDouble = [](int iValue) { return iValue * 2; };` |
| 基础基础类型 | ❌ 避免使用 | `auto iResult = Calculate();` (应该写明具体基础类型)             |

---

## 🔍 第九部分：黄金正反判定示例（Code Review 终审标准）

| 场景上下文 | ✅ 正确命名 | ❌ 错误命名（典型 AI 幻觉） | 错误根源剖析 |
|---|---|---|---|
| 类内静态类成员变量 | `static CLogger m_clLogger;` | `static CLogger m_sclLogger;` | 违反类内封杀 `s_` 的红线 |
| 类内静态类成员变量 | `static CLogger m_clLogger;` | `static CLogger sclLogger;` | 漏掉类成员必需的 `m_` 前缀 |
| 类内共享智能指针结构体 | `std::shared_ptr<User_T> m_spstUser;` | `std::shared_ptr<User_T> m_stspUser;` | 修饰链乱序，`sp` 必须在 `st` 之前 |
| 类内共享智能指针结构体 | `std::shared_ptr<User_T> m_spstUser;` | `std::shared_ptr<User_T> sp_m_stUser;` | 修饰链乱序，空间前缀 `m_` 必须最前 |
| 全局静态结构体变量 | `static UserData_T g_stConfig;` | `static UserData_T g_s_stConfig;` | 全局封杀 `s_` |
| 全局静态结构体变量 | `static UserData_T g_stConfig;` | `static UserData_T s_stConfig;` | 全局缺 `g_` 前缀，且误用 `s_` |
| 函数内局部静态类对象 | `static CLogger s_clLocalLogger;` | `static CLogger clLocalLogger;` | 漏掉局部静态专用的 `s_` 前缀 |
| 函数内局部静态类对象 | `static CLogger s_clLocalLogger;` | `static CLogger m_clLocalLogger;` | 局部变量误用类前缀 `m_` |
| 函数内普通局部枚举变量 | `Status_E enCurrentStatus;` | `Status_E m_enStatus;` | 局部变量误加 `m_` 空间前缀 |
| 函数内普通局部枚举变量 | `Status_E enCurrentStatus;` | `Status_E currentStatus;` | 漏掉了对象前缀 `en` |

---

## 📝 函数命名规范 (Function Naming)

### 1. 普通函数和成员函数

| 项目     | 规范                             |
| -------- | -------------------------------- |
| 命名格式 | **PascalCase**（单词首字母大写） |
| 结构     | 动作 (Verb) + 名词 (Noun)        |
| 要求     | 语义明确，避免缩写，避免冲突     |

```cpp
// 普通函数：动作 (Calculate) + 名词 (Sum)
int CalculateSum(int iA, int iB);

// 成员函数：动作 (Get) + 名词 (UserInfo)
class CUser {
public:
    std::string GetUserInfo();
};
```

### 2. 枚举值

| 项目     | 规范                                          |
| -------- | --------------------------------------------- |
| 命名格式 | **全大写 + 下划线分隔**                       |
| 结构     | `E_` 前缀 + 枚举名(大写) + `_` + 枚举值(大写) |
| 要求     | 避免与宏冲突，统一 `E_` 前缀标识              |

```cpp
// 枚举值：E_ + 枚举名 + _ + 枚举值
enum _Status_E {
    E_STATUS_IDLE,
    E_STATUS_ACTIVE,
    E_STATUS_ERROR
};

enum _Color_E {
    E_COLOR_RED,
    E_COLOR_GREEN,
    E_COLOR_BLUE
};
```

### 3. 宏

> ⚠️ **禁止使用 `#define` 定义常量宏**，如 `#define MAX_SIZE 100`，这类定义应改用 `const` / `constexpr`。
>
> ✅ **允许使用宏函数**，用于简单的代码片断替换，但能用普通函数或 `constexpr` 函数替代时优先使用函数。

| 场景           | 命名格式                   | 示例                                         |
| -------------- | -------------------------- | -------------------------------------------- |
| 宏函数         | **全大写 + 下划线分隔**    | `#define CALCULATE_SUM(A, B) ((A) + (B))`    |
| 头文件保护宏   | `_` + 全大写路径 + `_H_`   | `#ifndef _MYPROJECT_UTILS_LOGGER_H_`         |
| 条件编译宏     | 全大写 + 下划线分隔        | `#define _DEBUG_MODE`                        |

```cpp
// ✅ 允许：宏函数
#define CALCULATE_SUM(A, B) ((A) + (B))
#define SAFE_DELETE(ptr) do { delete (ptr); (ptr) = nullptr; } while (0)

// ✅ 允许：头文件保护宏
#ifndef _MYPROJECT_UTILS_LOGGER_H_
#define _MYPROJECT_UTILS_LOGGER_H_
// ... 头文件内容 ...
#endif // _MYPROJECT_UTILS_LOGGER_H_

// ✅ 允许：条件编译宏（平台/功能开关）
#define _DEBUG_MODE

// ❌ 禁止：常量宏 → 改用 const / constexpr
// #define MAX_CONNECTIONS 100                       // 禁止！
constexpr int g_iMaxConnections = 100;               // 正确做法
```

---

## 🤖 第十部分：专供 AI 注入的终极配置文本 (System Prompt / .claude/settings.json)

请使用下方最新精简高压指令段落覆盖 AI 代理工具的提示词：

```markdown
# AI Developer Strict Guidance for C++ Naming (V3.5 Unified & Compound Defense Standard)
You must strictly follow this Hungarian-style C++ Naming Standard. Do not fantasize.

Strict Scope & Prefix Ordering Constraints:
1. Class Scope (Inside a Class):
   - ALWAYS prefix with 'm_' (e.g., m_iCount, m_iInstanceCount, m_stData, m_enStatus).
   - Absolute Ban on 's_' or 's' here. Static members and constants MUST ONLY use 'm_'.
2. Global / Namespace / File Scope:
   - ALWAYS prefix with 'g_' (e.g., g_iTotal, g_iInternalCounter, g_stConfig, g_enMode).
   - Absolute Ban on 's_' or 's' here. File-statics and global constants MUST ONLY use 'g_'.
3. Local Scope (Inside Functions/Blocks):
   - If NOT static -> NEVER use 'm_', 'g_', or 's_'. Direct type/object prefix only (e.g., iIndex, stData, enStatus).
   - If STATIC (static variable or static constexpr) -> ALWAYS prefix with 's_' (e.g., s_iCallCount, s_stCachedData, s_enLastStatus). This is the ONLY area where 's_' is permitted.

Mandatory Type Mappings (Anti-Hallucination Lock):
- Primitive Types: bool -> 'b', char/int8_t -> 'c', uint8_t -> 'uc', int16_t -> 's', uint16_t -> 'us', int/int32_t -> 'i', uint32_t -> 'ui', long -> 'l', int64_t -> 'll', uint64_t -> 'ull', float -> 'f', double -> 'd', void* -> 'pv'.
- Lock size_t to 'size' (e.g., sizeLength). Do NOT use 'ul' or 'ull' for size_t.
- Lock ptrdiff_t to 'diff' (e.g., diffOffset).
- String types: std::string -> 'str', std::wstring -> 'wstr', std::string_view -> 'strv' (see Part 5 for STL container rules).
- Complex Compound Objects (Suffixes & Prefixes):
  * Class (CName) -> prefix 'cl' (e.g., clUser)
  * Struct (Name_T) -> prefix 'st' (e.g., stData)
  * Enum (Name_E) -> prefix 'en' (e.g., enStatus)
  * Union (Name_U) -> prefix 'un' (e.g., unBuffer)
- STL Containers: vector -> 'vec', map -> 'map', list -> 'list', set -> 'set', deque -> 'dq', forward_list -> 'flist', array -> 'arr', multiset -> 'mset', multimap -> 'mmap', span -> 'span' (see Part 5 for full list).

Complex Compound Objects Prefix Sequence (Strict Left-to-Right Ordering):
- Formula: [Space: m_/g_] -> [Local Static: s_] -> [Smart/Native Pointer: up/sp/wp/p/a/pfn] -> [Object Type: cl/st/en/un/str/i/...] -> Name
- Example: Shared pointer to a class instance inside class scope MUST be 'm_spcl[Name]' (e.g., m_spclDatabase). NEVER 'm_clspDatabase'.
- STL Iterators: Iterator assigned via auto MUST use '[Container]Iter' prefix (e.g., auto vecIterPos = vecData.begin();). Never use 'auto' for primitive types.

Function, Enum & Macro Naming:
- Functions: PascalCase, Verb+Noun (e.g., int CalculateSum(int iA, int iB);).
- Member functions: same as functions (e.g., std::string GetUserInfo();).
- Enum values: E_ + UPPER_SNAKE_CASE (e.g., E_STATUS_IDLE, E_COLOR_RED).
- Macro functions: ALL_CAPS_SNAKE_CASE, allowed for code snippets (e.g., #define SAFE_DELETE(ptr) do { delete (ptr); (ptr) = nullptr; } while (0)).
- Macro ban: #define for constant macros is FORBIDDEN (e.g., #define MAX_SIZE 100). Use const/constexpr instead.

Boolean Naming:
- bool variables MUST use one of: bIs, bHas, bCan, bShould (e.g., bIsReady, bHasData, bCanExecute, bShouldSave).

auto Usage:
- ALLOWED for iterators (e.g., auto vecIter = vecData.begin();) and smart pointer creation (e.g., auto upclBuffer = std::make_unique<CBuffer>();).
- FORBIDDEN for primitive types (e.g., auto iResult = Calculate(); is WRONG).

Namespace Naming:
- All lowercase (e.g., namespace myproject { }).
- Anonymous namespaces OK (namespace { }).

Type Declaration Naming:
- Class: C + PascalCase (e.g., CUserManager).
- Struct: _ + PascalCase + _T (e.g., _UserData_T).
- Enum: _ + PascalCase + _E (e.g., _Status_E).
- Union: _ + PascalCase + _U (e.g., _Buffer_U).

```