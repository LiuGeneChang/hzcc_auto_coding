# C++ 文件命名与结构规范

## 1. 文件命名规范

为确保代码的一致性和可维护性，所有 C++ 源文件与头文件需遵循以下命名规则：

### 1.1 基本规则

1. **字符限制**：[红线规则]文件夹和文件名必须全部使用**小写字母**，单词间用下划线 `_` 分隔。
2. **文件扩展名**：
   - C++ 源文件：`.cpp`
   - C++ 头文件：`.h`（或 `.hpp`，项目需统一）
   - C 源文件：`.c`（仅限纯 C 代码）
   - 模板实现：`.tpp` 或 `.inl`
   - 接口定义：`.idl`（如适用）
3. **编码格式**：文本编码格式统一为 UTF-8（无 BOM）。

### 1.2 命名结构

| 文件类型 | 命名格式 | 示例 |
|----------|----------|------|
| 模块接口 | `<module>_<interface>.h` | `network_client.h` |
| 模块实现 | `<module>_<component>.cpp` | `network_socket.cpp` |
| 内部文件 | `<module>/<submodule>_<name>.h` | `timer/signal_handler.h` |
| 工具类 | `utils_<purpose>.h/.cpp` | `utils_string.h` |
| 测试文件 | `<source>_test.cpp` | `network_client_test.cpp` |

### 1.3 命名原则

- **语义优先**：文件名应清晰表达其用途，避免过度缩写
- **模块名长度**：建议 **3~12 个字母**，以保证可读性为准（原"5~6 个字母"过于严格）
- **避免冲突**：不得使用标准库或系统提供的文件名（如 `stdint.h`、`thread.h`、`db.h`）
- **成对出现**：`.h` 与 `.cpp` 应尽量成对出现（纯头文件库除外）
- **明确性**：文件名应包含模块上下文，例如 `http_server_logs.h` 比 `logs.h` 更好

### 1.4 示例

**✅ 推荐：**
```
network_client.h / network_client.cpp
http_server.h / http_server.cpp
utils/json_parser.h
tests/crypto_test.cpp
device_rtc.h
device_keyboard.c
```

**❌ 避免：**
```
client.h              // 缺少模块名，不够明确
ntwk_clnt.h           // 过度缩写
HTTPServer.h          // 不应使用大写字母
stdint.h              // 与系统文件冲突
```

---

## 2. 文件头模板规范

所有文件必须在文件头部包含标准的版权说明及元数据信息。模板基于 `cpp_h.xml`（头文件）和 `cpp_cpp.xml`（源文件）生成。

### 2.1 版权说明

文件开头必须包含 HangZhou Changchuan Technology Co.,Ltd 的版权声明，涵盖软件产品所有版本、源代码、文档及相关服务。未经书面授权不得修改、使用、复制或传播。

### 2.2 元数据信息

文件头部需包含以下元数据字段：

| 字段 | 模板变量 | 示例 |
|------|----------|------|
| File Name | `${file_name}` | `network_client.h` |
| Created on | `${currentDate:date('yyyy.MM.dd')}` | `2026.06.15` |
| Version | `V1.0` | `V1.0` |
| Author | `${user}` | `Zhang San` |
| Description | `TODO`（生成时由 AI 替换为实际描述） | `网络客户端模块对外接口` |

### 2.3 历史记录

需包含修改历史记录表，记录日期、作者、版本及修改注释：

```cpp
/*  
 * History    
 *-----------------------------------------------------------------------------
 *  Date        Author      Version     Comments  
 *-----------------------------------------------------------------------------
 *  ${currentDate:date('yyyy.MM.dd')}   ${user}     V1.0        Initialization
 *-----------------------------------------------------------------------------
 */
```

### 2.4 头文件结构

头文件由 `cpp_h.xml` 模板生成，生成后的完整结构如下：

```
版权说明
元数据信息（File Name、Created on、Version、Author、Description）
历史记录表
#ifndef INCLUDE_GUARD_
#define INCLUDE_GUARD_

#include 区域

namespace 命名空间开始 {

  类型声明（枚举 / 结构体 / 类等）

} /* namespace 命名空间 */

#endif /* INCLUDE_GUARD_ */
```

### 2.5 源文件结构

源文件由 `cpp_cpp.xml` 模板生成，生成后的完整结构如下：

```
版权说明
元数据信息（File Name、Created on、Version、Author、Description）
历史记录表
#include "模块名.h"
#include 其他头文件

namespace 命名空间开始 {

  函数/方法实现

} /* namespace 命名空间 */
```

