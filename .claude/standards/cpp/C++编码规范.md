# C++ 编码规范

## 概述

### 0.1 目的

- 保证代码**清晰、简洁**，使其易于理解、维护和重构，降低长期维护成本。
- 统一编码风格，减少因风格差异导致的代码审查成本，并确保新代码与现有代码保持**风格一致**。
- 通过强制性规则规避 C++ 常见陷阱（内存泄漏、对象生命周期错误、异常安全问题等），提高代码的**健壮性和稳定性**。
- 在充分利用 C++ 高性能优势的同时，确保核心通信部件等高可靠性模块的安全运行。

### 0.2 核心原则

1. **清晰第一** – 清晰性是可维护、可重构程序的首要特征。优先编写逻辑清晰、自解释的代码，避免过度优化和晦涩技巧。
2. **简洁为美** – 简洁的代码易于理解和实现。应避免不必要的复杂性（如过度的模板元编程或设计模式），只在确实需要时才引入。
3. **风格一致** – 新代码应与项目既有代码保持风格一致。当本规范与 C 语言编程规范冲突时，以本规范为准。
4. **正确使用 C++** – 深入理解 C++ 的对象模型、内存布局和编译器行为，正确使用拷贝构造、赋值操作、析构、重载等特性，避免误用 STL 和模板导致的隐蔽错误（如迭代器失效、未定义行为等）。
5. **安全高效** – 在追求运行效率的同时，必须确保稳定性。优先采用 RAII、智能指针等技术代替手写 `if-else` 防御式编程，从根本上减少资源泄漏和异常安全风险。
6. **类型安全与资源管理** – 使用强类型（`enum class`、固定宽度整数类型）减少隐式转换隐患；使用智能指针和容器自动管理资源，杜绝手动 `new`/`delete`（除极少数场景）。
7. **最小特权与明确语义** – 数据成员私有，函数参数尽量使用 `const` 引用，限制作用域；命名清晰（遵循 `C++代码命名规范.md`），使代码自文档化。
8. **异常安全与可测试性** – 代码至少提供基本保证（不泄漏资源，状态一致），跨模块边界转错误码；同时保持单一职责、依赖注入，便于单元测试。

### 0.3 命名规范引用（核心速查）

本规范所有标识符必须遵循 `C++代码命名规范.md`：
- 类名：`C` + PascalCase（例 `CUserManager`）
- 类成员：`m_` + 类型缩写 + 名词（例 `m_iCount`）
- **结构体类型**：`struct _` + 名词 + `_T`，**必须**伴随 `using 名词_T = _名词_T;`
- 结构体对象：`st` + 名词（例 `stUserInfo`）
- **枚举类型**：`enum _` + 名词 + `_E`，**必须**伴随 `using 名词_E = _名词_E;`，枚举值 `E_` + 全大写
- **共用体类型**：`union _` + 名词 + `_U`，**必须**伴随 `using 名词_U = _名词_U;`
- 全局变量：`g_` + 类型缩写 + 名词（例 `g_iGlobalCount`）
- 数组：`a` + 类型缩写 + 名词（例 `aiScores`）
- 智能指针：`[类别前缀][类型前缀]`，如 `upiValue`（`unique_ptr<int>`），`spclManager`（`shared_ptr<CManager>`）等。

> **⚠️ 重点提醒**：结构体、枚举、共用体**定义时必须同时定义类型别名**（不可分割）。类成员变量必须带 `m_`，结构体成员**不带** `m_`。

---

## 一、头文件（本章内容仅作结构占位，无额外规则）

- 使用 `#pragma once` 或标准 include guard。
- 头文件应自包含，不依赖隐含包含。
- 尽量前向声明，减少 `#include` 依赖。
- 公共头文件置于独立目录（如 `include/`，仅用户明确要求对外时使用）。

---

## 二、作用域

### 2.1 规则 1：用命名空间隔离符号
```cpp
namespace project { class CConfig {}; }
namespace common { class CConfig {}; }  // 不冲突
```

