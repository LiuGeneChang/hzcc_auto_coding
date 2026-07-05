# C 语言编码规范

## 概述

### 目的

- 保证代码**清晰、简洁**，使其易于理解、维护和重构，降低长期维护成本。
- 统一编码风格，减少因风格差异导致的代码审查成本，并确保新代码与现有代码保持**风格一致**。
- 通过强制性规则规避 C 语言常见陷阱（内存泄漏、缓冲区溢出、野指针、整数溢出等），提高代码的**健壮性和稳定性**。

### 核心原则

1. **清晰第一** – 清晰性是可维护、可重构程序的首要特征。优先编写逻辑清晰、自解释的代码，避免过度优化和晦涩技巧。一般情况下，代码的可阅读性高于性能，只有确定性能是瓶颈时，才应该主动优化。
2. **简洁为美** – 简洁的代码易于理解和实现。代码越长越难以看懂，也就越容易在修改时引入错误。废弃的代码要及时清除，重复代码应该尽可能提炼成函数。
3. **风格一致** – 新代码应与项目既有代码保持风格一致。如果重构/修改其他风格的代码，根据现有代码的现有风格继续编写代码。
4. **安全可靠** – C 语言具有直接操作内存的能力，必须严格防范内存越界、内存泄漏、野指针、缓冲区溢出等常见错误。释放内存后立即将指针置为 NULL。
5. **模块化设计** – 头文件职责单一，模块对外接口清晰，内部实现隐藏。通过 API 访问数据，避免直接暴露内部变量。
6. **类型安全** – 使用 stdint.h 固定宽度整数类型（`uint8_t`、`int32_t` 等），避免依赖平台相关的类型长度。
7. **可重入与并发安全** – 可重入函数避免使用共享变量；若必须使用，通过互斥手段（关中断、信号量）加以保护。
8. **可测试性** – 模块划分清晰，接口明确，耦合性小，有明确输入和输出，便于单元测试。

### 命名规范引用（核心速查）

本规范所有标识符必须遵循 `C代码命名规范.md`：
- **普通变量**：类型缩写 + 名词 PascalCase（例 `uiGpioValue`）
- **全局变量**：`g_` + 类型缩写 + 名词（例 `g_uiGpioValue`）
- **静态变量**：`s_` + 类型缩写 + 名词（例 `s_uiGpioValue`）
- **指针变量**：`p` + 类型缩写 + 名词（例 `puiGpioValue`）
- **结构体类型**：`_` + 名词 + `_T`，typedef 定义（例 `ConfigTableParameter_T`）
- **结构体变量**：`st` + 名词 PascalCase（例 `stConfigTablePara`）
- **结构体指针**：`pst` + 名词 PascalCase（例 `pstConfigTablePara`）
- **联合体类型**：名词 + `_U`，typedef 定义（例 `ModuleControl_U`）
- **联合体变量**：`un` + 名词 PascalCase（例 `unConfigTablePara`）
- **联合体指针**：`pun` + 名词 PascalCase（例 `punConfigTablePara`）
- **枚举类型**：`_` + 名词 + `_E`，typedef 定义（例 `GpioDirection_E`）
- **枚举值**：`E_` + 全大写 + 下划线（例 `E_GPIO_DIRECTION_IN`）
- **枚举变量**：`en` + 名词 PascalCase（例 `enGpioDirection`）
- **数组**：`a` + 类型缩写 + 名词（例 `auiBufData`）
- **宏定义**：全大写 + 下划线（例 `GPIO_NORMAL_MODE`）
- **函数名**：PascalCase，动词开头（例 `CheckDataCrc`）
- **函数指针**：`pfn` + 名词 + `_t`（例 `pfnMsgModuleHandle_t`）
- **回调函数**：函数名 + `Callback`（例 `CheckParaCallback`）

> **⚠️ 重点提醒**：结构体、枚举、联合体必须使用 typedef 定义类型别名。全局变量和静态变量使用下划线分隔前缀（`g_`、`s_`），与普通变量区分开。

---

## 一、头文件

对于 C 语言来说，头文件的设计体现了大部分的系统设计。不合理的头文件布局是编译时间过长的根因。

### 规则 1：头文件应当职责单一，切忌依赖复杂

头文件过于复杂、依赖过于复杂是导致编译时间过长的主要原因。很多现有代码中头文件过大，职责过多，再加上循环依赖的问题，可能导致为了在 .c 中使用一个宏，而包含几十个头文件。

```c
// ❌ 错误示例：某产品定义 uint8_t 类型的头文件包含了大量无关依赖
#include "dps_common.h"
#include "dps_board_config.h"
#include "dps_power.h"
#include "dps_analog.h"
#include "dps_dctest.h"
#include "dps_alarm.h"
#include "dps_diff_test.h"
#include "dps_cal_interface.h"
#include "dps_check_interface.h"
// ...
typedef unsigned char uint8_t;

// ✅ 正确示例：头文件只包含必要的依赖
#include <stdint.h>  // 仅包含需要的标准头文件
```

### 规则 2：在引用头文件时，不要使用绝对路径

### 规则 3：系统头文件用 `<>` 包含，用户头文件用 `""` 包含

```c
#include <stdio.h>    /* 系统头文件 */
#include "runtime.h"  /* 用户头文件 */
```

### 规则 4：禁止头文件循环依赖

如 a.h 包含 b.h，b.h 包含 c.h，c.h 包含 a.h，这样任何一个头文件的修改，都会导致所有包含了 a.h/b.h/c.h 的代码全部重新编译一遍。

### 规则 5：禁止包含用不到的头文件，否则会导致编译时间长

### 规则 6：避免头文件被重复包含，采用宏加以保护

```c
// ✅ 正确示例
#ifndef SRC_DPS128_ITF_H_
#define SRC_DPS128_ITF_H_
// ... 头文件内容 ...
#endif /* SRC_DPS128_ITF_H_ */
```

### 规则 7：只能通过包含头文件的方式使用其他 .c 提供的接口，禁止在 .c 中通过 extern 的方式使用外部函数接口、变量

```c
// ❌ 错误示例：在 .c 文件中直接 extern 外部函数
extern void SomeOtherFunction(void);  // 禁止！
extern int g_iSomeGlobalVar;          // 禁止！

// ✅ 正确示例：通过包含头文件来使用
#include "other_module.h"
```

### 规则 8：头文件中只能编写声明语句，不能有定义语句

头文件是模块或单元的对外接口。头文件中应放置对外部的声明，如对外提供的函数声明、宏定义、类型定义等。

**要求：**
1. 内部使用的函数（相当于类的私有方法）声明不应放在头文件中，应该放在源文件中。
2. 内部使用的宏、枚举、结构定义不应放入头文件中，应该放在源文件中。

