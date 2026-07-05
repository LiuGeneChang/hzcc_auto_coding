# C 文件命名与结构规范

## 1. 文件命名规范

为确保代码的一致性和可维护性，所有 C 源文件与头文件需遵循以下命名规则：

### 1.1 基本规则

1. **字符限制**：[红线规则]文件夹和文件名必须全部使用**小写字母**，单词间用下划线 `_` 分隔。
2. **文件扩展名**：
   - C 源文件：`.c`
   - C 头文件：`.h`
3. **编码格式**：文本编码格式统一为 UTF-8（无 BOM）。

### 1.2 命名结构

| 文件类型 | 命名格式 | 示例 |
|----------|----------|------|
| 模块接口头文件 | `<module>_<interface>.h` | `device_rtc.h` |
| 模块接口源文件 | `<module>_<interface>.c` | `device_keyboard.c` |
| 模块内部文件 | `<submodule>_<name>.h/.c` | `timer_sig.h` |
| 工具类文件 | `<module>_<purpose>.h/.c` | `utils_string.h` |
| 测试文件 | `<source>_test.c` | `device_rtc_test.c` |

### 1.3 命名原则

- **语义优先**：文件名应清晰表达其用途，避免过度缩写。例如：`http_server_logs.h` 就比 `logs.h` 要好。
- **名词优先**：文件命名尽量以名词和下划线"_"的组合形式命名，如果有动词，则以"名词_动词"方式命名。
- **模块名长度**：模块名称建议使用 **5~6 个英文字母**。
- **简洁明确**：对外接口文件名尽量简洁而明确。
- **避免冲突**：不要使用已经存在于操作系统或编译工具链中提供的文件名，如 `stdint.h`、`db.h`。
- **成对出现**：`.h` 与 `.c` 应尽量成对出现。
- **明确性**：尽量让文件名更加明确。例如：`http_server_logs.h` 就比 `logs.h` 要好。

### 1.4 示例

**✅ 推荐：**
```
device_rtc.h / device_rtc.c
device_keyboard.h / device_keyboard.c
gpio_app.h / gpio_app.c
timer_sig.h / timer_sig.c
http_server.h / http_server.c
utils_string.h / utils_string.c
tests/crypto_test.c
```

**❌ 避免：**
```
rtc.h                   // 缺少模块名，不够明确
dvc_kbd.h               // 过度缩写
DeviceRTC.h             // 不应使用大写字母
stdint.h                // 与系统头文件冲突
db.h                    // 与系统/工具链中的文件名冲突
myfile                  // 缺少扩展名
```

---

## 2. 文件头模板规范

所有文件必须在文件头部包含标准的版权说明及元数据信息。模板基于 `c_h.xml`（头文件）和 `c_c.xml`（源文件）生成。

### 2.1 版权说明

文件开头必须包含 HangZhou Changchuan Technology Co.,Ltd 的版权声明，涵盖软件产品所有版本、源代码、文档及相关服务。未经书面授权不得修改、使用、复制或传播。

### 2.2 元数据信息

文件头部需包含以下元数据字段：

| 字段 | 模板变量 | 示例 |
|------|----------|------|
| File Name | `${file_name}` | `device_rtc.h` |
| Created on | `${currentDate:date('yyyy.MM.dd')}` | `2026.06.17` |
| Version | `V1.0` | `V1.0` |
| Author | `${user}` | `Zhang San` |
| Description | `TODO`（生成时由 AI 替换为实际描述） | `RTC 设备模块对外接口` |

### 2.3 历史记录

需包含修改历史记录表，记录日期、作者、版本及修改注释：

```c
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  2026.06.17  Zhang       V1.0        Initialization
 *  2026.07.01  Li          V1.1        Add SetRtcAlarm interface
 *-----------------------------------------------------------------------------
 */
```

### 2.4 头文件模板 (c_h.xml)

```c
/*******************************************************************************
 *                 Copyright notice                                          
 *
 * 1. This copyright notice is a legal statement of HangZhou Changchuan Technol-
 *    ogy Co.,Ltd. This statement covers all versions of the software product, 
 *    including existing and future updates,as well as source code, object code,
 *    documentation, and any software provided in the software maintenance and 
 *    support services, query methods, data, etc.
 * 
 * 2. The copyrights, trademarks, patents and other intellectual property rights 
 *    of this software work belong to HangZhou Changchuan Technology Co.,Ltd.The 
 *    rights are protected by relevant intellectual property laws and internati-
 *    onal treaties, such as the Copyright Law of the People's Republic of China
 *    , the Computer Software Protection Regulations, the Patent Law of the Peo-
 *    ple's Republic of China, the Berne Convention, and the Agreement on Trade-
 *    Related Aspects of Intellectual Property Rights.
 *
 * 3. No company or individual may modify, use, copy, intercept, compile, upload, 
 *    download, reproduce or transmit any part of the software works at any 
 *    destination without the written authorization of HangZhou Changchuan Tech-
 *    nology Co.,Ltd. Otherwise, the act will be regarded as infringement, and 
 *    HangZhou Changchuan Technology Co.,Ltd. reserves the right to pursue its 
 *    legal responsibility according to law.
 *
 ******************************************************************************/
/* 
 *  File Name  : ${file_name}
 *  Created on : ${currentDate:date('yyyy.MM.dd')}
 *  Version    : V1.0
 *  Author     : ${user}
 *  Description: TODO
 *
 ******************************************************************************/
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  ${currentDate:date('yyyy.MM.dd')}   ${user}     V1.0        Initialization
 ******************************************************************************/
#ifndef ${include_guard_symbol}
#define ${include_guard_symbol}

${includes}

${declarations}

#endif /* ${include_guard_symbol} */
```