### 2.2 规则 2：头文件中禁止 `using` 指示符（`using namespace std;` 等）
```cpp
// ❌ 头文件污染全局
using namespace std;

// ✅ 用 std:: 前缀
class CLogger { std::string m_strName; };
```

### 2.3 规则 3：用命名空间函数替代全局函数
```cpp
namespace utils { int Compute(int iA, int iB); }
// 或类静态方法
class CUtils { public: static int Compute(int iA, int iB); };
```

### 2.4 规则 4：用单例替代 class 类型全局变量
```cpp
class CLogger {
public:
    static CLogger& GetInstance() {
        static CLogger clInstance;  // 线程安全（C++11 起）
        return clInstance;
    }
private:
    CLogger() {}
};
```

---

## 三、类

### 3.1 类设计

#### 规则 5：职责单一（Single Responsibility）
```cpp
// ❌ 上帝类
class CUserManager { void AddUser(); void WriteLog(); void SendEmail(); };
// ✅ 分离
class CUserManager { void AddUser(); };
class CLogger { void WriteLog(); };
class CEmailSender { void SendEmail(); };
```

#### 规则 6：数据成员私有，提供必要访问函数
```cpp
class CPerson {
public:
    void SetAge(int iAge) { if (iAge >= 0) m_iAge = iAge; }
    int GetAge() const { return m_iAge; }
private:
    std::string m_strName;
    int m_iAge = 0;
};
```

#### 规则 7：禁止返回成员的可写引用
```cpp
// ❌ 暴露内部
class CAlarm { public: std::string& GetName() { return m_strName; } };
// ✅ 返回 const 引用或设置函数
class CAlarm {
public:
    const std::string& GetName() const { return m_strName; }
    void SetName(const std::string& strName) { m_strName = strName; }
private:
    std::string m_strName;
};
```

#### 规则 8：禁止循环依赖，使用工具类解耦
```cpp
// ❌ 互相依赖 class CWindow; class CRect { CRect(const CWindow&); };
// ✅ 工具类
class CGeometryUtil {
    static CRect ToRect(const CWindow& clWindow);
    static CWindow ToWindow(const CRect& clRect);
};
```

#### 规则 9：对外接口用 PIMPL 隐藏实现
```cpp
// widget.h
class CWidget {
public:
    CWidget(); ~CWidget(); void DoSomething();
private:
    // 结构体前置声明 + 别名（必须同时出现）
    struct _Impl_T;
    using Impl_T = _Impl_T;           // ⚠️ 别名紧随声明
    std::unique_ptr<Impl_T> m_upstImpl; // m_ + up(st) + Impl
};
// widget.cpp
struct CWidget::_Impl_T {
    std::string strName;   // 无 m_
    int iCount;
    void Init() { strName = "default"; iCount = 0; }
};
CWidget::CWidget() : m_upstImpl(std::make_unique<Impl_T>()) { m_upstImpl->Init(); }
CWidget::~CWidget() = default;
```

#### 规则 10：组合优先于继承（is-a 才用 public 继承）
```cpp
// ❌ 继承实现复用（不是 is-a）
class CCar : public CEngine {};
// ✅ 组合
class CCar { CEngine m_clEngine; CWheel m_aclWheels[4]; };  // 数组命名 acl
```

### 3.2 构造与初始化

#### 规则 11：包含成员变量的类必须定义构造函数
```cpp
class CMessage {
public:
    CMessage() : m_uiId(0), m_pcBuf(nullptr) {}
private:
    uint32_t m_uiId;
    char* m_pcBuf;
};
```

#### 规则 12：单参数构造函数加 `explicit`
```cpp
class CError { public: explicit CError(int iCode) : m_iCode(iCode) {} };
```

#### 规则 13：复杂初始化用 `init()` 函数返回错误码，避免构造函数抛异常
```cpp
class CDatabase {
public:
    CDatabase() : m_pclConn(nullptr) {}
    int Init(const std::string& strHost) { m_pclConn = Connect(strHost); return m_pclConn ? 0 : -1; }
private:
    CConnection* m_pclConn;
};
```