```c
// ❌ 错误示例：头文件中定义变量
// module.h
int g_iCount = 0;  // 禁止！多个 .c 包含会导致重复定义

// ✅ 正确示例：头文件中只声明，源文件中定义
// module.h
extern int g_iCount;  // 声明

// module.c
int g_iCount = 0;     // 定义
```

### 建议 1：一个整体的功能模块对外提供一个独立的头文件，描述本模块的对外接口，供其他模块调用

### 建议 2：模块对外接口有独立的头文件，描述本模块的接口，供其他模块调用

---

## 二、函数

### 2.1 函数设计原则

#### 规则 9：一个函数仅完成一个功能

一个函数实现多个功能给开发、使用、维护都带来很大的困难。将没有关联或者关联很弱的语句放到同一函数中，会导致函数职责不明确，难以理解，难以测试和改动。

```c
// ❌ 错误示例：一个函数做了太多事情
void ProcessAll(void)
{
    ReadConfig();       // 读配置
    InitHardware();     // 初始化硬件
    ProcessData();      // 处理数据
    SendReport();       // 发送报告
    CleanupLogs();      // 清理日志
}

// ✅ 正确示例：每个函数只做一件事
void ReadConfig(void) { /* ... */ }
void InitHardware(void) { /* ... */ }
void ProcessData(void) { /* ... */ }
void SendReport(void) { /* ... */ }
void CleanupLogs(void) { /* ... */ }
```

#### 规则 10：重复代码应该尽可能提炼成函数

```c
// ❌ 错误示例：重复代码散布在多个分支中
uint32_t PowerApply(void)
{
    if (xxx)
    {
        if (xxx)
        {
            SetForce();
            SetIClampH();
            SetIClampL();
            SetIRange();
            SetWaitTime();
        }
        else
        {
            // ...
        }
    }
    else
    {
        if (xxx)
        {
            SetForce();     // 与上面重复！
            SetIClampH();   // 与上面重复！
            SetIClampL();   // 与上面重复！
            SetIRange();    // 与上面重复！
            SetWaitTime();  // 与上面重复！
        }
        else
        {
            // ...
        }
    }
    return 1;
}

// ✅ 正确示例：将重复代码提炼为函数
static void ApplyPowerSettings(void)
{
    SetForce();
    SetIClampH();
    SetIClampL();
    SetIRange();
    SetWaitTime();
}

uint32_t PowerApply(void)
{
    if (xxx)
    {
        if (xxx)
        {
            ApplyPowerSettings();
        }
        else
        {
            // ...
        }
    }
    else
    {
        if (xxx)
        {
            ApplyPowerSettings();  // 复用，不再重复
        }
        else
        {
            // ...
        }
    }
    return 1;
}
```

#### 规则 11：可重入函数应避免使用共享变量；若需要使用，则应通过互斥手段（关中断、信号量）对其加以保护

可重入函数是指可以被多个任务并发调用的函数。编写 C 语言的可重入函数时，不应使用 static 局部变量，否则必须经过特殊处理，才能使函数具有可重入性。

```c
// ❌ 错误示例：不可重入的函数
int32_t AddValue(int32_t iVal)
{
    static int32_t s_iSum = 0;  // static 变量导致函数不可重入
    s_iSum += iVal;
    return s_iSum;
}

// ✅ 正确示例：可重入的函数
int32_t AddValue(int32_t iSum, int32_t iVal)
{
    return iSum + iVal;  // 只使用参数和局部变量
}
```

#### 规则 12：对参数的合法性检查，由调用者负责还是由接口函数负责，应在项目组/模块内统一规定。缺省由接口函数负责

```c
// ❌ 错误示例：调用者和被调用者都做参数检查，造成冗余
void Example(uint32_t uiFlag)
{
    if (NULL == uiFlag)  // 调用者检查
    {
        return;
    }
    GetExample(uiFlag);
}

void GetExample(uint32_t uiFlag)
{
    if (NULL == uiFlag)  // 被调用者也检查，冗余！
    {
        return;
    }
    // ...
}

// ✅ 正确示例：统一由接口函数负责检查
void GetExample(uint32_t uiFlag)
{
    if (NULL == uiFlag)  // 仅在接口函数中检查
    {
        return;
    }
    // ...
}

void Example(uint32_t uiFlag)
{
    GetExample(uiFlag);  // 调用者不重复检查
}
```

#### 规则 13：对函数的错误返回码要全面处理

一个函数（标准库中的函数/第三方库函数/用户定义的函数）能够提供一些指示错误发生的方法。调用程序应该在函数返回时立刻检查错误指示。

```c
// ❌ 错误示例：忽略函数返回值
FILE *pFile = fopen("config.txt", "r");
fread(acBuffer, 1, 100, pFile);  // 没有检查 pFile 是否为 NULL，没有检查 fread 返回值

// ✅ 正确示例：检查函数返回值
FILE *pFile = fopen("config.txt", "r");
if (NULL == pFile)
{
    printf("Error: Cannot open config file\n");
    return ERR_FILE_OPEN;
}
size_t ulBytesRead = fread(acBuffer, 1, 100, pFile);
if (ulBytesRead < 100 && ferror(pFile))
{
    printf("Error: File read failed\n");
    fclose(pFile);
    return ERR_FILE_READ;
}
```

#### 规则 14：设计高扇入，合理扇出（小于 7）的函数

扇出是指一个函数直接调用其它函数的数目，而扇入是指有多少上级函数调用它。函数比较合理的扇出通常是 3~5。扇出太大，一般是由于缺乏中间层次；扇出太小，可把下级函数进一步分解或合并到上级函数中。

#### 规则 15：废弃代码（没有被调用的函数和变量）要及时清除

#### 规则 16：在调用函数填写参数时，应尽量减少没有必要的默认数据类型转换或强制数据类型转换

#### 规则 17：函数不变参数使用 const 修饰

```c
// ✅ 正确示例：不变参数设置为 const
uint32_t Strncmp(const char *pcNumFirst, const char *pcNumSecond, const char *pcNumThird)
{
    // ...
}
```

#### 规则 18：在源文件范围内声明和定义的所有函数，除非外部可见，否则应该增加 static 关键字

```c
// ✅ 正确示例：内部函数使用 static
static uint32_t CalculateChecksum(const uint8_t *pucData, uint16_t usLen)
{
    // 仅在本文件内使用
}

// 对外接口不使用 static
uint32_t SendPacket(const uint8_t *pucData, uint16_t usLen)
{
    uint32_t uiChecksum = CalculateChecksum(pucData, usLen);  // 内部调用
    // ...
}
```

#### 建议 3：函数应避免使用全局变量、静态局部变量，不可避免的地方应集中使用