### 2.5 源文件模板 (c_c.xml)

```c
/*******************************************************************************
 *                 Copyright notice                                          
 *
 * 1. This copyright notice is a legal statement of HangZhou Changchuan Technol-
 *    ogy Co.,Ltd. This statement covers all versions of the software product, 
 *    including existing and future updates,as well as source code, object code,
 *    documentation, and any software provided in the software maintenance and 
 *    support services, query methods, data, etc.
 * 
 * 2. The copyrights, trademarks, patents and other intellectual property rights 
 *    of this software work belong to HangZhou Changchuan Technology Co.,Ltd.The 
 *    rights are protected by relevant intellectual property laws and internati-
 *    onal treaties, such as the Copyright Law of the People's Republic of China
 *    , the Computer Software Protection Regulations, the Patent Law of the Peo-
 *    ple's Republic of China, the Berne Convention, and the Agreement on Trade-
 *    Related Aspects of Intellectual Property Rights.
 *
 * 3. No company or individual may modify, use, copy, intercept, compile, upload, 
 *    download, reproduce or transmit any part of the software works at any 
 *    destination without the written authorization of HangZhou Changchuan Tech-
 *    nology Co.,Ltd. Otherwise, the act will be regarded as infringement, and 
 *    HangZhou Changchuan Technology Co.,Ltd. reserves the right to pursue its 
 *    legal responsibility according to law.
 *
 ******************************************************************************/
/* 
 *  File Name  : ${file_name}
 *  Created on : ${currentDate:date('yyyy.MM.dd')}
 *  Version    : V1.0
 *  Author     : ${user}
 *  Description: TODO
 *
 ******************************************************************************/
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  ${currentDate:date('yyyy.MM.dd')}   ${user}     V1.0        Initialization
 ******************************************************************************/
${includes}

${declarations}
```

### 2.6 完整示例

以下是一个遵循模板规范的实际文件示例：

**头文件示例 (device_rtc.h)：**
```c
/*******************************************************************************
 *                 Copyright notice                                          
 * ...（版权声明，与实际模板一致）
 ******************************************************************************/
/* 
 *  File Name  : device_rtc.h
 *  Created on : 2026.06.17
 *  Version    : V1.0
 *  Author     : Zhang San
 *  Description: RTC 设备模块对外接口
 *
 ******************************************************************************/
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  2026.06.17  Zhang San   V1.0        Initialization
 ******************************************************************************/
#ifndef DEVICE_RTC_H_
#define DEVICE_RTC_H_

#include <stdint.h>

/* @struct RtcTime_T */
typedef struct _RtcTime_T {
    uint8_t ucHour;       /* hour (0-23) */
    uint8_t ucMinute;     /* minute (0-59) */
    uint8_t ucSecond;     /* second (0-59) */
} RtcTime_T;

/**
 * @brief Initialize the RTC device.
 * @return 0 on success, error code on failure.
 */
uint32_t RtcInit(void);

/**
 * @brief Get current time from RTC device.
 * @param pstTime Pointer to RtcTime_T structure to store current time.
 * @return 0 on success, error code on failure.
 */
uint32_t RtcGetTime(RtcTime_T *pstTime);

/**
 * @brief Set RTC time.
 * @param pstTime Pointer to RtcTime_T structure containing the time to set.
 * @return 0 on success, error code on failure.
 */
uint32_t RtcSetTime(const RtcTime_T *pstTime);

#endif /* DEVICE_RTC_H_ */
```

**源文件示例 (device_rtc.c)：**
```c
/*******************************************************************************
 *                 Copyright notice                                          
 * ...（版权声明，与实际模板一致）
 ******************************************************************************/
/* 
 *  File Name  : device_rtc.c
 *  Created on : 2026.06.17
 *  Version    : V1.0
 *  Author     : Zhang San
 *  Description: RTC 设备模块实现
 *
 ******************************************************************************/
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  2026.06.17  Zhang San   V1.0        Initialization
 ******************************************************************************/
#include "device_rtc.h"

/* 内部使用的宏定义 */
#define RTC_BASE_ADDR  0x40000000
#define RTC_TIME_REG   (RTC_BASE_ADDR + 0x10)

/* 内部使用的静态变量 */
static bool s_bRtcInitialized = false;

uint32_t RtcInit(void)
{
    if (s_bRtcInitialized)
    {
        return 0;  /* already initialized */
    }
    /* 硬件初始化代码 */
    s_bRtcInitialized = true;
    return 0;
}

uint32_t RtcGetTime(RtcTime_T *pstTime)
{
    if (NULL == pstTime)
    {
        return 1;  /* invalid parameter */
    }
    if (!s_bRtcInitialized)
    {
        return 2;  /* not initialized */
    }
    /* 读取 RTC 硬件寄存器 */
    pstTime->ucHour   = 12;
    pstTime->ucMinute = 30;
    pstTime->ucSecond = 0;
    return 0;
}

uint32_t RtcSetTime(const RtcTime_T *pstTime)
{
    if (NULL == pstTime)
    {
        return 1;  /* invalid parameter */
    }
    if (!s_bRtcInitialized)
    {
        return 2;  /* not initialized */
    }
    /* 写入 RTC 硬件寄存器 */
    return 0;
}
```

