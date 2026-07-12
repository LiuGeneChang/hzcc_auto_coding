# C++ 代码命名规范 (C++ Naming Standard)

> **版本**：V3.5 (全面消除 AI 幻觉与内存驱动精炼版)  
> **状态**：正式发布  
> **适用对象**：全体开发人员 及 内部接入的所有 AI 编码助手 (Claude Code, Copilot 等)

---

## 目录

- [一、命名总则：黄金拼接公式与作用域](#一命名总则黄金拼接公式与作用域)
    - [1.1 主作用域排他律](#11-主作用域排他律)
    - [1.2 复合对象映射表](#12-复合对象映射表)
- [二、变量与常量命名规范](#二变量与常量命名规范)
    - [2.1 变量命名判定表](#21-变量命名判定表)
    - [2.2 常量命名判定表](#22-常量命名判定表)
- [三、数据类型与指针修饰缩写](#三数据类型与指针修饰缩写)
    - [3.1 基础类型缩写对照表](#31-基础类型缩写对照表)
    - [3.2 指针修饰前缀叠加规则](#32-指针修饰前缀叠加规则)
- [四、STL 容器与迭代器命名规范](#四stl-容器与迭代器命名规范)
    - [4.1 容器与迭代器缩写对照表](#41-容器与迭代器缩写对照表)
- [五、函数命名规范](#五函数命名规范)
    - [5.1 普通函数与成员函数](#51-普通函数与成员函数)
- [六、命名空间规范](#六命名空间规范)
- [七、正反示例对照表](#七正反示例对照表)

---

## 一、命名总则：黄金拼接公式与作用域

任何变量、常量的命名，必须严格遵循以下**黄金物理拼接公式**，禁止自行组合或省略中间步骤：

$$\text{变量名} = \text{空间前缀 (m\_/g\_)} + \text{局部静态 (s\_)} + \text{数组/智能/原生 (a/up/sp/wp/p)} + \text{对象/类型缩写 (cl/st/en/un/i/str/vec/...)} + \text{PascalCase 名词}$$

### 1.1 主作用域排他律

任何变量**有且仅能**属于以下三种主作用域之一，前缀**绝对禁止堆叠或自行发明**：

*   **类内部 (Class Scope)**：强制统一以 `m_` 开头。
*   **全局/文件域 (Global / Namespace Scope)**：强制统一以 `g_` 开头（带下划线）。
*   **局部作用域 (Local Scope / 函数内)**：**绝对禁止** `m_` 和 `g_` 前缀。若非静态，直接以类型/复合对象缩写开头。

### 1.2 复合对象映射表

为了防止 AI 混淆复合对象的“自定义类型别名”与“实例化对象前缀”，硬性规定必须严格成对出现。复合对象的实例变量与成员命名也必须与第一部分的黄金物理拼接公式保持一致。

下表同时定义类型名称、类型别名、对象前缀和复合类型成员命名规范：

| 复合对象类型 | 类型名称规范 | 类型别名定义规范 | 实例化对象唯一前缀 | 成员命名规范 |
| :--- | :--- | :--- | :--- | :--- |
| **类 (class)** | `C` + PascalCase | *无别名要求* | **`cl`** | 黄金公式 |
| **结构体 (struct)** | `_` + PascalCase + `_T` | `using 名词_T = _名词_T;` | **`st`** | 黄金公式（无 `m_`） |
| **枚举 (enum)** | `_` + PascalCase + `_E` | `using 名词_E = _名词_E;` | **`en`** | `E_`+全大写词组 |
| **共用体 (union)** | `_` + PascalCase + `_U` | `using 名词_U = _名词_U;` | **`un`** | 黄金公式（无 `m_`） |

---

## 二、变量与常量命名规范

> ⚠️ **防幻觉红线（全网隔离令）**：特种静态修饰 `s_` **只可用于函数/局部大括号 `{}` 内的局部静态变量**，在类内、全局或任何其他上下文（包括模板生成、宏展开、代码生成场景）一律禁止出现。类/全局的静态生命周期应仅由 C++ 关键字 `static` 表达，并使用空间前缀 `m_`/`g_` 进行命名区分。

### 2.1 变量命名判定表

| 场景位置 | 变量类型 | C++ 关键字 | 唯一空间前缀 | 黄金代码示例 | 判定线逻辑（AI/开发者必背） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **类内部** | 普通成员变量 | *无* | `m_` | `int m_iCount;` | 属于类实例。 |
| **类内部** | **静态成员变量** | `static` | `m_` | `static int m_iInstanceCount;` | 属于类本身。不带 `s_`，命名与普通成员一致，靠 `static` 区分。 |
| **全局域** | 普通全局变量 | *无* | `g_` | `int g_iGlobalTotal;` | 属于外部链接全局变量。 |
| **全局域** | **全局静态变量** | `static` | `g_` | `static int g_iInternalCounter;` | 属于文件内静态变量，同样由 `g_` 统治，不带 `s_`。 |
| **局部域** | 普通局部变量 / 参数 | *无* | *无* | `int iCallCount = 0;` | 局部域安全，普通变量禁止任何空间/静态前缀。 |
| **局部域** | **局部静态变量** | `static` | **`s_`** | `static int s_iCallCount = 0;` | **【局部特例】** 函数内静态变量，强制加 `s_` 以警示生命周期。 |

---

### 2.2 常量命名判定表

> 💡 **常量判定核心**：常量指被 `const` / `constexpr` 修饰且**初始化后不可修改**的数据。常量的命名前缀规则与同作用域变量一致：类内用 `m_`、全局用 `g_`、局部静态用 `s_`、局部非静态无前缀。

| 场景位置 | 常量类型 | C++ 关键字 | 唯一空间前缀 | 黄金代码示例 | 判定线逻辑（AI/开发者必背） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **类内部** | **静态常量 / `constexpr`** | `static` | `m_` | `static constexpr double m_dPi = 3.14;` | 属于类本身的只读资产，统一使用 `m_` 空间前缀。 |
| **类内部** | **非静态 `const` 成员** | `const` | `m_` | `const int m_iMaxSize = 256;` | 属于类实例的只读成员，同样使用 `m_` 前缀。 |
| **全局域** | **全局常量 / `constexpr`** | `constexpr` | `g_` | `constexpr int g_iMaxConn = 100;` | 全局不可变常量，统一加 `g_` 前缀，保持全局资产高度一致。 |
| **全局域** | **全局 `const` 常量** | `const` | `g_` | `const double g_dDefaultRate = 0.05;` | 全局只读常量，统一加 `g_` 前缀。 |
| **局部域** | 局部普通常量 | `const` | *无* | `const double dTaxRate = 0.05;` | 函数内非静态的普通只读常量，禁止任何空间/静态前缀。 |
| **局部域** | **局部静态常量 / `constexpr`** | `static` | **`s_`** | `static constexpr double s_dLocalFactor = 1.414;` | **【局部特例】** 函数内静态常量，强制加 `s_`。 |

---

## 三、数据类型与指针修饰缩写

> 💡 **AI 注入核心**：本表格建立了变量类型到命名的**唯一双向映射**，AI 必须无条件执行，严禁根据系统位数或上下文猜测缩写。

### 3.1 基础类型缩写对照表

| 分类 | 关键字 / 标准类型 | 唯一前缀缩写 | 规范示例 |
| :--- | :--- | :--- | :--- |
| **布尔型** | `bool` | **`b`（使用语义前缀，如 `bIs`/`bHas`/`bCan`）** | `bool bIsReady = true;` |
| **字符型** | `char` / `int8_t` | **`c`** | `char cGrade = 'A';` |
| **无符号字符** | `unsigned char` / `uint8_t` | **`uc`** | `uint8_t ucBrightness = 255;` |
| **短整型** | `short` / `int16_t` | **`s`** | `int16_t sAudioLevel = 0;` |
| **无符号短整型** | `unsigned short` / `uint16_t` | **`us`** | `uint16_t usPortNumber = 8080;` |
| **整型** | `int` / `int32_t` | **`i`** | `int32_t iTimestamp = 1639036800;` |
| **无符号整型** | `unsigned int` / `uint32_t` | **`ui`** | `uint32_t uiFileMode = 0755;` |
| **长整型** | `long` | **`l`** | `long lFileSize = 1024;` |
| **无符号长整型** | `unsigned long` | **`ul`** | `unsigned long ulMemAddr = 0x7FFF;` |
| **长长整型** | `long long` / `int64_t` | **`ll`** | `int64_t llBigNum = 9223372036LL;` |
| **无符号长长整** | `unsigned long long` / `uint64_t` | **`ull`** | `uint64_t ullTickCount = 0ULL;` |
| **浮点型** | `float` | **`f`** | `float fRate = 0.75f;` |
| **双精度浮点** | `double` | **`d`** | `double dPi = 3.1415926;` |
| **通用指针** | `void*` | **`pv`** | `void* pvDataBuffer = nullptr;` |
| **内存大小** | `size_t` **(专用锁定)** | **`size`** | `size_t sizeLength = 1024;` |
| **指针差值** | `ptrdiff_t` **(专用锁定)** | **`diff`** | `ptrdiff_t diffOffset = 16;` |

> 💡 `std::string`、`std::wstring`、`std::string_view` 的缩写定义在第四部分 STL 容器表中，不在此处重复。

### 3.2 指针修饰前缀叠加规则

当变量涉及原生指针、原生数组或智能指针时，修饰前缀必须置于类型缩写**左侧**：

| 指针类型 | 语法表达形式 | 唯一修饰前缀 | 组合示例（以类对象 `cl` 和整型 `i` 为例） |
| :--- | :--- | :--- | :--- |
| **原生指针** | `T*` | **`p`** | `int* piAddr;` / `CUser* pclUser;` |
| **原生数组** | `T[]` / `std::array` | **`a`** | `int aiVals[5];` / `CUser aclUsers[3];` |
| **独占智能指针** | `std::unique_ptr<T>` | **`up`** | `std::unique_ptr<CUser> upclUser;` |
| **共享智能指针** | `std::shared_ptr<T>` | **`sp`** | `std::shared_ptr<int> spiCount;` |
| **弱引用智能指针** | `std::weak_ptr<T>` | **`wp`** | `std::weak_ptr<CUser> wpclUser;` |

*   **多级指针规则**：有几级指针就写几个 `p`。例如二级类指针：`ppclUserManager`。

---

## 四、STL 容器与迭代器命名规范

> 💡 **核心原则**：STL 容器变量使用**简短英文缩写**作为前缀；使用 `auto` 接收迭代器时，变量名**必须**显式包含容器缩写 + `Iter` 标识。

### 4.1 容器与迭代器缩写对照表

| 容器类型 | 容器变量缩写 | 对应迭代器变量前缀 | 黄金规范示例 |
| :--- | :--- | :--- | :--- |
| `std::vector<T>` | **`vec`** | **`vecIter`** | `auto vecIterItem = vecData.begin();` |
| `std::map<K, V>` | **`map`** | **`mapIter`** | `auto mapIterPos = mapUser.find(iId);` |
| `std::unordered_map<K, V>` | **`map`** | **`mapIter`** | `auto mapIterPos = mapCache.find(iId);` |
| `std::list<T>` | **`list`** | **`listIter`** | `auto listIterNode = listData.begin();` |
| `std::set<T>` | **`set`** | **`setIter`** | `auto setIterKey = setCodes.begin();` |
| `std::unordered_set<T>` | **`set`** | **`setIter`** | `auto setIterKey = setLookup.begin();` |
| `std::deque<T>` | **`dq`** | **`dqIter`** | `auto dqIterFront = dqTasks.begin();` |
| `std::forward_list<T>` | **`flist`** | **`flistIter`** | `auto flistIterHead = flistNodes.begin();` |
| `std::array<T, N>` | **`arr`** | **`arrIter`** | `auto arrIterElem = arrCoords.begin();` |
| `std::multiset<T>` | **`mset`** | **`msetIter`** | `auto msetIterVal = msetScores.begin();` |
| `std::multimap<K, V>` | **`mmap`** | **`mmapIter`** | `auto mmapIterEntry = mmapLogs.begin();` |
| `std::unordered_multiset<T>` | **`mset`** | **`msetIter`** | `auto msetIterVal = msetTags.begin();` |
| `std::unordered_multimap<K, V>` | **`mmap`** | **`mmapIter`** | `auto mmapIterRow = mmapIndex.begin();` |
| `std::span<T>` | **`span`** | **`spanIter`** | `auto spanIterRow = spanBuffer.begin();` |
| `std::string` | **`str`** | **`strIter`** | `auto strIterChar = strName.begin();` |
| `std::wstring` | **`wstr`** | **`wstrIter`** | `auto wstrIterCh = wstrPath.begin();` |
| `std::string_view` | **`strv`** | **`strvIter`** | `auto strvIterCh = strvData.begin();` |

---

## 五、函数命名规范

### 5.1 普通函数与成员函数

| 项目 | 规范 |
| :--- | :--- |
| 命名格式 | **PascalCase**（单词首字母大写） |
| 结构 | 动作 (Verb) + 名词 (Noun) |
| 要求 | 语义明确，避免缩写，避免冲突 |

```cpp
// 普通函数：动作 (Calculate) + 名词 (Sum)
int CalculateSum(int iA, int iB);

// 成员函数：动作 (Get) + 名词 (UserInfo)
class CUser {
public:
    std::string GetUserInfo();
};
```

---

## 六、命名空间规范

| 场景 | 规范 | 示例 |
| :--- | :--- | :--- |
| 命名空间 | 全小写，项目名称 | `cpp_auto_generation` |
| 命名空间别名 | 全小写缩写 | `namespace project_name = cpp_auto_generation;` |
| 匿名命名空间 | 用于内部链接 | `namespace { ... }` |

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

## 七、正反示例对照表

| 场景上下文 | ✅ 正确命名 | ❌ 错误命名（典型 AI 幻觉） | 错误根源剖析 |
| :--- | :--- | :--- | :--- |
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