```c
// ❌ 错误示例：返回值不可预测
uint32_t TempNum(uint32_t uiBase)
{
    uint32_t uiIndex;
    static uint32_t s_uiSum = 0;  // static 局部变量导致输出不确定
    for (uiIndex = 1; uiIndex <= uiBase; uiIndex++)
    {
        s_uiSum += uiIndex;
    }
    return s_uiSum;
}
// 每次调用 TempNum 的结果取决于之前的累加值，行为不可预测！
```

#### 建议 4：检查函数所有非参数输入的有效性，如数据文件、公共变量等

#### 建议 5：函数的参数个数不超过 5 个，不使用的参数从接口中去掉

参数过多的缺点：
1. 参数会存储在内存中，而不是存储在 CPU 的内部寄存器中，函数的执行效率会变低。
2. 使函数易于受外部变化的影响，从而影响维护工作。
3. 增大测试的工作量。

```c
// ❌ 错误示例：参数过多
int32_t ConfigureDevice(uint32_t uiAddr, uint32_t uiPort, uint16_t usTimeout,
                        uint8_t ucMode, uint8_t ucChannel, uint8_t ucPower,
                        uint8_t ucRetry, uint8_t ucFlags);

// ✅ 正确示例：将相关参数封装为结构体
typedef struct _DeviceConfig_T {
    uint32_t uiAddr;
    uint32_t uiPort;
    uint16_t usTimeout;
    uint8_t ucMode;
    uint8_t ucChannel;
    uint8_t ucPower;
    uint8_t ucRetry;
    uint8_t ucFlags;
} DeviceConfig_T;

int32_t ConfigureDevice(const DeviceConfig_T *pstConfig);
```

#### 建议 6：除打印类函数外，不要使用可变长参函数

#### 建议 7：函数尽量少用 malloc 申请动态内存，防止忘 free，导致内存泄漏

#### 建议 8：函数使用的数组变量大小定义要合理，防止过大，造成栈溢出

```c
// ❌ 错误示例：数组过大可能导致栈溢出
void ProcessData(void)
{
    uint32_t auiExample[10000000];  // 约 40MB，栈空间通常只有几 MB
    // ...
}

// ✅ 正确示例：使用动态内存或 static
void ProcessData(void)
{
    static uint32_t s_auiExample[10000000];  // 或使用 malloc
    // ...
}
```

#### 建议 9：设计的函数形参禁止传占大缓存（如结构体）类型数据，要传指针类型，防止栈溢出

```c
// ❌ 错误示例：传值方式传递大结构体
void ProcessConfig(ConfigTableParameter_T stConfig)  // 拷贝整个结构体
{
    // ...
}

// ✅ 正确示例：传指针
void ProcessConfig(const ConfigTableParameter_T *pstConfig)
{
    // ...
}
```

#### 建议 10：设计的函数尽量带有返回值，便于调用函数的异常判断处理

应在项目组/模块内统一规定。若未规定，则使用 uint32_t 类型，0 为成功，其他为错误。

```c
// ✅ 正确示例：函数返回错误码
uint32_t InitDevice(void)
{
    if (0 != HardwareCheck())
    {
        return ERR_HARDWARE_FAIL;  // 返回明确的错误码
    }
    // ...
    return 0;  // 成功
}
```

---

## 三、变量

### 3.1 变量设计原则

#### 规则 19：一个变量只有一个功能，不能把一个变量用作多种用途

```c
// ❌ 错误示例：一个变量具有两种功能
uint32_t DelRelTimeQue(void)
{
    uint32_t uiLocate = 3;
    uiLocate = DeleteFromQue(uiLocate);  // uiLocate 同时用作位置和返回值
    return uiLocate;
}

// ✅ 正确示例：使用两个变量，各司其职
uint32_t DelRelTimeQue(void)
{
    uint32_t uiRet;
    uint32_t uiLocate = 3;
    uiRet = DeleteFromQue(uiLocate);
    return uiRet;
}
```

#### 规则 20：结构功能单一，不要设计面面俱到的数据结构

```c
// ❌ 错误示例：结构不够清晰、合理，把老师和学生的信息混在一起
typedef struct _Student_T {
    char acName[32];        /* student's name */
    uint32_t uiAge;         /* student's age */
    char cSex;              /* student's sex */
    char acTeacherName[32]; /* the student teacher's name */
    char cTeacherSex;       /* his teacher sex */
} Student_T;

// ✅ 正确示例：分离为两个独立结构
typedef struct _Teacher_T {
    char acName[32];       /* teacher name */
    char cSex;             /* teacher sex */
    char cTeacherInd;      /* teacher index */
} Teacher_T;

typedef struct _Student_T {
    char acName[32];       /* student's name */
    uint32_t uiAge;        /* student's age */
    char cSex;             /* student's sex */
} Student_T;
```

#### 规则 21：不用或者少用全局变量

全局变量导致可维护性差。

#### 规则 22：禁止局部变量与全局变量同名

尽管局部变量和全局变量的作用域不同而不会发生语法错误，但容易使人误解。

```c
// ❌ 错误示例
int32_t g_iCount = 0;  // 全局变量

void ProcessData(void)
{
    int32_t iCount = 10;  // 局部变量与全局变量同名，容易误解
    // ...
}
```

#### 规则 23：通讯过程中使用的结构，必须注意字节序

通讯报文中，字节序是一个重要的问题。如果结构会在报文交互过程中使用，必须考虑字节序问题。数据成员发送前，都应该进行主机序到网络序的转换；接收时，也必须进行网络序到主机序的转换。

```c
// ✅ 正确示例：使用字节序转换
uint32_t uiNetValue = htonl(uiHostValue);   // 发送前：主机序转网络序
uint32_t uiHostValue = ntohl(uiNetValue);   // 接收后：网络序转主机序
```

#### 规则 24：严禁将未经初始化的变量赋值给其他变量

在首次使用前初始化变量，初始化的地方离使用的地方越近越好。

```c
// ❌ 错误示例
uint32_t uiNum;
uint32_t uiSum = uiNum;  // uiNum 未初始化，uiSum 的值不确定

// ✅ 正确示例
uint32_t uiNum = 0;
uint32_t uiSum = uiNum;  // 安全
```

#### 规则 25：全局变量仅能在一个模块或函数创建、修改，而其他模块或函数只能访问

#### 建议 11：使用面向接口编程思想，通过 API 访问数据

如果本模块的数据需要对外部模块开放，应提供接口函数来设置、获取，同时注意全局数据的访问互斥。

```c
// ✅ 正确示例：通过接口函数访问模块内部数据
// fan_manager.h
uint32_t SetFanWorkMode(uint8_t ucMode);
uint32_t GetFanWorkMode(uint8_t *pucMode);
uint32_t GetFanSpeed(uint16_t *pusSpeed);
uint32_t EnableFanSavePower(bool bEnable);

// fan_manager.c
static uint8_t s_ucWorkMode = MODE_AUTO;  // 内部变量，外部不可直接访问
static uint16_t s_usFanSpeed = 0;

uint32_t GetFanSpeed(uint16_t *pusSpeed)
{
    if (NULL == pusSpeed)
    {
        return ERR_INVALID_PARAM;
    }
    *pusSpeed = s_usFanSpeed;
    return 0;
}
```

