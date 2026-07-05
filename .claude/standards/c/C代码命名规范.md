# C 代码命名规范 (C Naming Standard)

> 本规范适用于 C 语言项目开发，所有开发人员必须严格遵守。

---

## 修改履历

| 版本   | 修改日期   | 修改内容                           | 修改人 |
| ------ | ---------- | ---------------------------------- | ------ |
| 1.0    | 2026-06-17 | 初始版本                           | -      |

## 通用规则声明

**⚠️ 核心原则（AI/开发人员必读）：**

| 类型 | 变量前缀 | 类型定义格式 | 示例 |
|------|---------|-------------|------|
| **普通变量** | 类型缩写 + 名词 (PascalCase) | — | `uiGpioValue` |
| **全局变量** | `g_` + 类型缩写 + 名词 | — | `g_uiGpioValue` |
| **静态变量** | `s_` + 类型缩写 + 名词 | — | `s_uiGpioValue` |
| **指针变量** | `p` + 类型缩写 + 名词 | — | `puiGpioValue` |
| **结构体类型** | — | `typedef struct _名称_T { ... } 名称_T;` | `ConfigTableParameter_T` |
| **结构体变量** | `st` + 名词 | — | `stConfigTablePara` |
| **结构体指针** | `pst` + 名词 | — | `pstConfigTablePara` |
| **联合体类型** | — | `typedef union { ... } 名称_U;` | `ModuleControl_U` |
| **联合体变量** | `un` + 名词 | — | `unConfigTablePara` |
| **联合体指针** | `pun` + 名词 | — | `punConfigTablePara` |
| **枚举类型** | — | `typedef enum _名称_E { ... } 名称_E;` | `GpioDirection_E` |
| **枚举值** | — | `E_` + 全大写 + 下划线 | `E_GPIO_DIRECTION_IN` |
| **枚举变量** | `en` + 名词 | — | `enGpioDirection` |
| **数组** | `a` + 元素类型缩写 + 名词 | — | `auiBufData` |
| **宏定义** | — | 全大写 + 下划线 | `GPIO_NORMAL_MODE` |

> **记忆要点**：C 语言没有类（class），因此**不存在** `m_` 前缀。全局变量和静态变量用 `g_` / `s_` 前缀并以下划线分隔。

---

## 目录