### 3.3 赋值与拷贝

#### 规则 14：资源管理类遵循五法则（拷贝构造、拷贝赋值、移动构造、移动赋值、析构）
```cpp
class CBuffer {
public:
    CBuffer(size_t ulSize) : m_pcData(new char[ulSize]) {}
    ~CBuffer() { delete[] m_pcData; }
    CBuffer(const CBuffer& clOther);
    CBuffer& operator=(const CBuffer& clOther);
    CBuffer(CBuffer&& clOther) noexcept;
    CBuffer& operator=(CBuffer&& clOther) noexcept;
private:
    char* m_pcData;
};
```

#### 规则 15：`operator=` 返回 `*this` 引用，检查自赋值
```cpp
CBuffer& CBuffer::operator=(const CBuffer& clOther) {
    if (this == &clOther) return *this;
    // 拷贝逻辑
    return *this;
}
```

### 3.4 析构

#### 规则 16：基类析构函数声明为 `virtual`
```cpp
class CBase { virtual ~CBase() {} };
```

#### 规则 17：构造/析构中不调用虚函数
```cpp
class CBase { public: CBase() { Log(); }  // ❌ 只调用本类版本
    virtual void Log() {}
};
```

### 3.5 继承

#### 规则 18：只用 `public` 继承表达 "is-a"
```cpp
class CHorse {};
class CWhiteHorse : public CHorse {};  // ✅
```

#### 规则 19：禁止重新定义非虚函数
```cpp
// 需要多态时用 virtual + override
class CBase { virtual void Print() { /*...*/ } };
class CDerived : public CBase { void Print() override { /*...*/ } };
```

#### 规则 20：虚函数不用默认参数（默认参数静态绑定）
```cpp
class CBase { virtual void Show(std::string strMsg = "Default"); };
```

#### 规则 21：派生类重写虚函数用 `override` 关键字
```cpp
class CDerived : public CBase { void Show(std::string strMsg) override; };
```

#### 规则 22：继承层次不超过 4 层，超过时用组合替代。

### 3.6 重载

#### 规则 23：操作符重载保持自然语义（如 `+` 做拼接）
```cpp
CMyString operator+(const CMyString& clA, const CMyString& clB) { return Concat(clA, clB); }
```

#### 规则 24：功能不同时用不同函数名，避免重载造成歧义
```cpp
void ProcessByName(const std::string& strName);
void ProcessById(int iId);
```

---

## 四、函数

### 4.1 规则 25：内联函数不超过 10 行
```cpp
inline int GetValue() const { return m_iValue; }  // ✅
// 含复杂逻辑（循环/分支）则不适合内联
```

### 4.2 规则 26：用内联函数/模板替代函数宏
```cpp
template<typename TDataType>
inline TDataType Max(const TDataType& tA, const TDataType& tB) { return tA > tB ? tA : tB; }
```

### 4.3 规则 27：参数必须做合法性检查，否则注释说明
```cpp
int Divide(int iA, int iB) {
    if (iB == 0) throw std::invalid_argument("divisor is zero");
    return iA / iB;
}
// 或注释说明调用者保证非零
```

### 4.4 规则 28：只读参数用 `const T&`，不用指针
```cpp
void Process(const std::string& strName);  // ✅
```

### 4.5 规则 29：删除未使用的参数（注释参数名）
```cpp
void Callback(void* pvData, int /*iSize*/, int /*iFlag*/) { Process(pvData); }
```

### 4.6 规则 30：少用默认参数，用重载替代
```cpp
void Connect(const std::string& strHost, int iPort);
void Connect(const std::string& strHost);  // 重载
```

### 4.7 规则 31：优先使用 Lambda 或 std::function，职责单一，明确捕获
```cpp
// 使用 Lambda 表达式，捕获所需资源，职责单一
auto printSquare = [&cout](int iN) {
    if (iN % 2 == 0) cout << iN * iN;
};

// 使用 std::function 作为可传递/存储的回调类型（比裸函数指针更安全）
// #include <functional>
std::function<void(int)> fnCallback = [](int iN) { /* ... */ };
```