#### 建议 12：尽量减少没有必要的数据类型默认转换与强制转换

```c
// ❌ 错误示例：隐式类型转换可能产生问题
uint32_t uiAge;
uint16_t usExam;
uiAge = 0xFFFFFFFF;
usExam = uiAge;  // 截断！usExam = 0xFFFF，与预期可能不同

// ✅ 正确示例：明确类型转换，并检查范围
if (uiAge > 0xFFFF)
{
    return ERR_VALUE_OVERFLOW;
}
usExam = (uint16_t)uiAge;
```

#### 建议 13：被不同线程访问和修改的变量，尽量用 volatile 修饰，确保本条指令不会因编译器的优化而省略

```c
// ✅ 正确示例：多线程共享的变量使用 volatile
volatile bool g_bDataReady = false;  // 确保每次读取都从内存获取最新值
```

---

## 四、宏与常量

#### 规则 26：用宏定义表达式时，要使用完备的括号

因为宏只是简单的代码替换，不会像函数一样先将参数计算后再传递。

```c
// ❌ 错误示例：以下定义都存在风险
#define RECTANGLE_AREA(Long, Wide) Long * Wide        // 参数在表达式中可能改变运算顺序
#define RECTANGLE_AREA(Long, Wide) (Long * Wide)      // 参数为表达式时会出错
#define RECTANGLE_AREA(Long, Wide) (Long) * (Wide)    // 作为分母时会出错

// ✅ 正确示例：完备的括号
#define RECTANGLE_AREA(Long, Wide) ((Long) * (Wide))

// 验证：
// RECTANGLE_AREA(1 + 2, 3 + 4) → ((1 + 2) * (3 + 4)) = 21 ✅
// 如果用 #define RECTANGLE_AREA(Long, Wide) Long * Wide
// RECTANGLE_AREA(1 + 2, 3 + 4) → 1 + 2 * 3 + 4 = 11 ❌ 错误！
```

#### 规则 27：将宏所定义的多条表达式放在大括号中，推荐使用 `do{}while(0)` 方式

```c
// ✅ 正确示例：使用 do{}while(0) 包裹多语句宏
#define BigLittleSwap32(Key, Value) \
    do { \
        Value = ((((unsigned int)(Key) & 0xff000000) >> 24) | \
                 (((unsigned int)(Key) & 0x00ff0000) >> 8)  | \
                 (((unsigned int)(Key) & 0x0000ff00) << 8)  | \
                 (((unsigned int)(Key) & 0x000000ff) << 24)); \
    } while (0)
```

#### 规则 28：使用宏时，不允许参数发生变化

```c
// ❌ 错误示例
#define SQUARE(Num) ((Num) * (Num))
int32_t iNumSlotFirst = 5;
int32_t iNumSlotSecond;
iNumSlotSecond = SQUARE(iNumSlotFirst++);  // iNumSlotFirst++ 被执行两次！
// 结果：iNumSlotFirst = 7，iNumSlotSecond = 30（5*6）

// ✅ 正确示例
iNumSlotSecond = SQUARE(iNumSlotFirst);
iNumSlotFirst++;  // 结果：iNumSlotFirst = 6，iNumSlotSecond = 25
```

#### 规则 29：用宏代替代码中有意义的数字或字符串

```c
// ✅ 正确示例
#define MEASURE_I 0x00400000
#define MEASURE_V 0x00800000
#define MEASURE_T 0x00C00000

// 使用时
if (MEASURE_I == uiMode)  // 清晰表达含义
{
    // ...
}
```

#### 建议 14：除非必要，应尽可能使用函数代替宏

宏对比函数，有一些明显的缺点：
1. 宏缺乏类型检查，不如函数调用检查严格。
2. 宏展开可能会产生意想不到的副作用。
3. 以宏形式写的代码难以调试难以打断点，不利于定位问题。
4. 宏如果调用的很多，会造成代码空间的浪费。

```c
// ❌ 不建议：使用宏
#define MAX(x, y) ((x) > (y) ? (x) : (y))

// ✅ 推荐：使用函数（编译器可以内联优化）
static inline int32_t Max(int32_t iX, int32_t iY)
{
    return (iX > iY) ? iX : iY;
}
```

#### 建议 15：常量建议使用 const 定义代替宏

"尽量用编译器而不用预处理"，因为 `#define` 定义的符号不会出现在符号列表中，导致调试困难。

```c
// ❌ 不建议：宏定义常量
#define ASPECT_RATIO 1.653  // 调试时看不到 ASPECT_RATIO，只能看到 1.653

// ✅ 推荐：const 定义常量
const double dAspectRatio = 1.653;  // 出现在符号表中，可调试

// 指针常量需注意双重 const
const char * const pcAuthorName = "Xiao Wang";  // 指针和内容均不可修改
```

#### 建议 16：宏定义中尽量不使用 return、goto、continue、break 等改变程序流程的语句

```c
// ❌ 错误示例：宏中使用 return 导致资源泄漏
#define CHECK_AND_RETURN(Cond, Ret) \
    do { \
        if (NULL == Cond) { \
            return Ret; \
        } \
    } while (0)

void ProcessData(void)
{
    void *pMem1 = malloc(SIZE);
    CHECK_AND_RETURN(pMem1, ERR_CODE);
    void *pMem2 = malloc(SIZE);
    CHECK_AND_RETURN(pMem2, ERR_CODE);  // 如果 pMem2 == NULL，pMem1 未释放就返回了！
    // ...
}
```

#### 建议 17：有规律的常量使用枚举替代宏

#### 建议 18：不要使用枚举变量进行数学运算，枚举值的变化最好直接使用赋值更改

---

## 五、表达式

#### 规则 30：函数调用不要作为另一个函数的参数使用

函数作为参数时，参数压栈次数不是代码可以控制的，可能造成未知的输出，也不利于调试和阅读。

```c
// ❌ 错误示例：函数调用作为参数
printf("First: %d, Second: %d\n", FunctionFirst(), FunctionSecond());
// 参数求值顺序不确定，结果不可预测

// ✅ 正确示例：先调用函数存储结果，再传参
int32_t iFirst = FunctionFirst();
int32_t iSecond = FunctionSecond();
printf("First: %d, Second: %d\n", iFirst, iSecond);
```

#### 规则 31：赋值语句不要写在 if 等语句中，或者作为函数的参数使用

