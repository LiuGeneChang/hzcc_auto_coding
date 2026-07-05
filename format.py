#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
clang-format v16 格式化脚本 (跨平台)
用法: python format.py [选项] [文件/文件夹...]

选项:
  -c, --check      仅检查，不修改（返回非0表示需要格式化）
  -d, --diff       显示差异
  -i, --inplace    原地修改（默认）
  -r, --recursive  递归遍历文件夹
  --ext            指定文件扩展名（默认: .cpp .h .hpp .c .cc .cxx）
  -h, --help       显示帮助
"""

import argparse
import difflib
import glob
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

# 默认支持的文件扩展名
DEFAULT_EXTENSIONS = ['.cpp', '.h', '.hpp', '.c', '.cc', '.cxx', '.hxx', '.ipp']

# 要求的版本
REQUIRED_VERSION = "16.0.6"

# 显示宽度（动态计算）
DISPLAY_WIDTH = 60


# ============================================================================
# 颜色输出
# ============================================================================
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

    @staticmethod
    def init():
        """Windows 终端颜色初始化"""
        if sys.platform == 'win32':
            os.system('')  # 启用 ANSI 转义序列
            # 设置代码页为 UTF-8，修复 Unicode 字符宽度问题
            os.system('chcp 65001 >nul 2>&1')
            # 设置输出编码为 UTF-8
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

    @staticmethod
    def enabled():
        """检查是否支持颜色输出"""
        if os.environ.get("NO_COLOR"):
            return False
        if not hasattr(sys.stdout, "isatty"):
            return False
        return sys.stdout.isatty()


USE_COLOR = Colors.enabled()


def stream_print(text, char_delay=0.002, line_delay=0.008):
    """流式打印文本"""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(char_delay)
    print()
    time.sleep(line_delay)


def c(text, *codes):
    """添加颜色"""
    if USE_COLOR and codes:
        return f"{''.join(codes)}{text}{Colors.RESET}"
    return str(text)


BANNER_LINES = [
    "   ██████╗██╗      █████╗ ███╗   ██╗ ██████╗ ",
    "  ██╔════╝██║     ██╔══██╗████╗  ██║██╔════╝ ",
    "  ██║     ██║     ███████║██╔██╗ ██║██║  ███╗",
    "  ██║     ██║     ██╔══██║██║╚██╗██║██║   ██║",
    "  ╚██████╗███████╗██║  ██║██║ ╚████║╚██████╔╝",
    "   ╚═════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ",
    "  ███████╗ ██████╗ ██████╗ ███╗   ███╗ █████╗ ████████╗",
    "  ██╔════╝██╔═══██╗██╔══██╗████╗ ████║██╔══██╗╚══██╔══╝",
    "  █████╗  ██║   ██║██████╔╝██╔████╔██║███████║   ██║   ",
    "  ██╔══╝  ██║   ██║██╔══██╗██║╚██╔╝██║██╔══██║   ██║   ",
    "  ██║     ╚██████╔╝██║  ██║██║ ╚═╝ ██║██║  ██║   ██║   ",
    "  ╚═╝      ╚═════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝   ",
]

# 开发者信息
DEVELOPER = "如遇问题请联系开发者: 003379"
BANNER_WIDTH = max(len(line) for line in BANNER_LINES)  # 60


def print_banner():
    """打印 ASCII 艺术镂空标题（两行版），左对齐"""
    for line in BANNER_LINES:
        print(c(line, Colors.CYAN, Colors.BOLD))


def get_key():
    """读取单个按键（支持方向键）"""
    if sys.platform == 'win32':
        import msvcrt
        key = msvcrt.getch()
        if key in (b'\x00', b'\xe0'):  # 特殊键前缀
            key2 = msvcrt.getch()
            if key2 == b'H':
                return 'up'
            elif key2 == b'P':
                return 'down'
            elif key2 == b'M':
                return 'right'
            elif key2 == b'K':
                return 'left'
        elif key == b'\r':
            return 'enter'
        elif key == b'\x1b':
            return 'esc'
        return key.decode('utf-8', errors='ignore')
    else:
        import tty
        import termios
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == '\x1b':  # ESC 序列
                ch2 = sys.stdin.read(1)
                if ch2 == '[':
                    ch3 = sys.stdin.read(1)
                    if ch3 == 'A':
                        return 'up'
                    elif ch3 == 'B':
                        return 'down'
                    elif ch3 == 'C':
                        return 'right'
                    elif ch3 == 'D':
                        return 'left'
                return 'esc'
            elif ch == '\r' or ch == '\n':
                return 'enter'
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def is_interactive():
    """检查是否是交互式终端"""
    try:
        return sys.stdin.isatty() and sys.stdout.isatty()
    except:
        return False


def select_menu(options, default=0, stream=True):
    """交互式上下选择菜单，返回选中的索引"""
    # 非交互式终端：直接返回默认值
    if not is_interactive():
        print(f"  {c('▸', Colors.GREEN)} {c(f'[{default+1}]', Colors.GREEN)} {c(options[default], Colors.GREEN, Colors.BOLD)} (自动选择)")
        return default

    selected = default

    # 隐藏光标
    sys.stdout.write('\033[?25l')
    sys.stdout.flush()

    # 首次绘制使用流式输出
    first_draw = stream

    try:
        while True:
            # 绘制菜单
            for i, option in enumerate(options):
                num = f"[{i+1}]"
                if i == selected:
                    # 选中项：高亮背景
                    line = f"  {c('▸', Colors.GREEN)} {c(num, Colors.GREEN, Colors.BOLD)} {c(option, Colors.GREEN, Colors.BOLD)}"
                else:
                    line = f"    {c(num, Colors.DIM)} {c(option, Colors.DIM)}"

                if first_draw:
                    # 流式输出
                    for char in line:
                        sys.stdout.write(char)
                        sys.stdout.flush()
                        time.sleep(0.0008)
                    sys.stdout.write('\033[K\n')
                    time.sleep(0.003)
                else:
                    sys.stdout.write(f"\r{line}\033[K\n")

            first_draw = False
            sys.stdout.flush()

            # 读取按键
            key = get_key()

            if key == 'up':
                selected = (selected - 1) % len(options)
            elif key == 'down':
                selected = (selected + 1) % len(options)
            elif key == 'enter':
                break
            elif key == 'esc' or key == 'q':
                selected = len(options) - 1  # 选择最后一项（结束）
                break
            elif key in ('1', '2', '3', '4', '5', '6', '7', '8', '9'):
                # 数字键直接选择
                idx = int(key) - 1
                if 0 <= idx < len(options):
                    selected = idx
                    break

            # 光标上移重绘
            sys.stdout.write(f'\033[{len(options)}A')
            sys.stdout.flush()

        return selected
    finally:
        # 显示光标
        sys.stdout.write('\033[?25h')
        sys.stdout.flush()


def show_welcome_with_progress(version, config_display, mode, file_count, common_prefix,
                                processing_done, current_file, stats, extensions=None, recursive=False,
                                start_callback=None):
    """显示欢迎信息和进度条（按文件数计算进度）"""
    print()

    # ===== 大字之前：详细 log 信息 =====
    # 运行模式映射
    mode_labels = {"check": "检查模式", "diff": "差异模式", "inplace": "格式化模式"}
    mode_label = mode_labels.get(mode, mode)

    import datetime
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 扩展名显示
    ext_display = " ".join(extensions) if extensions else ".cpp .h .hpp .c .cc .cxx .hxx .ipp"

    def log(msg):
        """流式打印日志"""
        prefix = f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} "
        sys.stdout.write(prefix)
        sys.stdout.flush()
        for char in msg:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(0.003)
        print()
        time.sleep(0.02)

    print(c("═" * DISPLAY_WIDTH, Colors.CYAN))
    print()

    # ===== CLANG FORMAT 大字（流式输出）=====
    for line in BANNER_LINES:
        stream_print(c(line, Colors.CYAN, Colors.BOLD), char_delay=0.0005, line_delay=0.0025)
    # 开发者信息
    stream_print(f"  {c(DEVELOPER, Colors.DIM)}", char_delay=0.001, line_delay=0.005)
    print()
    stream_print(c("═" * DISPLAY_WIDTH, Colors.CYAN), char_delay=0.0005)
    print()

    # ===== 大字之后：核心信息（聚焦区域）=====
    # 转换为相对路径显示
    try:
        config_rel = str(Path(config_display).relative_to(Path.cwd())) if config_display and not config_display.startswith("未找到") else config_display
    except ValueError:
        config_rel = config_display
    try:
        path_rel = str(Path(common_prefix).relative_to(Path.cwd())) if common_prefix else "."
        if path_rel == "":
            path_rel = "."
    except ValueError:
        path_rel = common_prefix

    stream_print(f"  {c('工具版本:', Colors.DIM)} clang-format {c(version, Colors.GREEN)}")
    stream_print(f"  {c('配置文件:', Colors.DIM)} {c(config_rel, Colors.WHITE)}")
    stream_print(f"  {c('扫描路径:', Colors.DIM)} {c(path_rel, Colors.WHITE)}")
    stream_print(f"  {c('文件数量:', Colors.DIM)} {c(file_count, Colors.CYAN)} 个")
    print()
    stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0005)

    # 欢迎信息（处理中/已完成状态会更新）
    welcome_msg_processing = c("  欢迎使用 clang-format 代码格式化工具，请稍后...", Colors.WHITE, Colors.BOLD)
    welcome_msg_done = c("  欢迎使用 clang-format 代码格式化工具，已完成！", Colors.GREEN, Colors.BOLD)
    print()
    stream_print(welcome_msg_processing, char_delay=0.003)
    print()

    # Banner 显示完毕，启动后台处理
    if start_callback:
        start_callback()

    # 进度条（按文件数计算）
    bar_width = 30
    start_time = time.time()

    while True:
        elapsed = time.time() - start_time
        spinner = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"][int(elapsed * 10) % 10]

        # 获取当前处理的文件信息
        current_path = current_file.get("path", "")
        current_status = current_file.get("status", "")
        processed = current_file.get("count", 0)

        # 按文件数计算进度
        progress = processed / file_count if file_count > 0 else 0
        filled = int(bar_width * progress)
        bar = "█" * filled + "░" * (bar_width - filled)

        # 构建当前文件显示（截断过长路径）
        max_file_display = 45
        if len(current_path) > max_file_display:
            file_display = "..." + current_path[-(max_file_display-3):]
        else:
            file_display = current_path.ljust(max_file_display)

        # 状态颜色
        if current_status == "已修改":
            status_display = c(f"[{current_status}]", Colors.YELLOW)
        elif current_status in ("无需修改", "格式正确", "无差异"):
            status_display = c(f"[{current_status}]", Colors.CYAN)
        elif current_status:
            status_display = c(f"[{current_status}]", Colors.RED)
        else:
            status_display = ""

        # 显示进度条和当前文件
        progress_text = f"{processed}/{file_count}"
        percent = int(progress * 100)

        if processing_done.is_set():
            # 处理完成，更新欢迎信息和进度条
            # 光标上移2行，更新欢迎信息
            sys.stdout.write(f"\033[2A\r{welcome_msg_done}{' ' * 40}\n\n")
            bar = "█" * bar_width
            line = f"\r  {c('✓', Colors.GREEN)} [{c(bar, Colors.GREEN)}] {c('100%', Colors.GREEN)} {c(progress_text, Colors.CYAN)}  {c('[全部完成]', Colors.GREEN, Colors.BOLD)}{' ' * 60}"
        else:
            line = f"\r  {c(spinner, Colors.CYAN)} [{c(bar, Colors.GREEN)}] {c(f'{percent}%', Colors.YELLOW)} {c(progress_text, Colors.CYAN)}  {file_display} {status_display}"

        sys.stdout.write(f"{line}{' ' * 10}")
        sys.stdout.flush()

        # 处理完成，等待用户输入
        if processing_done.is_set():
            break

        time.sleep(0.01)

    # 处理完成，等待500ms后显示统计汇总
    print()
    time.sleep(0.5)
    print()
    stream_print(c("  统计汇总", Colors.BOLD))
    print()

    # 统计信息
    modified = stats.get("modified", 0)
    unchanged = stats.get("unchanged", 0)
    failed = stats.get("failed", 0)
    need_format = stats.get("need_format", 0)
    has_diff = stats.get("has_diff", 0)

    stream_print(f"    {c('总计:', Colors.DIM)} {file_count} 个文件")
    if modified > 0:
        stream_print(f"    {c('已修改:', Colors.YELLOW)} {modified} 个")
    if unchanged > 0:
        stream_print(f"    {c('无需修改:', Colors.CYAN)} {unchanged} 个")
    if failed > 0:
        stream_print(f"    {c('失败:', Colors.RED)} {failed} 个")
    if need_format > 0:
        stream_print(f"    {c('需要格式化:', Colors.RED)} {need_format} 个")
    if has_diff > 0:
        stream_print(f"    {c('有差异:', Colors.YELLOW)} {has_diff} 个")

    # 等待500ms后显示菜单
    print()
    time.sleep(0.5)

    stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0005)
    print()
    stream_print(c("  查看更多 (↑↓ 选择, 回车确认):", Colors.WHITE, Colors.BOLD))
    print()

    options = ["仅异常", "详细信息", "查看差异", "日志信息", "操作指南", "结束"]
    selected = select_menu(options, default=0)

    # 返回选项名称
    return options[selected] if selected < len(options) else "结束"


def print_header(title):
    """打印标题"""
    print(c("═" * DISPLAY_WIDTH, Colors.CYAN))
    print(c(f"  {title}", Colors.BOLD, Colors.WHITE))
    print(c("═" * DISPLAY_WIDTH, Colors.CYAN))


def print_separator():
    """打印分隔线"""
    print(c("─" * DISPLAY_WIDTH, Colors.DIM))


def print_section(title):
    """打印小节标题"""
    print()
    print(c(f"▸ {title}", Colors.BOLD, Colors.BLUE))
    print_separator()


# ============================================================================
# 工具查找与版本检查
# ============================================================================
def find_clang_format():
    """查找 clang-format 可执行文件"""
    # 优先使用系统 PATH 中的
    clang_format = shutil.which('clang-format')
    if clang_format:
        return clang_format

    # 检查脚本目录下的 v16 版本
    script_dir = Path(__file__).parent
    local_cf = script_dir / 'v16' / 'clang-format'
    if local_cf.exists():
        return str(local_cf)

    # Windows: 检查常见位置
    if sys.platform == 'win32':
        local_cf_exe = script_dir / 'v16' / 'clang-format.exe'
        if local_cf_exe.exists():
            return str(local_cf_exe)

    return None


def get_version(clang_format):
    """获取 clang-format 版本号"""
    try:
        result = subprocess.run([clang_format, '--version'],
                                capture_output=True, text=True, encoding='utf-8', errors='replace')
        # 提取版本号: "clang-format version 16.0.6 ..." -> "16.0.6"
        import re
        match = re.search(r'version (\d+\.\d+\.\d+)', result.stdout)
        if match:
            return match.group(1)
    except Exception:
        pass
    return None


def find_clang_format_config():
    """查找 .clang-format 配置文件，从当前目录向上搜索"""
    current = Path.cwd()
    while current != current.parent:
        config = current / ".clang-format"
        if config.exists():
            return str(config.resolve())
        # 也检查 _clang-format
        config_alt = current / "_clang-format"
        if config_alt.exists():
            return str(config_alt.resolve())
        current = current.parent
    # 检查根目录
    for name in [".clang-format", "_clang-format"]:
        config = current / name
        if config.exists():
            return str(config.resolve())
    return None


def print_not_found_error():
    """打印未找到 clang-format 的错误信息"""
    print()
    print(c("┌" + "─" * 58 + "┐", Colors.RED))
    print(c("│", Colors.RED) + c("  ✗ 错误: 未找到 clang-format                              ", Colors.RED, Colors.BOLD) + c("│", Colors.RED))
    print(c("├" + "─" * 58 + "┤", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "  请使用以下方式安装:                                     " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + c(f"    pip install clang-format=={REQUIRED_VERSION}                      ", Colors.YELLOW) + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "  或参考项目文档 HOOKS_SETUP.md                           " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("└" + "─" * 58 + "┘", Colors.RED))
    print()


def print_version_error(current_version):
    """打印版本不匹配的错误信息"""
    print()
    print(c("┌" + "─" * 58 + "┐", Colors.RED))
    print(c("│", Colors.RED) + c("  ✗ 错误: clang-format 版本不匹配                         ", Colors.RED, Colors.BOLD) + c("│", Colors.RED))
    print(c("├" + "─" * 58 + "┤", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + f"  当前版本: {c(current_version, Colors.YELLOW):<47}" + c("│", Colors.RED))
    print(c("│", Colors.RED) + f"  要求版本: {c(REQUIRED_VERSION, Colors.GREEN):<47}" + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "  请执行以下命令更新:                                     " + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("│", Colors.RED) + c(f"    pip install clang-format=={REQUIRED_VERSION}                      ", Colors.YELLOW) + c("│", Colors.RED))
    print(c("│", Colors.RED) + "                                                          " + c("│", Colors.RED))
    print(c("└" + "─" * 58 + "┘", Colors.RED))
    print()


# ============================================================================
# 文件收集
# ============================================================================
def collect_files(paths, extensions, recursive):
    """收集所有需要处理的文件"""
    files = []

    for path in paths:
        path = Path(path)

        # 如果是文件，直接添加
        if path.is_file():
            files.append(str(path))
            continue

        # 如果是目录
        if path.is_dir():
            if recursive:
                for ext in extensions:
                    files.extend(str(f) for f in path.rglob(f'*{ext}'))
            else:
                for ext in extensions:
                    files.extend(str(f) for f in path.glob(f'*{ext}'))
            continue

        # 尝试 glob 模式匹配
        matches = glob.glob(str(path), recursive=recursive)
        if matches:
            for match in matches:
                if os.path.isfile(match):
                    files.append(match)
                elif os.path.isdir(match) and recursive:
                    for ext in extensions:
                        files.extend(str(f) for f in Path(match).rglob(f'*{ext}'))
        else:
            files.append(str(path))

    return sorted(set(files))


# ============================================================================
# 文件处理
# ============================================================================
def format_file(clang_format, filepath):
    """格式化文件并返回结果"""
    result = subprocess.run([clang_format, filepath],
                            capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.stdout


def check_file(clang_format, filepath):
    """检查文件是否需要格式化"""
    result = subprocess.run([clang_format, '--dry-run', '--Werror', filepath],
                            capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode == 0


def show_diff(original, formatted, filepath):
    """显示差异"""
    original_lines = original.splitlines(keepends=True)
    formatted_lines = formatted.splitlines(keepends=True)

    diff = list(difflib.unified_diff(
        original_lines, formatted_lines,
        fromfile=filepath, tofile=filepath + ' (formatted)',
        lineterm=''
    ))

    if not diff:
        return False

    for line in diff:
        line = line.rstrip('\n')
        if line.startswith('+') and not line.startswith('+++'):
            print(c(line, Colors.GREEN))
        elif line.startswith('-') and not line.startswith('---'):
            print(c(line, Colors.RED))
        elif line.startswith('@@'):
            print(c(line, Colors.CYAN))
        else:
            print(line)

    return True


def get_file_hash(filepath):
    """获取文件内容的简单 hash"""
    try:
        with open(filepath, 'rb') as f:
            import hashlib
            return hashlib.md5(f.read()).hexdigest()
    except Exception:
        return None


def process_file(clang_format, filepath, mode):
    """处理单个文件，返回 (成功, 状态描述)"""
    filepath = str(Path(filepath).resolve())

    if not os.path.exists(filepath):
        return False, "文件不存在"

    if mode == 'check':
        if check_file(clang_format, filepath):
            return True, "格式正确"
        else:
            return False, "需要格式化"

    elif mode == 'diff':
        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                original = f.read()
        except Exception as e:
            return False, f"读取失败: {e}"

        formatted = format_file(clang_format, filepath)

        if original == formatted:
            return True, "无差异"
        else:
            return False, "有差异"

    elif mode == 'inplace':
        hash_before = get_file_hash(filepath)

        result = subprocess.run([clang_format, '-i', filepath],
                                capture_output=True, text=True, encoding='utf-8', errors='replace')
        if result.returncode != 0:
            return False, f"格式化失败"

        hash_after = get_file_hash(filepath)

        if hash_before != hash_after:
            return True, "已修改"
        else:
            return True, "无需修改"

    return True, "未知"


# ============================================================================
# 主函数
# ============================================================================
def main():
    Colors.init()

    parser = argparse.ArgumentParser(
        description='clang-format v16 格式化脚本 (跨平台)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python format.py                       # 格式化 test_config.cpp
  python format.py -c                    # 检查是否需要格式化
  python format.py -d                    # 显示差异
  python format.py src/*.cpp             # 格式化匹配的文件
  python format.py src/                  # 格式化 src 目录下的文件
  python format.py -r src/               # 递归格式化 src 目录
  python format.py -r --ext .cpp .h src/ # 指定扩展名递归格式化
'''
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument('-c', '--check', action='store_true',
                           help='仅检查，不修改（返回非0表示需要格式化）')
    mode_group.add_argument('-d', '--diff', action='store_true',
                           help='显示差异')
    mode_group.add_argument('-i', '--inplace', action='store_true',
                           help='原地修改（默认）')

    parser.add_argument('-r', '--recursive', action='store_true',
                       help='递归遍历文件夹')
    parser.add_argument('--ext', nargs='+', metavar='EXT',
                       help=f'指定文件扩展名（默认: {" ".join(DEFAULT_EXTENSIONS)}）')
    parser.add_argument('--no-version-check', action='store_true',
                       help='跳过版本检查（默认要求 16.0.6）')
    parser.add_argument('files', nargs='*', help='要处理的文件或文件夹')
    parser.add_argument('-v', '--version', action='store_true',
                       help='显示 clang-format 版本')

    args = parser.parse_args()

    # 查找 clang-format
    clang_format = find_clang_format()
    if not clang_format:
        print_not_found_error()
        return 1

    # 获取版本
    version = get_version(clang_format)

    # 显示版本并退出
    if args.version:
        print(f"clang-format {version}")
        return 0

    # 检查版本
    if not args.no_version_check:
        if version != REQUIRED_VERSION:
            print_version_error(version or "未知")
            return 1

    # 确定模式
    if args.check:
        mode = 'check'
        mode_desc = "检查模式"
    elif args.diff:
        mode = 'diff'
        mode_desc = "差异模式"
    else:
        mode = 'inplace'
        mode_desc = "格式化模式"

    # 确定扩展名
    extensions = args.ext if args.ext else DEFAULT_EXTENSIONS
    extensions = [ext if ext.startswith('.') else f'.{ext}' for ext in extensions]

    # 确定文件列表
    paths = args.files
    if not paths:
        if args.recursive:
            # 递归模式默认扫描当前目录
            paths = ['.']
        else:
            # 非递归模式默认处理 test_config.cpp
            script_dir = Path(__file__).parent
            default_file = script_dir / 'test_config.cpp'
            if default_file.exists():
                paths = [str(default_file)]
            else:
                print(c("错误: 未指定文件，且默认文件 test_config.cpp 不存在", Colors.RED))
                return 1

    # 收集所有文件
    files = collect_files(paths, extensions, args.recursive)

    if not files:
        print(c("警告: 未找到任何匹配的文件", Colors.YELLOW))
        return 0

    # 查找配置文件
    config_path = find_clang_format_config()
    config_display = config_path if config_path else c("未找到", Colors.RED)

    # 获取文件路径的公共前缀（用于显示）
    if len(files) > 0:
        abs_files = [str(Path(f).resolve()) for f in files]
        common_prefix = os.path.commonpath(abs_files) if len(abs_files) > 1 else str(Path(abs_files[0]).parent)
    else:
        common_prefix = str(Path.cwd())

    # 计算最长文件路径用于对齐（需要提前计算以确定显示宽度）
    max_path_len = 0
    for filepath in files:
        try:
            display_path = str(Path(filepath).relative_to(Path.cwd()))
        except ValueError:
            display_path = filepath
        max_path_len = max(max_path_len, len(display_path))

    # 动态计算显示宽度: 2(缩进) + 1(图标) + 1(空格) + 路径 + 2(空格) + 8(状态) + 2(余量)
    global DISPLAY_WIDTH
    content_width = 2 + 1 + 1 + max_path_len + 2 + 8 + 2
    DISPLAY_WIDTH = max(BANNER_WIDTH, content_width)  # 最小等于 banner 宽度

    # 后台处理结果存储
    results = []
    stats = {
        "success": 0,
        "modified": 0,
        "unchanged": 0,
        "need_format": 0,
        "has_diff": 0,
        "failed": 0,
    }
    processing_done = threading.Event()
    current_file = {"info": "", "count": 0, "path": "", "status": ""}

    def background_process():
        """后台处理文件"""
        for i, filepath in enumerate(files):
            try:
                display_path = str(Path(filepath).relative_to(Path.cwd()))
            except ValueError:
                display_path = filepath

            # 更新当前处理的文件（用于实时显示）
            current_file["path"] = display_path
            current_file["count"] = i + 1

            success, status = process_file(clang_format, filepath, mode)

            # 统计
            if not success:
                stats["failed"] += 1
                if status == "需要格式化":
                    stats["need_format"] += 1
                elif status == "有差异":
                    stats["has_diff"] += 1
                icon = "✗"
            else:
                if status == "已修改":
                    stats["modified"] += 1
                elif status in ("无需修改", "格式正确", "无差异"):
                    stats["unchanged"] += 1
                stats["success"] += 1
                icon = "✓"

            # 更新当前文件状态（用于实时显示）
            current_file["status"] = status
            current_file["info"] = f"{icon} {display_path.ljust(max_path_len)}  [{status}]"

            results.append((display_path, success, status))

        processing_done.set()

    # 创建后台线程（但不启动，等 Banner 显示完再启动）
    worker = threading.Thread(target=background_process, daemon=True)

    # 显示欢迎动画和进度（按文件数计算）
    display_mode = show_welcome_with_progress(
        version, config_display, mode, len(files), common_prefix,
        processing_done, current_file, stats, extensions, args.recursive,
        start_callback=worker.start
    )

    # 等待后台处理完成
    worker.join()

    # 菜单循环
    while True:
        # 根据用户选择决定输出内容
        if display_mode == "结束":
            print()
            print(c("  已退出", Colors.DIM))
            break

        # 显示仅异常
        elif display_mode == "仅异常":
            print_section("详细信息 (仅异常)")
            shown_count = 0
            for display_path, success, status in results:
                if success and status in ("无需修改", "格式正确", "无差异"):
                    continue
                shown_count += 1
                if not success:
                    icon = c("✗", Colors.RED)
                    status_colored = c(f"[{status}]", Colors.RED)
                else:
                    icon = c("✓", Colors.GREEN)
                    if status == "已修改":
                        status_colored = c(f"[{status}]", Colors.YELLOW)
                    else:
                        status_colored = c(f"[{status}]", Colors.DIM)
                padded_path = display_path.ljust(max_path_len)
                stream_print(f"  {icon} {padded_path}  {status_colored}", char_delay=0.0005, line_delay=0.002)
            if shown_count == 0:
                stream_print(c("  (无异常文件)", Colors.GREEN), char_delay=0.001, line_delay=0.005)
            print()
            stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)

        # 显示详细信息
        elif display_mode == "详细信息":
            print_section("详细信息")
            for display_path, success, status in results:
                if not success:
                    icon = c("✗", Colors.RED)
                    status_colored = c(f"[{status}]", Colors.RED)
                else:
                    icon = c("✓", Colors.GREEN)
                    if status == "已修改":
                        status_colored = c(f"[{status}]", Colors.YELLOW)
                    elif status in ("无需修改", "格式正确", "无差异"):
                        status_colored = c(f"[{status}]", Colors.CYAN)
                    else:
                        status_colored = c(f"[{status}]", Colors.DIM)
                padded_path = display_path.ljust(max_path_len)
                stream_print(f"  {icon} {padded_path}  {status_colored}", char_delay=0.0005, line_delay=0.002)
            print()
            stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)

        # 查看差异
        elif display_mode == "查看差异":
            # check 模式不支持查看差异
            if mode == 'check':
                print_section("查看差异")
                stream_print(c("  检查模式不支持查看差异，请使用 -d 模式", Colors.YELLOW), char_delay=0.001, line_delay=0.005)
                print()
                stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)
            else:
                # 文件选择循环（查看差异后返回此菜单）
                while True:
                    print_section("查看差异 (选择文件)")
                    # 列出所有文件供选择
                    file_options = [display_path for display_path, _, _ in results]
                    file_options.append("返回")
                    print()
                    selected_idx = select_menu(file_options, default=len(file_options)-1)
                    if selected_idx >= len(results):
                        # 选择了"返回"，退出文件选择循环
                        break
                    selected_file = files[selected_idx]
                    print()
                    stream_print(c(f"  文件: {selected_file}", Colors.YELLOW), char_delay=0.001, line_delay=0.005)
                    print_separator()
                    # 读取文件并显示差异
                    try:
                        with open(selected_file, 'r', encoding='utf-8', errors='replace') as f:
                            original = f.read()
                        formatted = format_file(clang_format, selected_file)
                        if original == formatted:
                            stream_print(c("  (无差异)", Colors.GREEN), char_delay=0.001, line_delay=0.005)
                        else:
                            show_diff(original, formatted, selected_file)
                    except Exception as e:
                        stream_print(c(f"  读取失败: {e}", Colors.RED), char_delay=0.001, line_delay=0.005)
                    print()
                    stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)

        # 显示日志信息
        elif display_mode == "日志信息":
            import datetime
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ext_display = " ".join(extensions) if extensions else ".cpp .h .hpp .c .cc .cxx .hxx .ipp"
            mode_labels = {"check": "检查模式", "diff": "差异模式", "inplace": "格式化模式"}
            mode_label = mode_labels.get(mode, mode)

            print_section("日志信息")
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 开始执行 clang-format 格式化任务", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 工具版本: clang-format {c(version, Colors.GREEN)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 当前扫描路径: {c(common_prefix, Colors.WHITE)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 递归扫描: {c('是' if args.recursive else '否', Colors.YELLOW)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 文件扩展名: {c(ext_display, Colors.DIM)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 发现 {c(len(files), Colors.GREEN)} 个待处理文件", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 当前配置文件: {c(config_display, Colors.WHITE)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} 当前运行模式: {c(mode_label, Colors.GREEN, Colors.BOLD)}", char_delay=0.0008, line_delay=0.003)
            stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} {c('处理结果:', Colors.BOLD)}", char_delay=0.0008, line_delay=0.003)
            for display_path, success, status in results:
                if not success:
                    icon = c("✗", Colors.RED)
                    status_colored = c(f"[{status}]", Colors.RED)
                else:
                    icon = c("✓", Colors.GREEN)
                    if status == "已修改":
                        status_colored = c(f"[{status}]", Colors.YELLOW)
                    elif status in ("无需修改", "格式正确", "无差异"):
                        status_colored = c(f"[{status}]", Colors.CYAN)
                    else:
                        status_colored = c(f"[{status}]", Colors.DIM)
                padded_path = display_path.ljust(max_path_len)
                stream_print(f"  {c('[INFO]', Colors.CYAN)} {c(now, Colors.DIM)} {icon} {padded_path}  {status_colored}", char_delay=0.0005, line_delay=0.002)
            print()
            stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)

        # 显示操作指南
        elif display_mode == "操作指南":
            print_section("操作指南")
            stream_print(f"  {c('运行模式:', Colors.BOLD)}", char_delay=0.001, line_delay=0.005)
            stream_print(f"    {c('-c, --check', Colors.YELLOW)}    检查模式: 仅检查是否符合格式规范，不修改文件", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('-d, --diff', Colors.YELLOW)}     差异模式: 显示格式化前后的差异，不修改文件", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('-i, --inplace', Colors.YELLOW)}  格式化模式: 直接格式化并修改文件 {c('(默认)', Colors.DIM)}", char_delay=0.0008, line_delay=0.003)
            print()
            stream_print(f"  {c('其他参数:', Colors.BOLD)}", char_delay=0.001, line_delay=0.005)
            stream_print(f"    {c('-r, --recursive', Colors.YELLOW)} 递归扫描子目录中的所有文件", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('--ext', Colors.YELLOW)}           指定文件扩展名，如: --ext .cpp .h", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('--no-version-check', Colors.YELLOW)} 跳过 clang-format 版本检查", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('-v, --version', Colors.YELLOW)}   显示 clang-format 版本信息", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    {c('-h, --help', Colors.YELLOW)}      显示帮助信息", char_delay=0.0008, line_delay=0.003)
            print()
            stream_print(f"  {c('使用示例:', Colors.BOLD)}", char_delay=0.001, line_delay=0.005)
            stream_print(f"    python format.py {c('-r src/', Colors.WHITE)}              递归格式化 src 目录", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    python format.py {c('-c -r .', Colors.WHITE)}              递归检查当前目录", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    python format.py {c('-d file.cpp', Colors.WHITE)}          查看单个文件差异", char_delay=0.0008, line_delay=0.003)
            stream_print(f"    python format.py {c('--ext .cpp .h src/', Colors.WHITE)}   指定扩展名格式化", char_delay=0.0008, line_delay=0.003)
            print()
            stream_print(c("─" * DISPLAY_WIDTH, Colors.DIM), char_delay=0.0003, line_delay=0)

        # 显示菜单，等待下一次选择
        print()
        stream_print(c("  查看更多 (↑↓ 选择, 回车确认):", Colors.WHITE, Colors.BOLD), char_delay=0.001, line_delay=0.005)
        print()
        options = ["仅异常", "详细信息", "查看差异", "日志信息", "操作指南", "结束"]
        selected = select_menu(options, default=5)
        display_mode = options[selected] if selected < len(options) else "结束"

    print()
    print(c("═" * DISPLAY_WIDTH, Colors.CYAN))

    # 返回码
    if stats["failed"] > 0 or stats["need_format"] > 0 or stats["has_diff"] > 0:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