> 模板文件位于 `.claude/templates/cpp_h.xml` 和 `.claude/templates/cpp_cpp.xml`，为 Eclipse CDT 格式，由 `tools/gen_from_template.py` 脚本读取并生成文件。

---

## 3. 模板变量说明

XML 模板文件中使用的变量说明：

| 变量 | 说明 | 示例/格式 |
|------|------|-----------|
| `${file_name}` | 文件名（含扩展名） | `network_client.h` |
| `${currentDate:date('yyyy.MM.dd')}` | 创建/修改日期 | `2026.06.15` |
| `${user}` | 作者名 | `Zhang San` |
| `${include_guard_symbol}` | 头文件保护宏 | `NETWORK_CLIENT_H_` |
| `${includes}` | 头文件包含区域 | `#include <iostream>` |
| `${namespace_begin}` | 命名空间开始 | `namespace myproj {` |
| `${namespace_end}` | 命名空间结束 | `} /* namespace myproj */` |
| `${declarations}` | 声明/实现区域 | 类声明、函数原型等 |

### 3.1 保护宏生成规则

`${include_guard_symbol}` 由 IDE 自动生成，规则如下：

```
格式：<MODULE>_<COMPONENT>_H_
示例：
  network_client.h    → NETWORK_CLIENT_H_
  utils_string.h      → UTILS_STRING_H_
  timer_signal_handler.h → TIMER_SIGNAL_HANDLER_H_
```

---

## 4. 目录结构建议

推荐的项目目录结构：

```
project/
├── include/                    // 对外公开头文件（仅用户明确要求对外时，AI 可写入）
│   ├── module_name/
│   │   └── module_name.h       // 模块对外公开接口
│   └── utils/
│       └── utils_string.h
├── src/                        // AI 生成文件的默认根目录
│   ├── module_name/
│   │   ├── module_name.h       // 模块内部头文件（默认）
│   │   ├── module_name.cpp     // 模块实现
│   │   └── internal/           // 内部实现
│   │       ├── helper.h
│   │       └── helper.cpp
│   └── utils/
│       ├── utils_string.h
│       └── utils_string.cpp
├── tests/
│   ├── unit/
│   └── integration/
├── CMakeLists.txt
└── README.md
```

### 4.1 头文件放置原则

**默认内部，明确才对外：** 只要用户没有明确说"对外暴露"、"公共接口"、"跨模块"、"API"、"SDK" 等关键词，头文件统一放入 `src/<模块名>/`。仅当用户明确要求对外暴露时，头文件才放入 `include/<模块名>/`。

| 用户需求 | .h 路径 |
|---------|--------|
| 默认（未提及对外） | `src/<模块名>/<模块名>.h` |
| 明确要求对外/公共/API | `include/<模块名>/<模块名>.h` |

---

## 5. 总结

开发过程中请严格遵守上述命名规范与文件模板结构，确保项目代码风格统一且符合知识产权保护要求。

**核心原则：**
1. **一致性** — 全项目统一遵循本规范
2. **可读性** — 命名以清晰表达意图为第一原则
3. **可维护性** — 文件结构清晰，便于后续维护
4. **安全性** — 头文件保护、命名空间隔离，避免符号冲突
5. **默认内部** — 头文件默认放入 `src/<模块名>/`，仅用户明确要求对外时才放入 `include/<模块名>/`

---

## 6. 附录：模板文件位置

本项目使用的文件模板位于：

| 文件类型 | 模板文件 | 用途 |
|----------|----------|------|
| C++ 头文件 | `.claude/templates/cpp_h.xml` | 创建 `.h` 文件时使用的模板 |
| C++ 源文件 | `.claude/templates/cpp_cpp.xml` | 创建 `.cpp` 文件时使用的模板 |

这两个 XML 文件是 Eclipse CDT 风格的代码模板。可使用 `tools/gen_from_template.py` 脚本自动生成文件：

```bash
# 内部头文件（默认）
python tools/gen_from_template.py \
    --template .claude/templates/cpp_h.xml \
    --output src/module_name/module_name.h \
    --file-name module_name.h

# 对外头文件（仅用户明确要求时）
python tools/gen_from_template.py \
    --template .claude/templates/cpp_h.xml \
    --output include/module_name/module_name.h \
    --file-name module_name.h
```

脚本会自动替换模板中的 `${file_name}`、`${include_guard_symbol}`、`${currentDate:date('yyyy.MM.dd')}` 等变量，并检测当前用户作为作者信息。

---

*文档版本：V2.5*  
*最后更新：2026-07-05*  
*修订说明：① 明确头文件放置原则（默认内部 src/，仅明确要求对外时才放 include/）② AI 可编辑 include/ 已有文件以满足跨模块依赖维护*