```c
// ❌ 错误示例：赋值放在 if 条件中
if ((0 == iNumFirst) || (10 < (iNumSecond = FunctionFirst())))
{
    // 如果 iNumFirst == 0，第一个条件为真，短路求值导致 iNumSecond 不会被赋值！
}

// ✅ 正确示例：先赋值再判断
iNumSecond = FunctionFirst();
if ((0 == iNumFirst) || (10 < iNumSecond))
{
    // ...
}
```

#### 规则 32：用括号明确表达式的操作顺序，避免过分依赖默认优先级

```c
// ✅ 一元操作符，不需要使用括号
uiNum = -uiSum;

// ✅ 操作符相同，不需要括号
uiSum = uiNum + uiCount + uiSize;

// ✅ 操作符不同，需要括号明确优先级
x = (uiNum == uiSize) ? uiNum : (uiNum - uiSize);
x = (uiNum * 3) + uiCount + uiSize;
```

#### 规则 33：不可将浮点变量用 "==" 或 "!=" 与任何数字比较

```c
// ❌ 错误示例：浮点数直接用 == 比较
double dSlot;
if (5.0 == dSlot)  // 浮点精度问题可能导致永远不相等
{
    // ...
}

// ✅ 正确示例：使用误差范围比较
if (fabs(dSlot - 5.0) < 0.000001)
{
    // ...
}
```

#### 规则 34：条件表达式中变量与常量值比较，应该把常量值放在前面，变量放在条件运算符后面

```c
// ✅ 正确示例：常量在前，防止误将 == 写成 =
if (5 == uiFlag)
{
    // 如果误写成 if (5 = uiFlag)，编译器会报错
}

// ❌ 避免：变量在前
if (uiFlag == 5)  // 如果误写成 if (uiFlag = 5)，编译器不会报错，且条件始终为真
{
    // ...
}
```

#### 规则 35：算术表达式中尽量避免浮点运算，能转换成整数运算就转换，来提高运算效率及节省内存

---

## 六、注释

#### 规则 36：优秀的代码可以自我解释，不通过注释即可轻易读懂

优秀的代码不写注释也可轻易读懂，注释无法把糟糕的代码变好，需要很多注释来解释的代码往往存在坏味道，需要重构。

```c
// ❌ 错误示例：代码逻辑混乱，依赖注释解释
/* 判断 m 是否为素数*/
/* 返回值：1 是素数，0 不是素数*/
int32_t Count(int32_t iNum)
{
    int32_t iNumSqrt = Sqrt(iNum);
    for (int32_t iNumIndex = 2; iNumIndex <= iNumSqrt; iNumIndex++)
        if (0 == (iNum % iNumIndex))
            break;  /* 发现整除，表示 m 不为素数，结束遍历*/
    /* 遍历中没有发现整除的情况，返回*/
    if (iNumIndex > iNumSqrt)
        return 1;
    /* 遍历中发现整除的情况，返回*/
    else
        return 0;
}

// ✅ 正确示例：代码自解释，无需大量注释
bool IsPrimeNumber(int32_t iNum)
{
    int32_t iSqrtofNum = Sqrt(iNum);
    for (int32_t iNumIndex = 2; iNumIndex <= iSqrtofNum; iNumIndex++)
    {
        if (0 == (iNum % iNumIndex))
        {
            return FALSE;
        }
    }
    return TRUE;
}
```

#### 规则 37：注释的内容要清楚、明了，含义准确，防止注释二义性

#### 规则 38：一般情况下，源代码有效注释量必须在 20% 以上

#### 规则 39：对变量的定义和分支语句（条件分支、循环语句等）必须编写注释

```c
uint32_t uiFlag;  /* 关于这个变量的注释 */

/* 关于这段代码的注释 */
if (xxx)
{
    // ...
}
```

#### 规则 40：修改代码时，维护代码周边的所有注释，以保证注释与代码的一致性，不再有用的注释要删除

不要将无用的代码留在注释中，随时可以从源代码配置库中找回代码。

#### 规则 41：注释格式按照《C 代码命名规范》执行

#### 规则 42：全局变量要有较详细的注释，包括对其功能、取值范围以及存取时注意事项等的说明

```c
// ✅ 正确示例：全局变量注释完整
/* The ErrorCode when SCCP translate */
/* Global Title failure, as follows */     /* 变量作用、含义 */
/* 0 － SUCCESS  1 － GT Table error */
/* 2 － GT error  Others － no use */       /* 变量取值范围 */
/* only function Translate() in */
/* this module can modify it, and other */
/* module can visit it through call */
/* the function GetErrorCode() */          /* 使用方法 */
uint32_t g_uiErrorCode;
```

#### 规则 43：命名中若使用特殊约定或缩写，则要有注释说明

#### 规则 44：注释应放在其代码上方相邻位置或右方，不可放在下面

```c
// ✅ 正确示例
/* active statistic task Number */
#define MAX_ACT_TASK_NUMBER 1000

#define MAX_ACT_TASK_NUMBER 1000  /* active statistic task Number */

/* sccp interface with sccp user primitive message name */
typedef enum _SccpUserPrimitive_E {
    E_UNITDATA_IND,   /* sccp notify sccp user unit data come */
    E_NOTICE_IND,     /* sccp notify user the No.7 network can not transmission this message */
    E_UNITDATA_REQ    /* sccp user's unit data transmission request*/
} SccpUserPrimitive_E;
```

#### 规则 45：对于 switch 语句下的 case 语句，如果因为特殊情况需要处理完一个 case 后进入下一个 case 处理（fall-through），必须在该 case 语句处理完、下一个 case 语句前加上明确的注释

```c
// ✅ 正确示例：fall-through 必须注释
case E_CMD_FWD:
{
    ProcessFwd();
    /* now jump into case CMD_A */
}
case E_CMD_A:
{
    ProcessA();
    break;
}

// 对于中间无处理的连续 case，已能较清晰说明意图，不强制注释
switch (enCmdFlag)
{
case E_CMD_A:
case E_CMD_B:
{
    ProcessCmd();
    break;
}
// ...
}
```

#### 规则 46：避免在注释中使用缩写，除非是业界通用或子系统内标准化的缩写

#### 规则 47：同一产品或项目组统一注释风格

#### 建议 19：避免在一行代码或表达式的中间插入注释

#### 建议 20：注释应考虑程序易读及外观排版的因素，建议多使用中文

#### 建议 21：文件头、函数头、全局常量变量、类型定义的注释格式采用工具可识别的格式（如 doxygen）

```c
/**
 * @brief This function configures the direction of a pin as input or output.
 *
 * @param uiBaseAdd The memory address of the GPIO instance being used.
 * @param uiPinNumber The serial number of the GPIO pin.
 * @param uiPinDir Pin direction (0 = input, 1 = output).
 * @return None.
 *
 * @note Here we write to the DIRn register.
 */
void SetGpioDirMode(uint32_t uiBaseAdd, uint32_t uiPinNumber, uint32_t uiPinDir)
{
    // ...
}
```