---

## 五、常量与初始化

### 5.1 规则 32：用 `const`/`constexpr` 定义单个常量，禁止宏
```cpp
constexpr int iMaxSize = 1024;
const int iTimeout = GetConfig();
```

### 5.2 规则 33：用 `enum class` 组织相关常量（**必须符合枚举命名规范**）
```cpp
// ✅ 正确：类型定义 + 别名
enum _Command_E : uint16_t {
    E_LOGIN = 0x0100,
    E_LOGOUT = 0x0101
};
using Command_E = _Command_E;

enum _Color_E {
    E_RED,
    E_BLUE
};
using Color_E = _Color_E;

// 不同语义分别定义（即使值相同）
constexpr int iMaxUsernameLen = 20;
constexpr int iMaxPasswordLen = 20;
```

### 5.3 规则 34：将 `const` 作为默认选择（函数参数、成员函数等）
```cpp
void Process(const std::string& strName);
std::string GetName() const;
```

### 5.4 规则 35：禁止用 `memcpy`/`memset` 初始化非 POD 对象（如含虚函数）
```cpp
class CBase { virtual void Log(); int m_iV; };
// CBase clObj; memset(&clObj, 0, sizeof(clObj)); ❌
CBase() : m_iV(0) {}  // ✅
```

### 5.5 规则 36：变量使用时声明并初始化
```cpp
std::string strName = "Alice";  // 就近声明
```

### 5.6 规则 37：构造函数用初始化列表，不要用赋值
```cpp
CPerson(const std::string& strName) : m_strName(strName) {}  // ✅
```

### 5.7 规则 38：初始化列表顺序与成员声明顺序一致
```cpp
class CEmployee {
    std::string m_strFirst, m_strLast, m_strEmail;
    CEmployee(...) : m_strFirst(strF), m_strLast(strL), m_strEmail(...) {}
};
```

### 5.8 规则 39：避免全局对象初始化顺序依赖，使用 Meyers Singleton
```cpp
int& GetA() { static int iA = GetB() + 1; return iA; }
```

---

## 六、类型转换

### 6.1 规则 40：使用 C++ 风格转换，禁止 C 风格
```cpp
int iA = static_cast<int>(3.14);
CDerived* pclDerived = dynamic_cast<CDerived*>(pclBase);
if (pclDerived) { /*...*/ }
```

### 6.2 规则 41：用虚函数替代 `dynamic_cast` 类型分支
```cpp
class CBase { virtual void Process() = 0; };
pclObj->Process();  // 多态
```

### 6.3 规则 42：避免 `reinterpret_cast` 和 `const_cast`
```cpp
// ❌ 未定义行为
const int iConst = 100; int& ri = const_cast<int&>(iConst); ri = 200;
```

---

## 六(附)、模板与高级特性

### 7.1 规则 42a：谨慎使用模板，只使用基础特性
模板错误提示晦涩，对编译器要求高，使用前应充分测试。避免偏特化、模板模板参数等高级技巧。

### 7.2 规则 42b：模板参数复杂类型用引用或指针传递
```cpp
template<typename T>
void Process(const T& tData);  // ✅ 避免值传递拷贝开销
```

### 7.3 规则 42c：避免使用友元（friend），用 public 接口替代
友元导致类间强耦合，破坏封装。运算符重载等标准必要场景除外。
```cpp
// ❌ 非必要友元
class CA { friend class CB; };
// ✅ 提供 public 访问接口
class CA { public: int32_t GetValue() const { return m_iValue; } };
```

### 7.4 规则 42d：避免使用 RTTI（typeid / dynamic_cast），用虚函数替代
```cpp
// ❌ RTTI 分支
if (typeid(*pclObj) == typeid(CDerived)) { /*...*/ }
// ✅ 虚函数多态
pclObj->Process();
```
dynamic_cast 仅限多态基类下行转换，且转换后必须判空。