- [一、函数命名规范](#一函数命名规范)
  - [1.1 普通函数](#11-普通函数)
  - [1.2 函数指针](#12-函数指针)
  - [1.3 回调函数](#13-回调函数)
- [二、变量命名规范](#二变量命名规范)
  - [2.1 普通变量](#21-普通变量)
  - [2.2 全局变量](#22-全局变量)
  - [2.3 静态变量](#23-静态变量)
  - [2.4 指针变量](#24-指针变量)
- [三、结构体、联合体、枚举与数组命名规范](#三结构体联合体枚举与数组命名规范)
  - [3.1 结构体 (struct)](#31-结构体-struct)
  - [3.2 联合体 (union)](#32-联合体-union)
  - [3.3 数组](#33-数组)
  - [3.4 枚举 (enum)](#34-枚举-enum)
- [四、宏定义与常量命名规范](#四宏定义与常量命名规范)
  - [4.1 宏定义](#41-宏定义)
  - [4.2 常量定义](#42-常量定义)
- [五、文件命名规范](#五文件命名规范)
- [六、注释规范](#六注释规范)
  - [6.1 函数注释](#61-函数注释)
  - [6.2 宏定义注释](#62-宏定义注释)
  - [6.3 结构体/联合体/枚举注释](#63-结构体联合体枚举注释)
  - [6.4 变量注释](#64-变量注释)
- [七、常用数据类型重定义](#七常用数据类型重定义)
- [八、快速参考表](#八快速参考表)
  - [前缀汇总](#前缀汇总)
  - [类型缩写汇总](#类型缩写汇总)
- [九、AI/Code Review 快速检查清单](#九aicode-review-快速检查清单)


## 一、函数命名规范

### 1.1 普通函数

| 项目     | 规范                             |
| -------- | -------------------------------- |
| 命名格式 | **PascalCase**（单词首字母大写） |
| 结构     | 动词 + 名词                      |
| 要求     | 语义明确，避免缩写               |

函数名通常是指令性的，如 OpenFile()、SetNumErrors()。

```c
// ✅ 正确示例：通用函数，动词开头
uint8_t CheckDataCrc(uint16_t usBuf, uint16_t usLen);

// ✅ 正确示例：模块相关函数，模块前缀 + 下划线 + 动词名词
void GpioApp_HandleMsg(CoreDataMsg_T *pstCoreDataMsg);
static ReportAck_T IDM_StartReportData(CoreDataMsg_T *pstCoreDataMsg);

// ✅ 正确示例：动词 + 名词组合
void OpenFile(const char *pcFilePath);
int32_t SetNumErrors(int32_t iCount);

// ❌ 错误示例：缩写过度，语义不清晰
uint8_t ChkCrc(uint16_t b, uint16_t l);  // 参数和函数名都含义不明
void Gp_HM(Msg *m);                       // 缩写过度，毫无可读性
```

### 1.2 函数指针

| 项目     | 规范                                       |
| -------- | ------------------------------------------ |
| 命名格式 | `pfn` + 名词组合 (PascalCase) + `_t`       |

```c
// ✅ 正确示例：函数指针类型定义
typedef int32_t* (*pfnMsgModuleHandle_t)(uint8_t *pucData, CoreDataMsg_T *pstCoreDataMsg);

// ✅ 函数指针变量定义
pfnMsgModuleHandle_t pfnMsgHandler = NULL;

// ❌ 错误示例：未使用 pfn 前缀
typedef int32_t* (*MsgModuleHandle_t)(uint8_t *pucData, CoreDataMsg_T *pstCoreDataMsg);
// 难以从命名上识别这是一个函数指针
```

### 1.3 回调函数

| 项目     | 规范                          |
| -------- | ----------------------------- |
| 命名格式 | 常规函数名 + `Callback`       |

```c
// ✅ 正确示例：回调函数
uint32_t CheckParaCallback(void *pPara);

// ✅ 回调函数指针
typedef uint32_t (*pfnCheckParaCallback_t)(void *pPara);
```


## 二、变量命名规范

### 2.1 普通变量

**命名格式：** `类型缩写 + 名词`（名词 PascalCase）

| 分类         | 类型                          | 缩写 | 示例                                |
| ------------ | ----------------------------- | ---- | ----------------------------------- |
| 字符型       | `char` / `int8_t`             | `c`  | `char cGrade = 'A';`                |
| 字符型       | `unsigned char` / `uint8_t`   | `uc` | `unsigned char ucByte = 0xFF;`      |
| 布尔型       | `bool`                        | `b`  | `bool bIsReady = true;`             |
| 短整型       | `short` / `int16_t`           | `s`  | `short sPageNum = 10;`              |
| 短整型       | `unsigned short` / `uint16_t` | `us` | `unsigned short usTimeout = 5000;`  |
| 整型         | `int` / `int32_t`             | `i`  | `int iIndex = 42;`                  |
| 整型         | `unsigned int` / `uint32_t`   | `ui` | `unsigned int uiID = 1001;`         |
| 长整型       | `long long` / `int64_t`       | `ll` | `long long llBigNum = 0LL;`         |
| 长整型       | `unsigned long long` / `uint64_t` | `ull` | `unsigned long long ullTime = 0ULL;` |
| 单精度浮点   | `float`                       | `f`  | `float fRate = 0.75f;`              |
| 双精度浮点   | `double`                      | `d`  | `double dPi = 3.1415926;`           |

```c
// ✅ 正确示例：类型缩写 + 名词组合，每个名词首字母大写
uint32_t uiGpioValue;
uint8_t  ucGpioValue;
int32_t  iErrorCount;

// ❌ 错误示例：缩写过度或类型标识缺失
uint32_t GpioValue;       // 缺少类型缩写
int32_t  iErrorCnt;       // 过度缩写
uint32_t wgcConnections;  // 缩写含义不清
```

### 2.2 全局变量

| 项目     | 规范                                      |
| -------- | ----------------------------------------- |
| 命名格式 | `g_` + 类型缩写 + 名词 (PascalCase)       |

```c
// ✅ 正确示例：g + 下划线 + 类型缩写 + 名词
uint32_t g_uiGpioValue;
uint16_t g_usGpioValue;
int32_t  g_iErrorCode;

// ❌ 错误示例：缺少 g_ 前缀或格式错误
uint32_t G_uiGpioValue;      // 下划线位置错误
uint32_t gGpioValue;         // 缺少类型缩写
uint32_t g_wgcConnections;   // 缩写含义不清
```

### 2.3 静态变量

| 项目     | 规范                                      |
| -------- | ----------------------------------------- |
| 命名格式 | `s_` + 类型缩写 + 名词 (PascalCase)       |

```c
// ✅ 正确示例：static 变量带 s_ 前缀
static uint32_t s_uiGpioValue;
static uint16_t s_usGpioValue;
static int32_t  s_iInternalCount;

// ❌ 错误示例：缺少 s_ 前缀或误用 g_ 前缀
static uint32_t uiGpioValue;    // 无法区分是普通变量还是静态变量
static uint32_t g_uiGpioValue;  // 静态变量不用 g_ 前缀
```

### 2.4 指针变量

| 项目     | 规范                                      |
| -------- | ----------------------------------------- |
| 一级指针 | `p` + 类型缩写 + 名词                     |
| 多级指针 | `pp...p` (几个指针几个 p) + 类型缩写 + 名词 |

```c
// ✅ 正确示例
uint32_t *puiGpioValue = NULL;      // 一级指针
uint8_t  *pucGpioValue = NULL;      // 一级指针
void     *pvGpioValue = NULL;       // void 指针
int32_t  **ppiGpioValue = NULL;     // 二级指针
int32_t  ***pppiGpioValue = NULL;   // 三级指针

// ❌ 错误示例：指针标识不清晰
uint32_t *GpioValue = NULL;         // 缺少 p 前缀
uint32_t *p_GpioValue = NULL;       // 多余的下划线
```


## 三、结构体、联合体、枚举与数组命名规范

### 3.1 结构体 (struct)

| 项目 | 规范 | 示例 |
|------|------|------|
| 结构体类型定义 | `typedef struct _` + 名词 + `_T` | `typedef struct _ConfigTableParameter_T` |
| 结构体变量 | `st` + 名词 (PascalCase) | `ConfigTableParameter_T stConfigTablePara` |
| 结构体指针 | `pst` + 名词 (PascalCase) | `ConfigTableParameter_T *pstConfigTablePara` |
| 成员变量 | 类型缩写 + 名词（**无 m_ 前缀**） | `uint32_t uiOptCode;` |

**⚠️ 规则：结构体类型必须使用 typedef 形式定义。**

```c
// ✅ 正确示例：完整的结构体定义
typedef struct _ConfigTableParameter_T {
    uint32_t uiOptCode : 7;          /* 功能码 */
    uint32_t uiRespondTimeout : 5;   /* 响应超时 */
    uint32_t uiSlaveAddr : 8;        /* 从机地址 */
    uint32_t uiRegNum : 7;           /* 寄存器数量 */
    uint32_t uiLowerThresholdEn : 1; /* 下限阈值使能 */
    uint32_t uiUpperThresholdEn : 1; /* 上限阈值使能 */
    uint32_t uiSigned : 1;           /* 阈值是否有符号 */
    uint32_t uiBigOrLittleEndian : 1;/* 大小端模式 */
    uint32_t uiIndexEnable : 1;      /* 索引使能 */
    uint16_t usRegAddr;              /* 寄存器地址 */
    uint16_t usThresholdDifference;  /* 阈值回差 */
    uint16_t usUpperThreshold;       /* 报警上限 */
    uint16_t usLowerThreshold;       /* 报警下限 */
    uint16_t usSensorType;           /* 传感器类型 */
    uint16_t usReserved;             /* 保留 */
} ConfigTableParameter_T, *pConfigTableParameter_T;

// 结构体变量声明
ConfigTableParameter_T stConfigTablePara;

// 结构体指针声明
ConfigTableParameter_T *pstConfigTablePara;

// ❌ 错误示例：不推荐的做法
// 1. 未使用 typedef
struct ConfigTableParameter {
    uint32_t uiOptCode;
};
// 使用时要写 struct ConfigTableParameter stPara;  // 不简洁

// 2. 没有使用 st/pst 前缀
ConfigTableParameter_T ConfigTablePara;     // 应该是 stConfigTablePara
ConfigTableParameter_T *ConfigTablePara;    // 应该是 pstConfigTablePara

// 3. 类型名不以 _T 结尾
typedef struct _ConfigTableParameter {      // 应该是 _ConfigTableParameter_T
    uint32_t uiOptCode;
} ConfigTableParameter;                     // 类型名不以 _T 结尾，无法与变量区分
```

### 3.2 联合体 (union)

| 项目 | 规范 | 示例 |
|------|------|------|
| 联合体类型定义 | `typedef union { ... } 名称_U;` | `typedef union { ... } ModuleControl_U;` |
| 联合体变量 | `un` + 名词 (PascalCase) | `ModuleControl_U unConfigTablePara` |
| 联合体指针 | `pun` + 名词 (PascalCase) | `ModuleControl_U *punConfigTablePara` |
| 成员变量 | 遵循变量命名规范 | `uint32_t uiFrameStatus;` |

**⚠️ 规则：联合体类型必须使用 typedef 形式定义。**

```c
// ✅ 正确示例：完整的联合体定义
typedef union {
    struct {
        uint32_t uiFrameStatus;   /* 帧状态 */
        uint32_t *puiData;        /* 帧数据 */
    } Frame_T;
    uint32_t uiFlag;              /* 模块标志 */
} ModuleControl_U;

// 联合体变量声明
ModuleControl_U unConfigTablePara;

// 联合体指针声明
ModuleControl_U *punConfigTablePara;

// ❌ 错误示例
// 1. 缺少 un/pun 前缀
ModuleControl_U ConfigTablePara;        // 应该是 unConfigTablePara
ModuleControl_U *ConfigTablePara;       // 应该是 punConfigTablePara

// 2. 类型名不以 _U 结尾
typedef union {
    struct { uint32_t uiFrameStatus; } Frame_T;
} ModuleControl;                        // 应该是 ModuleControl_U
```

### 3.3 数组

| 项目     | 规范                                  |
| -------- | ------------------------------------- |
| 命名格式 | `a` + 元素类型缩写 + 名词 (PascalCase) |

```c
// ✅ 正确示例：a + 元素类型缩写 + 名词
uint32_t auiBufData[30];     // uint32_t -> ui, 数组 -> a, 名词 -> BufData
int32_t  aiScores[10];       // int32_t -> i, 数组 -> a, 名词 -> Scores
char     acName[32];         // char -> c, 数组 -> a, 名词 -> Name

// ❌ 错误示例：缺少 a 前缀
uint32_t uiBufData[30];      // 看起来像单个变量，实际上是数组
int32_t  Scores[10];         // 缺少类型缩写和数组前缀
```

### 3.4 枚举 (enum)

| 项目 | 规范 | 示例 |
|------|------|------|
| 枚举类型定义 | `typedef enum _` + 名词 + `_E` | `typedef enum _GpioDirection_E` |
| 枚举值 | `E_` + 枚举名称 + `_` + 全大写单词 | `E_GPIO_DIRECTION_IN` |
| 枚举变量 | `en` + 名词 (PascalCase) | `GpioDirection_E enGpioDirection` |

**⚠️ 规则：枚举类型必须使用 typedef 形式定义。枚举成员以 `E_枚举名称_` 开头，所有字母均大写。**

```c
// ✅ 正确示例：完整的枚举定义
typedef enum _GpioDirection_E {
    E_GPIO_DIRECTION_IN = 0,   /* gpio direction input */
    E_GPIO_DIRECTION_OUT,      /* gpio direction output */
} GpioDirection_E;

// 枚举变量声明
GpioDirection_E enGpioDirection;

// ❌ 错误示例
// 1. 枚举值命名不规范
typedef enum _GpioDirection_E {
    GpioDirection_In = 0,      // 不是全大写，不以 E_ 开头
    DIRECTION_OUT,             // 不以 E_GPIO_DIRECTION_ 开头
} GpioDirection_E;

// 2. 缺少 en 前缀
GpioDirection_E GpioDirection;  // 应该是 enGpioDirection

// 3. 类型名不以 _E 结尾
typedef enum _GpioDirection {   // 应该是 _GpioDirection_E
    E_GPIO_DIRECTION_IN,
} GpioDirection;                // 应该是 GpioDirection_E
```


## 四、宏定义与常量命名规范

### 4.1 宏定义

| 项目     | 规范                                                        |
| -------- | ----------------------------------------------------------- |
| 命名格式 | **全大写 + 下划线分隔**                                     |
| 结构     | 模块前缀（可选）+ 功能描述                                  |
| 编译开关 | 正常宏定义 + 下划线结尾                                     |

```c
// ✅ 正确示例：全大写，下划线分隔，语义明确
#define IDM_REPORT_DATA_END
#define GPIO_NORMAL_MODE
#define GPIO_COUNTER_MODE
#define MAX_BUFFER_SIZE 1024

// ✅ 正确示例：编译选项以 _ 结尾
#define GPIO_DEBUG_

// ✅ 正确示例：带参数的宏
#define RECTANGLE_AREA(Long, Wide) ((Long) * (Wide))

// ❌ 错误示例：大小写混用、语义不清
#define GpioNormalMode            // 应该全大写
#define MAX_BUFF_SIZE 1024        // 过度缩写 Buffer -> Buff
#define gpio_debug                // 应该全大写 + _ 结尾
```

### 4.2 常量定义

| 项目     | 规范                                                    |
| -------- | ------------------------------------------------------- |
| 定义方式 | 建议使用 `const` 代替宏定义                              |
| 命名格式 | 类型缩写 + 名词 (PascalCase) 或 全大写 + 下划线         |

```c
// ✅ 推荐：使用 const 定义常量（可被调试器识别）
const double dAspectRatio = 1.653;

// ✅ 指针常量：双重 const
const char * const pcAuthorName = "Xiao Wang";  // 指针和内容均不可修改

// ✅ 枚举常量：有规律的常量使用枚举
typedef enum _MeasureType_E {
    E_MEASURE_I = 0x00400000,
    E_MEASURE_V = 0x00800000,
    E_MEASURE_T = 0x00C00000,
} MeasureType_E;

// ❌ 避免：使用宏定义常量（不在符号表中，调试困难）
#define ASPECT_RATIO 1.653  // 调试时看不到 ASPECT_RATIO，只能看到 1.653
```


## 五、文件命名规范

| 项目     | 规范                                                |
| -------- | --------------------------------------------------- |
| 字符限制 | 文件名必须全部使用**小写字母**，单词间用下划线 `_` 分隔 |
| 命名结构 | 模块前缀 + 功能描述                                 |
| 模块名长度 | 建议 5~6 个字母                                    |
| 成对出现 | 源文件 (.c) 与头文件 (.h) 尽量成对出现              |
| 命名方式 | 名词和下划线"_"的组合形式，如有动词则以"名词_动词"方式命名 |

```c
// ✅ 正确示例
device_rtc.h          // 模块对外接口头文件以模块名开头
device_keyboard.c     // 模块对外接口源文件
timer_sig.h           // 模块内部文件以子模块名开头
http_server_logs.h    // 文件名明确，比 logs.h 好
gpio_app.c / gpio_app.h  // .c 与 .h 成对出现

// ❌ 错误示例
Logs.h                // 不应该使用大写字母
ntwk_clnt.h           // 过度缩写，语义不清晰
stdint.h              // 与系统头文件冲突！
db.h                  // 与系统/工具链中的文件名冲突
myfile                // 缺少扩展名
```


## 六、注释规范

文本编码格式统一为 UTF-8。

### 6.1 函数注释

源文件中，函数头部应进行注释，列出：函数功能描述、参数、返回值、注释等。推荐使用 doxygen 格式。

```c
// ✅ 正确示例：doxygen 格式注释
/**
 * @brief This function configures the direction of a pin as input or output.
 *
 * @param uiBaseAdd  The memory address of the GPIO instance being used.
 * @param uiPinNumber The serial number of the GPIO pin.
 * @param uiPinDir   Pin direction (0 = input, 1 = output).
 *
 * @return None.
 *
 * @note Here we write to the DIRn register.
 */
void SetGpioDirMode(uint32_t uiBaseAdd, uint32_t uiPinNumber, uint32_t uiPinDir)
{
    // function body
}

// ❌ 错误示例：缺少函数注释或注释不规范
void SetGpioDirMode(uint32_t uiBaseAdd, uint32_t uiPinNumber, uint32_t uiPinDir)
{
    // 缺少函数头注释，其他人不知道这个函数的功能和参数含义
}
```

### 6.2 宏定义注释

```c
// ✅ 正确示例：模块相关的宏定义注释
/* @define XXX */
#define XXX_ERROR_OK            0   /* no error */
#define XXX_ERROR_INVALID_TOKEN 1   /* invalid token */
#define XXX_ERROR_EXPECT_TYPE   2   /* expect a type */
```

### 6.3 结构体/联合体/枚举注释

```c
// ✅ 正确示例：结构体注释
/* @struct ConfigTableParameter_T */
typedef struct _ConfigTableParameter_T {
    uint16_t usRegAddr;         /* register address */
    uint16_t usUpperThreshold;  /* threshold upper limit */
    uint16_t usLowerThreshold;  /* threshold lower limit */
    uint16_t usSensorType;      /* sensor type */
    uint16_t usReserved;        /* reserve */
} ConfigTableParameter_T, *pConfigTableParameter_T;

// ✅ 联合体注释
/* @union ModuleControl_U */
typedef union {
    struct {
        uint32_t uiFrameStatus; /* frame status */
        uint32_t *puiData;      /* frame data */
    } Frame_T;
    uint32_t uiFlag;            /* module flag */
} ModuleControl_U;

// ✅ 枚举注释
/* @enum GpioDirection_E */
typedef enum _GpioDirection_E {
    E_GPIO_DIRECTION_IN = 0,  /* gpio direction input */
    E_GPIO_DIRECTION_OUT,     /* gpio direction output */
} GpioDirection_E;
```

### 6.4 变量注释

变量注释在变量定义后面，以 `/* 注释 */` 形式增加注释。

```c
// ✅ 正确示例
uint32_t uiRetVal;  /* return value */
int32_t  iCount;    /* loop counter */
uint8_t  *pucData;  /* pointer to data buffer */

// 全局变量需要更详细的注释（参见 C编码规范.md 规则 42）
```


## 七、常用数据类型重定义

建议使用编译器自带的 stdint.h 中的类型定义。

| 原类型             | 标准类型   | 说明                  |
|--------------------|------------|----------------------|
| `char`             | `int8_t`   | 8 bit signed integer  |
| `unsigned char`    | `uint8_t`  | 8 bit unsigned integer|
| `short`            | `int16_t`  | 16 bit signed integer |
| `unsigned short`   | `uint16_t` | 16 bit unsigned integer|
| `int`              | `int32_t`  | 32 bit signed integer |
| `unsigned int`     | `uint32_t` | 32 bit unsigned integer|
| `long long`        | `int64_t`  | 64 bit signed integer |
| `unsigned long long`| `uint64_t` | 64 bit unsigned integer|

```c
// ✅ 推荐：使用 stdint.h 固定宽度类型
#include <stdint.h>

uint8_t  ucByte = 0xFF;
uint16_t usPort = 8080;
uint32_t uiAddr = 0x12345678;
int64_t  llOffset = -123456789LL;

// ❌ 避免：依赖平台相关的原生类型
unsigned short port;   // 不同平台长度不同
unsigned int size;     // 16 位平台上是 16 位，32 位平台上是 32 位
```


## 八、快速参考表

### 前缀汇总

| 前缀 | 含义 | 示例 |
|------|------|------|
| `g_` | 全局变量 | `g_uiGpioValue` |
| `s_` | 静态变量 | `s_uiGpioValue` |
| `p` | 一级指针 | `puiGpioValue` |
| `pp` | 二级指针 | `ppiGpioValue` |
| `ppp` | 三级指针 | `pppiGpioValue` |
| `pv` | void 指针 | `pvGpioValue` |
| `st` | 结构体变量 | `stConfigTablePara` |
| `pst` | 结构体指针 | `pstConfigTablePara` |
| `un` | 联合体变量 | `unConfigTablePara` |
| `pun` | 联合体指针 | `punConfigTablePara` |
| `en` | 枚举变量 | `enGpioDirection` |
| `a` | 数组 | `auiBufData` |
| `pfn` | 函数指针 | `pfnMsgModuleHandle_t` |

### 类型缩写汇总

| 类型 | 缩写 | 示例变量 |
|------|------|----------|
| `char` / `int8_t` | `c` | `char cGrade = 'A';` |
| `unsigned char` / `uint8_t` | `uc` | `uint8_t ucByte = 0xFF;` |
| `short` / `int16_t` | `s` | `int16_t sValue = -100;` |
| `unsigned short` / `uint16_t` | `us` | `uint16_t usPort = 8080;` |
| `int` / `int32_t` | `i` | `int32_t iCount = 0;` |
| `unsigned int` / `uint32_t` | `ui` | `uint32_t uiAddr = 0;` |
| `long long` / `int64_t` | `ll` | `int64_t llBig = 0LL;` |
| `unsigned long long` / `uint64_t` | `ull` | `uint64_t ullTime = 0ULL;` |
| `float` | `f` | `float fRate = 0.5f;` |
| `double` | `d` | `double dPi = 3.14;` |
| `bool` | `b` | `bool bIsReady = false;` |
| `void*` | `pv` | `void* pvData = NULL;` |

### 类型后缀汇总

| 类型 | 后缀 | 说明 |
|------|------|------|
| `_T` | 结构体类型 | `ConfigTableParameter_T` |
| `_U` | 联合体类型 | `ModuleControl_U` |
| `_E` | 枚举类型 | `GpioDirection_E` |
| `_t` | 函数指针类型 | `pfnMsgModuleHandle_t` |


## 九、AI/Code Review 快速检查清单

使用本检查清单快速验证代码是否遵循命名规范：

- [ ] **函数名**：PascalCase，动词开头，无过度缩写
- [ ] **变量名**：类型缩写 + PascalCase 名词（`uiGpioValue`）
- [ ] **全局变量**：`g_` + 类型缩写 + 名词（`g_uiValue`）
- [ ] **静态变量**：`s_` + 类型缩写 + 名词（`s_uiValue`）
- [ ] **指针变量**：`p`/`pp` + 类型缩写 + 名词，初始化为 NULL
- [ ] **结构体类型**：`_名称_T`，typedef 定义，成员变量不加 `m_`
- [ ] **结构体变量**：`st` + 名词（`stConfig`），指针用 `pst` + 名词
- [ ] **联合体类型**：`_名称_U`，typedef 定义
- [ ] **联合体变量**：`un` + 名词，指针用 `pun` + 名词
- [ ] **枚举类型**：`_名称_E`，typedef 定义，枚举值 `E_前缀_` 全大写
- [ ] **枚举变量**：`en` + 名词（`enDirection`）
- [ ] **数组**：`a` + 类型缩写 + 名词（`auiBuffer`）
- [ ] **宏定义**：全大写 + 下划线（`MAX_SIZE`），编译开关以 `_` 结尾
- [ ] **函数指针**：`pfn` + 名词 + `_t`
- [ ] **回调函数**：函数名 + `Callback`
- [ ] **文件名**：全小写 + 下划线，`.c` / `.h` 成对
- [ ] **注释**：doxygen 格式（`@brief`、`@param`、`@return`）
- [ ] **数据类型**：使用 stdint.h 固定宽度类型（`uint32_t` 而非 `unsigned int`）

---

*文档版本：V1.0*
*最后更新：2026-06-17*
*状态：正式发布*