#### 建议 22：大程序块结束加上注释，便于阅读，如 if，while，for 这些语句的多层嵌套

---

## 七、排版与格式

#### 规则 48：程序块采用缩进风格编写，每级缩进为 4 个空格

当前各种编辑器/IDE 都支持 TAB 键自动转空格输入，需要打开相关功能。

#### 规则 49：宏定义、编译开关、条件预处理语句顶格编写

```c
#define MAX_BUFFER_SIZE 1024

#ifdef DEBUG_MODE
// 条件编译内容
#endif
```

#### 规则 50：相对独立的程序块之间、变量说明之后必须加空行

```c
// ✅ 正确示例
uint32_t uiRetVal = 0;
uint8_t  ucStatus = 0;

/* Initialize hardware */
HwInit();

/* Read configuration */
ReadConfig();
```

#### 规则 51：代码单行不超过 160 个字符

当一条语句长度超过 160 个字符时，应合理换行优化代码格式（在低优先级操作符处断行，操作符放在新行首，并增加一级缩进）；不足 160 个字符时保持在一行内完成，不得强行断行。换行时建议一个完整的语句放在一行，不要根据字符数机械断行。

```c
// ✅ 正确示例
if ((CC_SUCESS == uiReturn)
    && (uiSlot == stCommonIf.stPinMap.stGroup.stSingle.stSite.stCh.uiSlot))
{
    /* process code */
}
```

#### 规则 52：多个短语句（包括赋值语句）不允许写在同一行内，即一行只写一条语句

```c
// ❌ 错误示例
int32_t iSlotFirst = 5; int32_t iSlotSecond = 10;  // 不好的排版

// ✅ 正确示例
int32_t iSlotFirst = 5;
int32_t iSlotSecond = 10;
```

#### 规则 53：大括号独占一行（Allman 风格），控制语句必须使用 "{}"

if、for、do、while、case、switch、default 等语句独占一行，执行语句必须使用 `{}`，且左大括号和右大括号均单独占一行（Allman 风格）。函数定义同样遵循此规则。

```c
// ✅ 正确示例
if (CC_SUCESS == uiReturn)
{
    /* process code */
}
else
{
    /* process code */
}

for (uiIndex = 0; uiIndex < MAX_COUNT; uiIndex++)
{
    /* process code */
}

switch (enState)
{
case E_STATE_IDLE:
{
    /* process code */
    break;
}
case E_STATE_RUNNING:
{
    /* process code */
    break;
}
default:
{
    /* process code */
    break;
}
}
```

#### 规则 54：在两个以上的关键字、变量、常量进行对等操作时，它们之间的操作符之前、之后或者前后要加空格；进行非对等操作时，如果是关系密切的立即操作符（如 -> 和 .）后不应加空格

```c
// ✅ 正确示例

// 1. 逗号、分号后面加空格
int32_t iSlotFirst, iSlotSecond, iSlotThird;

// 2. 双目操作符前后加空格
if (MAX_TIME_VALUE <= uiCurrentTime);
iSlotFirst = iSlotSecond + iSlotThird;
iSlotFirst *= 2;
iSlotFirst = iSlotSecond ^ 2;

// 3. 单目操作符前后不加空格
*pcName = 'a';           /* 内容操作"*" */
uiFlag = !uiEmpty;       /* 非操作"!" */
pcName = &strMem;        /* 地址操作"&" */
uiIndex++;

// 4. "->"、"." 前后不加空格
pstName->cName = cTeacherName;

// 5. if、for、while、switch 与后面的括号间加空格
if (iSlotFirst >= iSlotThird && iSlotSecond > iSlotThird)
```

**括号内侧不需要加空格，多重括号间不必加空格。**

#### 建议 23：源程序中关系较为紧密的代码应尽可能相邻

---

## 八、代码编辑编译

#### 规则 55：通过修改代码而不是降低告警级别来消除所有告警

编译器是你的朋友，如果它发出某个告警，这经常说明你的代码中存在潜在的问题。

```c
// ❌ 错误示例：通过编译选项屏蔽告警
// -Wno-unused-variable  // 不要这样做！

// ✅ 正确示例：修复代码以消除告警
// uint32_t uiUnused;     // 删除未使用的变量
```

#### 规则 56：在产品软件（项目组）中，要统一编译开关、静态检查选项以及相应告警清除策略

如果必须禁用某个告警，应尽可能单独局部禁用，并且编写一个清晰的注释，说明为什么屏蔽。

#### 规则 57：本地构建工具（如 cmake）的配置应该和持续集成的一致

#### 规则 58：使用版本控制（配置管理）系统，及时签入通过本地构建的代码，确保签入的代码不会影响构建成功

#### 建议 24：要小心使用编辑器提供的块拷贝功能编程

---

## 九、质量保证

#### 规则 59：代码应具备正确性、简洁性、可维护性、可靠性、可测试性、高效性、可移植性

1. **正确性**：程序要实现设计要求的功能。
2. **简洁性**：程序易于理解并且易于实现。
3. **可维护性**：程序被修改的能力，包括纠错、改进、新需求或功能规格变化的适应能力。
4. **可靠性**：程序在给定时间间隔和环境条件下，按设计要求成功运行程序的概率。
5. **可测试性**：软件发现故障并隔离、定位故障的能力。
6. **性能高效**：尽可能少地占用系统资源，包括内存和执行时间。
7. **可移植性**：为了在原来设计的特定环境之外运行，对系统进行修改的能力。

#### 规则 60：必须了解编译器的内存分配方式，特别是编译系统对不同类型的变量的内存分配规则，如局部变量在何处分配、静态变量在何处分配等

#### 规则 61：禁止内存操作越界

内存操作主要是指对数组、指针、内存地址等的操作。内存操作越界是软件系统主要错误之一，后果往往非常严重。

```c
// ❌ 错误示例：数组越界
uint8_t aucBuffer[10];
for (uint32_t uiIndex = 0; uiIndex <= 10; uiIndex++)  // 越界！应该是 < 10
{
    aucBuffer[uiIndex] = 0;
}

// ✅ 正确示例
uint8_t aucBuffer[10];
for (uint32_t uiIndex = 0; uiIndex < sizeof(aucBuffer); uiIndex++)
{
    aucBuffer[uiIndex] = 0;
}
```

#### 规则 62：禁止内存泄漏

坚持下列措施可以避免内存泄漏：
1. 异常出口处检查内存、定时器/文件句柄/Socket/队列/信号量等资源是否全部释放。
2. 删除结构指针时，必须从底层向上层顺序删除。
3. 使用指针数组时，确保在释放数组时，数组中的每个元素指针是否已经提前被释放了。
4. 避免重复分配内存。
5. 小心使用有 return、break 语句的宏，确保前面资源已经释放。
6. 检查队列中的每个成员是否释放。