### 7.5 规则 42e：使用 sizeof(变量) 而非 sizeof(类型)
```cpp
Data_T stData;
memset(&stData, 0, sizeof(stData));        // ✅ 变量类型变化时自动适配
memset(&stData, 0, sizeof(Data_T));        // ❌ 类型变化需同步修改
```

### 7.6 规则 42f：禁止在 extern "C" 内部 #include 其他头文件
```cpp
extern "C" {
    #include "some_header.h"   // ❌ 嵌套可能改变编译链接方式
}
extern "C" {
    void CFunc(void);          // ✅ 只放函数/变量声明
}
```

### 7.7 规则 42g：尽量少用嵌套类和局部类
嵌套类适合对外围类实现细节建模；局部类成员函数必须定义在类体内且不超过 15 行。

---

## 七、资源管理

### 8.1 规则 43：用 RAII 管理所有资源（智能指针、容器）
```cpp
auto upclResource = std::make_unique<CResource>();  // 异常安全
```

### 8.2 规则 44：谁申请谁释放，尽量用智能指针
```cpp
auto upaBuffer = std::make_unique<char[]>(1024);  // 自动释放
```

### 8.3 规则 44a：operator new 失败时检查指针或捕获异常
```cpp
// 方式一：捕获异常
try { char* pcBuf = new char[1024]; } catch (std::bad_alloc&) { return -1; }
// 方式二：非抛出版本（需编译选项支持）
char* pcBuf = new (std::nothrow) char[1024];
if (nullptr == pcBuf) { return -1; }
```

### 8.4 规则 45：`new`/`delete` 配对，`delete` 后置 `nullptr`
```cpp
char* pcBuffer = new char[100]; delete[] pcBuffer; pcBuffer = nullptr;
```

### 8.5 规则 46：释放结构/数组时从内向外
```cpp
struct _Buffer_T { char* pcData; };
using Buffer_T = _Buffer_T;   // 别名必须

Buffer_T* pstBuffer = new Buffer_T{new char[1024]};
delete[] pstBuffer->pcData;
delete pstBuffer;
```

### 8.6 规则 46a：避免在不同模块中分配和释放内存
跨 DLL/模块传递动态内存会导致堆句柄不匹配。同一模块内申请的内存由同一模块释放。
```cpp
// ❌ 模块 A new，模块 B delete
// ✅ 使用智能指针统一管理，或限定在同一模块内操作
```

### 8.7 规则 46b：不要强制关闭线程
强制关闭线程会导致线程内部资源泄漏。应使用事件或信号量通知线程自行退出。

### 8.8 规则 47：优先使用智能指针，类型选择如下

| 场景 | 类型 |
|------|------|
| 独占所有权（单对象） | `std::unique_ptr<T>` |
| 独占所有权（数组） | `std::unique_ptr<T[]>` |
| 共享所有权（单对象） | `std::shared_ptr<T>` |
| 观测（打破循环） | `std::weak_ptr<T>` |

### 8.9 规则 48：禁止返回局部对象的指针/引用
```cpp
int Good() { return 10; }  // 返回值而非地址
```

---

## 八、异常处理

### 9.1 规则 49：RAII 保证异常不泄漏资源
```cpp
auto upclResource = std::make_unique<CResource>();
RiskyOperation();  // 抛异常也自动释放
```

### 9.2 规则 50：构造/析构函数不抛异常，用 `init()` 返回错误码
```cpp
class CGood { CGood() : m_pclConn(nullptr) {} int Init(const std::string& strHost) { /*...*/ } };
```

### 9.3 规则 51：传值抛出，引用捕获
```cpp
try { throw CMyException("error"); } catch (const CMyException& clException) { Log(clException.what()); }
```

### 9.4 规则 52：确保异常能被捕获（包含 `catch(...)` 兜底）
```cpp
try { /*...*/ } catch (const std::exception& stException) { Log(stException.what()); } catch (...) { Log("unknown"); }
```