---

## 3. 模板变量说明

XML 模板文件中使用的变量说明：

| 变量 | 说明 | 示例/格式 |
|------|------|-----------|
| `${file_name}` | 文件名（含扩展名） | `device_rtc.h` |
| `${currentDate:date('yyyy.MM.dd')}` | 创建/修改日期 | `2026.06.17` |
| `${user}` | 作者名 | `Zhang San` |
| `${include_guard_symbol}` | 头文件保护宏 | `DEVICE_RTC_H_` |
| `${includes}` | 头文件包含区域 | `#include <stdint.h>` |
| `${declarations}` | 声明/实现区域 | 函数原型、类型定义等 |

### 3.1 保护宏生成规则

`${include_guard_symbol}` 由 IDE 自动生成，规则如下：

```
格式：<FILENAME>_H_
规则：文件名全大写，点号替换为下划线，末尾加 _H_
示例：
  device_rtc.h        → DEVICE_RTC_H_
  http_server.h       → HTTP_SERVER_H_
  timer_sig.h         → TIMER_SIG_H_
  utils_string.h      → UTILS_STRING_H_
```

### 3.2 命名空间说明

由于 C 语言**不支持命名空间**（namespace），大型项目中通常采用"模块前缀 + 下划线"的方式来模拟命名空间效果，避免符号冲突。

```c
// ✅ 正确示例：使用模块前缀隔离符号
void Rtc_Init(void);
void Rtc_GetTime(RtcTime_T *pstTime);

void Gpio_Init(void);
void Gpio_SetMode(uint32_t uiPin, uint32_t uiMode);

// ❌ 错误示例：不同模块使用相同的函数名
void Init(void);      // 哪个模块的 Init？
void GetTime(void);   // 哪个模块的 GetTime？
```

---

## 4. 目录结构建议

推荐的项目目录结构：

```
project/
├── src/                    // 源代码目录
│   ├── module_name/        // 模块目录
│   │   ├── public_api.h    // 模块对外接口头文件
│   │   ├── public_api.c    // 模块对外接口源文件
│   │   ├── component_a.c   // 组件实现
│   │   └── internal/       // 内部实现（不对外暴露）
│   │       ├── helper.h
│   │       └── helper.c
│   └── utils/              // 工具模块
│       ├── utils_math.h / utils_math.c
│       └── utils_string.h / utils_string.c
├── include/                // 对外公开头文件
├── tests/                  // 测试代码
│   ├── unit/               // 单元测试
│   └── integration/        // 集成测试
├── docs/                   // 文档
├── Makefile                // 构建文件（或 CMakeLists.txt）
└── README.md               // 项目说明
```

---

## 5. 总结

开发过程中请严格遵守上述命名规范与文件模板结构，确保项目代码风格统一且符合知识产权保护要求。

**核心原则：**
1. **一致性** — 全项目统一遵循本规范
2. **可读性** — 命名以清晰表达意图为第一原则
3. **可维护性** — 文件结构清晰，便于后续维护
4. **安全性** — 头文件保护宏、模块前缀隔离，避免符号冲突

---

## 6. 附录：模板文件位置

本项目使用的文件模板位于：

| 文件类型 | 模板文件 | 用途 |
|----------|----------|------|
| C 头文件 | `c_h.xml` | 创建 `.h` 文件时使用的模板 |
| C 源文件 | `c_c.xml` | 创建 `.c` 文件时使用的模板 |

### 6.1 Eclipse 模板配置

(1) 导入 C 头文件模板：点击 "Import"，选择 `c_h.xml` 文件，点击 "打开"，点击 "OK"。

(2) 导入 C 源文件模板：点击 "Import"，选择 `c_c.xml` 文件，点击 "打开"，点击 "OK"。

(3) 使用模板：新建文件时选择对应的模板即可。

### 6.2 VSCode 模板配置

将 `C.json` 文件拷贝到 `C:\Users\Administrator\AppData\Roaming\Code\User\snippets` 目录下。

在 `.c` 类型文件或者 `.h` 类型文件中输入快捷指令 `Template`，快速生成 C 语言的文件模板。

---

*文档版本：V1.0*
*最后更新：2026-06-17*
*修订说明：参考 c_h.xml 和 c_c.xml 模板*