#### 规则 63：禁止引用已经释放的内存空间

```c
// ❌ 错误示例：引用已释放的内存
free(pcBuffer);
// ...
strcpy(pcData, pcBuffer);  // pcBuffer 已释放，是野指针！

// ✅ 正确示例：释放后置 NULL
free(pcBuffer);
pcBuffer = NULL;
// ...
if (NULL != pcBuffer)  // 使用前进行非空判断
{
    strcpy(pcData, pcBuffer);
}
```

避免引用已释放内存空间的措施：
1. 内存释放后，把指针置为 NULL。
2. 内存使用内存指针前进行非空判断。
3. 耦合度较强的模块互相调用时，一定要仔细考虑其调用关系，防止已经删除的对象被再次使用。

#### 规则 64：所有的 if...else if 结构应该由 else 子句结束；switch 语句必须有 default 分支

```c
// ✅ 正确示例
if (MODE_A == ucMode)
{
    // ...
}
else if (MODE_B == ucMode)
{
    // ...
}
else
{
    // 处理意外情况，至少记录日志
    LogError("Unknown mode: %u", ucMode);
}

switch (enState)
{
case E_STATE_IDLE:
    // ...
    break;
case E_STATE_RUNNING:
    // ...
    break;
default:
    // 必须有 default
    LogError("Unknown state: %d", enState);
    break;
}
```

#### 建议 25：函数中分配的内存，在函数退出之前要释放

有很多函数申请内存，保存在数据结构中，要在申请处加上注释，说明在何处释放。

#### 建议 26：不要滥用 goto 语句

goto 语句会破坏程序的结构性，所以除非确实需要，最好不使用 goto 语句。

---

## 十、程序效率

#### 规则 65：在保证软件系统的正确性、简洁性、可维护性、可靠性及可测性的前提下，提高代码效率

不能一味地追求代码效率，而对软件的正确性、稳定性、可读性及可测性造成影响。

#### 规则 66：通过对数据结构、程序算法的优化来提高效率

```c
// ❌ 错误示例：结构设计不合理，空间浪费大
typedef struct _StudentScore_T {
    char acName[8];
    uint32_t uiAge;
    bool bSex;
    char cClass;
    char cSubject;
    float fScore;
} StudentScore_T;
// 每位学生有多科成绩，此结构会导致大量重复数据

// ✅ 正确示例：分离为两个结构，减少冗余
typedef struct _Student_T {
    char acName[8];
    uint32_t uiAge;
    bool bSex;
    char cClass;
} Student_T;

typedef struct _StudentScore_T {
    char cStudentIndex;
    char cSubject;
    float fScore;
} StudentScore_T;
```

#### 建议 27：将不变条件的计算移至循环体外

```c
// ❌ 错误示例：循环体内有不必要的重复操作
for (uiIndex = 0; uiIndex < MAX_ADD_NUMBER; uiIndex++)
{
    uiSum += uiIndex;
    uiBackSum = uiSum;  /* 每次都备份，但只需要最后一次的结果 */
}

// ✅ 正确示例：将不变操作移出循环
for (uiIndex = 0; uiIndex < MAX_ADD_NUMBER; uiIndex++)
{
    uiSum += uiIndex;
}
uiBackSum = uiSum;  /* 循环结束后再备份 */
```

#### 建议 28：对于多维大数组，避免来回跳跃式访问数组成员

多维数组在内存中是从最后一维开始逐维展开连续存储的。应该按照内存连续的方向访问。

```c
// ❌ 效率较低：跳跃式访问
for (uint32_t uiIndexFirst = 0; uiIndexFirst < SIZE_B; uiIndexFirst++)
{
    for (uint32_t uiIndexSecond = 0; uiIndexSecond < SIZE_A; uiIndexSecond++)
    {
        uiSum += auiNum[uiIndexFirst][uiIndexSecond];  // 按行跳跃访问（如按列遍历）
    }
}

// ✅ 效率较高：连续访问（取决于数组定义维度与实际遍历顺序的匹配）
for (uint32_t uiIndexFirst = 0; uiIndexFirst < SIZE_B; uiIndexFirst++)
{
    for (uint32_t uiIndexSecond = 0; uiIndexSecond < SIZE_A; uiIndexSecond++)
    {
        uiSum += auiNum[uiIndexSecond][uiIndexFirst];  // 沿内存连续方向访问
    }
}
```

#### 建议 29：将多次被调用的"小函数"改为 inline 函数或者宏实现

如果编译器支持 inline，可以采用 inline 函数。inline 函数优点：
1. 编译时不用展开，代码 size 小。
2. 可以加断点，易于定位问题。
3. 函数编译时，编译器会做语法检查。

---

## 十一、可测性

#### 规则 67：模块划分清晰，接口明确，耦合性小，有明确输入和输出，否则单元测试实施困难

单元测试实施依赖于：
1. 模块间接口定义清楚、完整、稳定。
2. 模块功能的有明确的验收条件（包括：预置条件、输入和预期结果）。
3. 模块内部的关键状态和关键数据可以查询，可以修改。
4. 模块原子功能的入口唯一。
5. 模块原子功能的出口唯一。
6. 依赖集中处理：和模块相关的全局变量尽量的少，或者采用某种封装形式。
7. 不能直接调用系统函数，需对系统函数进一步封装。

#### 规则 68：在同一项目组或产品组内，代码始终只有一份，不存在开发版本和发布版本的说法，要有一套统一的为集成测试与系统联调准备的调测开关及相应打印函数

测试与最终发行的版本是通过编译开关的不同来实现的，并且编译开关要规范统一。

```c
#ifdef DEBUG_MODE
    #define LOG_DEBUG(fmt, ...) printf("[DEBUG] " fmt "\n", ##__VA_ARGS__)
#else
    #define LOG_DEBUG(fmt, ...)
#endif
```

#### 规则 69：在同一项目组或产品组内，调测打印的日志要有统一的规定

统一的调测日志记录便于集成测试，具体包括：
1. 统一的日志分类以及日志级别。
2. 通过命令行、网管等方式可以配置和改变日志输出的内容和格式。
3. 在关键分支要记录日志，日志建议不要记录在原子函数中，否则难以定位。
4. 调试日志记录的内容需要包括文件名/模块名、代码行号、函数名、被调用函数名、错误码、错误发生的环境等。

#### 规则 70：不能用断言来检查运行时的错误

断言是用来处理内部编程或设计是否符合假设，不能处理对于可能会发生的且必须处理的情况。如某模块收到其他模块或链路上的消息后，要对消息的合理性进行检查，此过程为正常的错误检查，不能用断言来实现。