### 9.5 规则 53：跨模块边界（如 DLL）不抛异常，转错误码
```cpp
extern "C" int DoWork() {
    try { return 0; } catch (...) { Log("error"); return -1; }
}
```

### 9.6 规则 54：至少满足基本保证（状态一致），使用临时对象 + swap
```cpp
void Parse(CStream& clStream) {
    CMessage clTemp;
    clTemp.m_uiLen = clStream.ReadInt();
    clTemp.m_pcData = new char[clTemp.m_uiLen];
    clStream.Read(clTemp.m_pcData, clTemp.m_uiLen);
    Swap(clTemp);  // 全成功后再交换
}
```

---

## 九、标准库使用

### 10.1 智能指针

#### 规则 55：禁用 `auto_ptr`，用 `unique_ptr`/`shared_ptr`
```cpp
auto pi1 = std::make_unique<int>(5);
auto pi2 = std::move(pi1);
```

#### 规则 56：`shared_ptr` 循环引用时用 `weak_ptr` 破环
```cpp
class CChild { std::weak_ptr<CParent> m_wpclParent; void UseParent() { if (auto sp = m_wpclParent.lock()) sp->Do(); } };
```

#### 规则 57：用 `make_shared`/`make_unique` 替代 `new`
```cpp
auto spclWidget = std::make_shared<CWidget>();
auto upclWidget = std::make_unique<CWidget>();
```

#### 规则 58：同一对象统一使用 `shared_ptr`，避免混用裸指针
```cpp
auto spcl1 = std::make_shared<CWidget>();
auto spcl2 = spcl1;  // 正确，引用计数统一
```

#### 规则 58a：返回自身 `shared_ptr` 的类需从 `enable_shared_from_this` 派生
```cpp
class CWidget : public std::enable_shared_from_this<CWidget>
{
public:
    std::shared_ptr<CWidget> GetSelf()
    {
        return shared_from_this();  // ✅ 而非 std::shared_ptr<CWidget>(this)
    }
};
```
直接用 `std::shared_ptr<T>(this)` 构造会导致多个独立引用计数，引发重复析构。
```

### 10.2 容器与字符串

#### 规则 59：用标准容器替代自造容器
```cpp
std::vector<int> vecData;
std::unordered_map<int, std::string> mapInfo;
```

#### 规则 60：用 `std::string` 替代 `char*`
```cpp
std::string strData = "hello"; strData += " world";
```

#### 规则 61：不保存 `string::c_str()` 返回值（可能失效）
```cpp
cout << strData.c_str();  // 每次使用时直接调用
```

### 10.3 跨模块

#### 规则 62：不将模板库数据类型（`std::string`、`std::vector`）传递到 DLL 边界
```cpp
void Process(const int* piData, size_t ulSize);  // 用 C 类型
```

#### 规则 63：不混用不同版本的 STL（统一编译环境和链接库）

---

## 十、并发编程

### 11.1 规则 64：共享数据必须加锁（`std::mutex`）或使用原子操作
```cpp
// 定义 mutex 类型缩写为 mtx
std::mutex g_mtxCount;  // 全局：g_ + mtx + Count
int g_iCount = 0;
void Increment() { std::lock_guard<std::mutex> lock(g_mtxCount); ++g_iCount; }
// 或 std::atomic<int> g_iCount = 0;
```

### 11.2 规则 65：用 `lock_guard`/`scoped_lock` 自动管理锁
```cpp
std::lock_guard<std::mutex> lock(g_mtxCount);  // RAII
```

### 11.3 规则 66：锁职责单一，锁范围最小化
```cpp
{
    std::lock_guard<std::mutex> lock(gmtxVec);
    g_vecData.push_back(1);
}  // 及时解锁，耗时操作放锁外
```

### 11.4 规则 67：避免嵌套锁，必须时保持同一顺序（或使用 `std::scoped_lock` 一次锁多个）
```cpp
std::scoped_lock lock(gmtx1, gmtx2);  // C++17 避免死锁
```

### 11.5 规则 68：锁中避免调用不可控函数（可能重新加锁）
```cpp
void ThreadA() {
    CData clData;
    { std::lock_guard<std::mutex> lock(gmtx1); clData = GetData(); }
    ProcessData(clData);  // 锁外处理
}
```

### 11.6 规则 68a：锁中避免使用跳转语句（return / break / goto）
跳出锁作用域可能导致锁未正确释放。使用 RAII 锁守卫可降低风险，但仍应保持锁内逻辑线性。
```