```c
// ❌ 错误示例：用断言检查外部输入
void ProcessMessage(const char *pcMsg)
{
    assert(NULL != pcMsg);  // 错误！外部输入不应该用断言
    // ...
}

// ✅ 正确示例：用错误处理检查外部输入
void ProcessMessage(const char *pcMsg)
{
    if (NULL == pcMsg)
    {
        return ERR_INVALID_PARAM;
    }
    // ...
}
```

#### 规则 71：在编写代码的同时，或编写代码前，编写单元测试用例验证软件设计/编码的正确

---

## 十二、安全性

#### 规则 72：对用户输入进行检查

不能假设用户输入都是合法的，因为难以保证不存在恶意用户，即使是合法用户也可能由于误操作而产生非法输入。

#### 规则 73：确保所有字符串是以 '\0' 结束

C 语言中 '\0' 作为字符串的结束符。标准字符串处理函数依赖 NULL 结束符来确定字符串的长度。没有正确使用 NULL 结束字符串会导致缓冲区溢出和其他未定义的行为。

```c
// ❌ 错误示例：字符串没有结束符
char acBuffer[10];
strncpy(acBuffer, "Hello World", 10);  // "Hello Worl" 没有 \0 结尾！
printf("%s", acBuffer);  // 可能打印出超出数组边界的内容

// ✅ 正确示例：确保结束符
char acBuffer[10];
strncpy(acBuffer, "Hello World", sizeof(acBuffer) - 1);
acBuffer[sizeof(acBuffer) - 1] = '\0';  // 显式添加结束符
```

#### 规则 74：不要将边界不明确的字符串（如来自 scanf() 的字符串）写到固定长度的数组中

```c
// ❌ 错误示例：用户输入可能超出数组大小
char acName[32];
scanf("%s", acName);  // 如果用户输入超过 31 个字符，缓冲区溢出！

// ✅ 正确示例：限制输入长度
char acName[32];
scanf("%31s", acName);  // 限制最多读取 31 个字符，预留 \0
```

#### 规则 75：避免整数的溢出错误

```c
// ❌ 错误示例：整数溢出
uint16_t usSum = 65535;
usSum++;  // 溢出！usSum = 0

// ✅ 正确示例：检查溢出
if (usSum < UINT16_MAX)
{
    usSum++;
}
else
{
    // 处理溢出
}
```

#### 规则 76：避免整数的符号错误

```c
// ❌ 错误示例：有符号到无符号的转换
int32_t iValue = -1;
uint32_t uiValue = (uint32_t)iValue;  // uiValue = 0xFFFFFFFF，非常大！

// ✅ 正确示例：检查符号
if (iValue < 0)
{
    return ERR_INVALID_VALUE;
}
uint32_t uiValue = (uint32_t)iValue;
```

#### 规则 77：避免整数的截断错误

```c
// ❌ 错误示例：截断错误
uint32_t uiLargeValue = 0x12345678;
uint16_t usSmallValue = (uint16_t)uiLargeValue;  // usSmallValue = 0x5678，高位丢失！

// ✅ 正确示例：检查范围
if (uiLargeValue > UINT16_MAX)
{
    return ERR_VALUE_OVERFLOW;
}
uint16_t usSmallValue = (uint16_t)uiLargeValue;
```

#### 规则 78：确保格式字符和参数匹配

```c
// ❌ 错误示例：格式字符与参数不匹配
printf("Value: %d\n", 3.14);   // %d 用于 int，却传入 double
printf("Name: %s\n", 'A');     // %s 用于字符串，却传入 char

// ✅ 正确示例：格式字符正确
printf("Value: %f\n", 3.14);
printf("Name: %c\n", 'A');
```

#### 规则 79：避免用户输入作为格式化字符串的一部分或者全部

```c
// ❌ 错误示例：用户输入直接作为格式化字符串
char acUserInput[256];
scanf("%s", acUserInput);
printf(acUserInput);  // 危险！用户输入 "%s%s%s%s" 会导致崩溃

// ✅ 正确示例：使用固定格式化字符串
printf("%s", acUserInput);
```

#### 规则 80：避免使用 strlen() 计算二进制数据的长度

strlen() 函数返回字符串中第一个 NULL 结束符之前的字符的数量。因此用 strlen() 处理文件 I/O 函数读取的内容时要小心，因为这些内容可能是二进制也可能是文本。

#### 规则 81：避免使用野指针

释放内存后，要立即将指针设置为 NULL，防止产生野指针。

```c
free(pcBuffer);
pcBuffer = NULL;  // 防止野指针
```

#### 规则 82：循环体内禁止更改被循环访问的数据结构的元素的个数，也不允许更改元素的顺序

#### 建议 30：循环体内只有一个地方统一对循环因子进行计算

---

## 十三、可移植性

#### 规则 83：不能定义、重定义或取消定义标准库/平台中保留的标识符、宏和函数

#### 规则 84：使用标准的数据类型（stdint.h），有利于程序的移植

```c
// ✅ 推荐：使用固定宽度类型
#include <stdint.h>
int32_t  iValue;    // 始终 32 位
uint16_t usPort;    // 始终 16 位

// ❌ 避免：使用平台相关类型
int iValue;         // 16 位平台是 16 位，32 位平台是 32 位
unsigned short usPort;  // 通常是 16 位，但平台不同可能有差异
```

#### 规则 85：除非为了满足特殊需求，避免使用嵌入式汇编

程序中嵌入式汇编，一般都对可移植性有较大的影响。

---

## 十四、快速对照表

| 章节 | 核心规则 |
|------|---------|
| 头文件 | 职责单一、禁止循环依赖、include guard 保护、只声明不定义、禁止 extern |
| 函数 | 单一功能、重复代码提炼、可重入、参数≤5个、错误返回码处理、static 内部函数 |
| 变量 | 单一功能、结构单一、初始化再使用、禁止同名、字节序转换、通过 API 访问 |
| 宏与常量 | 完备括号、do{}while(0)、参数不变化、const 替代宏、尽量不用 return/break |
| 表达式 | 函数不作为参数、赋值不写在 if 中、括号明确优先级、常量在前比较 |
| 注释 | 代码自解释、20% 注释率、变量/分支必须注释、全局变量详细注释 |
| 排版与格式 | 4空格缩进、一行一条语句、大括号单起一行、操作符空格、语句≤160字符 |
| 质量保证 | 禁止内存越界/泄漏/野指针、if...else if 以 else 结束、switch 必须有 default |
| 程序效率 | 先正确后优化、优化数据结构与算法、不变计算移出循环、小函数内联 |
| 可测性 | 模块接口明确、统一调测开关、统一日志、不用断言检查运行时错误 |
| 安全性 | 输入检查、字符串 \0 结束、整数溢出/符号/截断、格式字符匹配、野指针置 NULL |
| 可移植性 | 固定宽度类型、避免嵌入式汇编、网络字节序转换 |

---