### 11.7 规则 69：可重入函数用局部变量，少用全局/静态
```cpp
int Add(int iA, int iB) { return iA + iB; }  // 纯函数
```

---

## 十一、程序效率

### 12.1 规则 70：先测量再优化，避免过早优化
```cpp
for (int i = 0; i < iCount; ++i) aiArr[i] = i;  // 可读优先
```

### 12.2 规则 71：选对算法和数据结构（`vector`、`list`、`unordered_map` 等）
- 频繁随机访问 → `vector`
- 频繁中间插入/删除 → `list`
- 查找为主 → `unordered_map` / `map`

### 12.3 规则 72：参数传 `const` 引用（非基本类型）
```cpp
void Process(const std::string& strData);
```

### 12.4 规则 73：减少临时对象
```cpp
std::string strData = "Hello ";
strData += strName;
strData += "!";
// 使用前置 ++ 避免临时
for (auto vecIter = vecData.begin(); vecIter != vecData.end(); ++vecIter) { }
```

### 12.5 规则 74：注意 STL 性能陷阱（`empty()` 替代 `size()==0`，预分配字符串等）
```cpp
if (!listData.empty()) { /*...*/ }  // O(1)
std::string strResult; strResult.reserve(4000);
```

### 12.6 规则 75：大数组用 `memset`（超过 10 字节）
```cpp
char acBuffer[4096]; memset(acBuffer, 0, sizeof(acBuffer));
// 小数组直接 {0}
char acBuffer[16] = {0};
```

### 12.7 规则 76：避免函数内频繁小块内存分配，复用缓冲区
```cpp
class CProcessor { char m_acBuf[4096]; void Process(int iSize) { /* 使用 m_acBuf */ } };
```

### 12.8 规则 76a：简单访问方法用内联函数
频繁调用的小函数使用 inline 避免调用开销。
```cpp
class CExample {
public:
    inline int32_t GetValue() const { return m_iValue; }
private:
    int32_t m_iValue;
};
```

### 12.9 规则 76b：特定类可用对象池优化动态内存
对于频繁创建/销毁的特定类，考虑使用对象池（如 boost::pool）替代系统 new/delete。

---

## 十二、风格与可移植性

### 13.1 风格

#### 规则 77：代码单行不超过 160 个字符

当一条语句长度超过 160 个字符时，应合理换行优化代码格式（在低优先级操作符处断行，操作符放在新行首，并增加一级缩进）；不足 160 个字符时保持在一行内完成，不得强行断行。换行时建议一个完整的语句放在一行，不要根据字符数机械断行。

```cpp
// ✅ 正确示例：超过 160 字符时换行
if ((CC_SUCESS == uiReturn)
    && (uiSlot == stCommonIf.stPinMap.stGroup.stSingle.stSite.stCh.uiSlot))
{
    ProcessData();
}

// ✅ 正确示例：不足 160 字符时保持在一行
int iResult = CalculateSum(iFirstValue, iSecondValue);
```

#### 规则 78：大括号独占一行（Allman 风格）

if、for、while、do、switch 等语句后的执行块必须使用 {}，且左大括号和右大括号均单独占一行（Allman 风格）。函数定义、类定义等同样遵循此规则。

```cpp
// ✅ 正确示例
if (CC_SUCESS == uiReturn)
{
    ProcessData();
}
else
{
    HandleError();
}

for (int i = 0; i < iCount; ++i)
{
    ProcessItem(i);
}

while (bRunning)
{
    DoWork();
}

// ❌ 错误示例：大括号不独占一行
if (CC_SUCESS == uiReturn) {
    ProcessData();
}
```

#### 规则 79：类声明按 `public` → `protected` → `private` 排序
```cpp
class CWidget {
public: CWidget();
protected: void Helper();
private: int m_iData;
};
```

#### 规则 80：初始化列表一行或缩进多行
```cpp
CWidget() : m_iSize(10) {}
CWidget(int iSize, const std::string& strName) : m_iSize(iSize), m_strName(strName) {}
```

#### 规则 81：重要类/函数加注释，TODO 含姓名
```cpp
// TODO(张三): 重构超时重试
```

#### 规则 82：公共头文件放单独目录，模块目录不超过 2 层

公共头文件（仅用户明确要求对外暴露时）放入 `include/` 目录；默认内部头文件放入 `src/<模块名>/`。AI 可编辑 `include/` 下已有文件以满足跨模块依赖维护。
```
include/              ← 公共头文件（仅用户明确要求对外时，AI 可写入）
src/<模块名>/         ← 内部头文件（默认）+ 源文件
module/
├── interface.h
├── internal/
└── util/
```

### 13.2 可移植性

#### 规则 83：使用固定宽度整数类型（`int32_t`, `uint64_t` 等）
```cpp
int64_t llBig = 0x123456789LL;
```

#### 规则 84：指针转整数用 `intptr_t`/`uintptr_t`
```cpp
intptr_t lAddr = reinterpret_cast<intptr_t>(pclData);
```

#### 规则 85：跨平台结构体用 `#pragma pack` 控制对齐（**必须取别名**）
```cpp
#pragma pack(push, 1)
struct _PackedData_T { uint8_t ucFlag; uint32_t uiValue; };
using PackedData_T = _PackedData_T;   // 别名必须
#pragma pack(pop)
PackedData_T stPackedData;
```

#### 规则 86：网络数据用 `htonl`/`ntohl` 转换字节序
```cpp
uint32_t uiNetValue = htonl(uiHostValue);
```

#### 规则 87：避免有符号/无符号混用，统一符号
```cpp
uint64_t ullValue = usValue;  // 统一无符号
```

#### 规则 88：64 位常量用 `LL`/`ULL` 后缀
```cpp
int64_t llValue = 0x123456789LL;
uint64_t ullMask = 3ULL << 48;
```

#### 规则 89：编译器特性封装为宏（如 `THREAD_LOCAL`）
```cpp
#ifdef _MSC_VER
#define THREAD_LOCAL __declspec(thread)
#else
#define THREAD_LOCAL __thread
#endif
```

---

## 十三、快速对照表

| 章节 | 核心规则 |
|------|---------|
| 作用域 | 命名空间隔离、头文件禁用 using、单例替代全局变量 |
| 类 | 单一职责、数据私有、PIMPL、组合优先、五法则、virtual 析构、override |
| 函数 | 内联≤10行、参数检查、const引用、Lambda |
| 常量/初始化 | const/constexpr 替代宏、enum class（带别名）、初始化列表、禁止 memcpy 非 POD |
| 类型转换 | C++风格转换、虚函数替代 dynamic_cast |
| 模板与高级特性 | 模板基础使用、禁止友元、禁止RTTI、sizeof(变量)、extern "C"规范、嵌套类限制 |
| 资源管理 | RAII、智能指针、new/delete配对、从内向外释放、new失败检查、跨模块内存规范 |
| 异常 | RAII防泄漏、构造/析构不抛异常、跨模块转错误码、基本保证 |
| 标准库 | 禁用 auto_ptr、weak_ptr 破环、make_shared、string 替代 char*、enable_shared_from_this |
| 并发 | 共享数据加锁、lock_guard、锁范围最小、避免嵌套死锁、锁中避免跳转 |
| 效率 | 先测量后优化、选对数据结构、const引用、减少临时、对象池、内联访问方法 |
| 风格/可移植 | Allman 大括号风格、160 字符行限制、public/protected/private 排序、固定宽度类型、字节序转换 |

---
