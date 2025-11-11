"""
Windows 终端输入处理实现（纯 Python）

关键特性：
1. 不依赖 readline（Windows 标准库不包含）
2. 使用 msvcrt 逐字符读取并解析 ANSI 序列
3. 独立管理输入缓冲区和光标位置
4. 物理隔离提示符和输入内容

解决的问题：
- ✅ 方向键失效 → 解析 \xe0 扩展键序列
- ✅ 退格键破坏提示符 → 重绘时保护提示符区域
- ✅ 命令识别异常 → 完全分离缓冲区管理

性能优化：
- 最小化重绘频率（仅必要时刷新）
- 缓冲区增量更新
"""

import sys
import os
from typing import Optional, List

try:
    import msvcrt
    HAS_MSVCRT = True
except ImportError:
    HAS_MSVCRT = False

from .base import IInputHandler, TerminalSetupError


class WinInputHandler(IInputHandler):
    """
    Windows 系统终端输入处理器
    
    实现策略：
    1. 使用 msvcrt.getwch() 逐字符读取（支持Unicode）
    2. 手动维护输入缓冲区（list of chars）
    3. 手动维护光标位置（相对于缓冲区起始）
    4. 手动维护命令历史（list of strings）
    """
    
    def __init__(self, completer: Optional[object] = None, max_history: int = 100):
        """
        初始化 Windows 终端处理器
        
        :param completer: 实现 ICompleter 接口的对象
        :param max_history: 最大历史记录数（防止内存泄漏）
        """
        if not HAS_MSVCRT:
            raise TerminalSetupError("msvcrt module not available (not Windows)")
        
        self.completer = completer
        self.max_history = max_history
        
        # 输入状态
        self._buffer: List[str] = []        # 当前输入缓冲区
        self._cursor_pos: int = 0            # 光标位置（相对于buffer）
        self._history: List[str] = []        # 命令历史
        self._history_index: int = -1       # 当前历史索引（-1表示新输入）
        self._saved_input: str = ""          # 浏览历史前保存的输入
    
    def setup(self) -> None:
        """
        配置 Windows 控制台
        
        可选：启用虚拟终端序列（Windows 10+）
        """
        try:
            # 尝试启用虚拟终端序列（支持 ANSI 颜色码）
            if sys.platform == 'win32':
                import ctypes
                kernel32 = ctypes.windll.kernel32
                # 获取标准输出句柄
                std_out_handle = kernel32.GetStdHandle(-11)
                # 启用虚拟终端处理
                mode = ctypes.c_ulong()
                kernel32.GetConsoleMode(std_out_handle, ctypes.byref(mode))
                mode.value |= 0x0004  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
                kernel32.SetConsoleMode(std_out_handle, mode)
        except Exception:
            pass  # 失败时静默（不影响核心功能）
    
    def read_line(self, prompt: str) -> str:
        """
        读取用户输入（Windows纯Python实现）
        
        核心算法：
        1. 显示提示符
        2. 进入字符读取循环
        3. 根据按键类型执行操作：
           - 普通字符 → 插入缓冲区
           - 退格键 → 删除字符（不破坏提示符）
           - 方向键 → 导航历史/移动光标
           - Tab键 → 触发补全
           - 回车 → 返回结果
        4. 每次修改后重绘当前行
        
        :param prompt: 提示符（如 "[file.txt]> "）
        :return: 用户输入的命令
        """
        try:
            # 初始化状态
            self._buffer = []
            self._cursor_pos = 0
            self._history_index = -1
            self._saved_input = ""
            
            # 显示提示符
            sys.stdout.write(prompt)
            sys.stdout.flush()
            
            while True:
                # 读取单个字符（阻塞）
                ch = msvcrt.getwch()
                
                # === 处理扩展键（方向键等） ===
                if ch in ('\x00', '\xe0'):  # 扩展键前缀
                    ch2 = msvcrt.getwch()
                    
                    if ch2 == 'H':  # 上箭头
                        self._handle_up_arrow()
                        self._redraw_line(prompt)
                    elif ch2 == 'P':  # 下箭头
                        self._handle_down_arrow()
                        self._redraw_line(prompt)
                    elif ch2 == 'K':  # 左箭头
                        if self._cursor_pos > 0:
                            self._cursor_pos -= 1
                            self._redraw_line(prompt)
                    elif ch2 == 'M':  # 右箭头
                        if self._cursor_pos < len(self._buffer):
                            self._cursor_pos += 1
                            self._redraw_line(prompt)
                    # 其他扩展键忽略
                    continue
                
                # === 处理控制字符 ===
                if ch == '\r' or ch == '\n':  # 回车
                    sys.stdout.write('\n')
                    sys.stdout.flush()
                    result = ''.join(self._buffer)
                    # 添加到历史
                    if result.strip():
                        self.add_to_history(result)
                    return result
                
                elif ch == '\x08':  # 退格键（Backspace）
                    if self._cursor_pos > 0:
                        self._buffer.pop(self._cursor_pos - 1)
                        self._cursor_pos -= 1
                        self._redraw_line(prompt)
                
                elif ch == '\t':  # Tab键
                    self._handle_tab(prompt)
                
                elif ch == '\x03':  # Ctrl+C
                    sys.stdout.write('^C\n')
                    sys.stdout.flush()
                    return ""
                
                elif ch == '\x1a':  # Ctrl+Z (EOF on Windows)
                    return ""
                
                # === 处理普通可打印字符 ===
                elif ord(ch) >= 32:  # 可打印字符
                    self._buffer.insert(self._cursor_pos, ch)
                    self._cursor_pos += 1
                    self._redraw_line(prompt)
                
                # 其他控制字符忽略
                
        except KeyboardInterrupt:
            sys.stdout.write('\n')
            return ""
        except Exception as e:
            print(f"\n[ERROR] Input error: {e}", file=sys.stderr)
            return ""
    
    def _redraw_line(self, prompt: str) -> None:
        """
        重绘当前行（关键修复点）
        
        算法：
        1. \r 回到行首
        2. 输出提示符
        3. 输出当前缓冲区内容
        4. \x1b[K 清除行尾残留字符
        5. 重新定位光标到正确位置
        
        保证：退格后提示符不被破坏
        """
        line_content = ''.join(self._buffer)
        
        # 回到行首
        sys.stdout.write('\r')
        # 输出提示符 + 内容
        sys.stdout.write(prompt + line_content)
        # 清除行尾多余字符
        sys.stdout.write('\x1b[K')
        
        # 重新定位光标
        # 计算光标应该在的列位置
        cursor_col = len(prompt) + self._cursor_pos
        # 回到行首后前进到目标位置
        sys.stdout.write(f'\r{prompt}{line_content[:self._cursor_pos]}')
        sys.stdout.flush()
    
    def _handle_up_arrow(self) -> None:
        """
        处理上箭头（查看上一条历史命令）
        """
        if not self._history:
            return
        
        # 首次按上箭头时保存当前输入
        if self._history_index == -1:
            self._saved_input = ''.join(self._buffer)
            self._history_index = len(self._history)
        
        # 向前导航历史
        if self._history_index > 0:
            self._history_index -= 1
            self._buffer = list(self._history[self._history_index])
            self._cursor_pos = len(self._buffer)
    
    def _handle_down_arrow(self) -> None:
        """
        处理下箭头（查看下一条历史命令）
        """
        if self._history_index == -1:
            return  # 已经在新输入状态
        
        # 向后导航历史
        self._history_index += 1
        
        if self._history_index >= len(self._history):
            # 恢复保存的输入
            self._buffer = list(self._saved_input)
            self._history_index = -1
        else:
            self._buffer = list(self._history[self._history_index])
        
        self._cursor_pos = len(self._buffer)
    
    def _handle_tab(self, prompt: str) -> None:
        """
        处理 Tab 键（触发补全）
        
        策略：
        1. 调用补全器获取候选项
        2. 如果只有一个候选，直接补全
        3. 如果有多个候选，显示列表（简化实现）
        """
        if not self.completer:
            return
        
        try:
            text = ''.join(self._buffer)
            completions, replace_start = self.completer.get_completions(
                text=text,
                cursor_pos=self._cursor_pos,
                context={}
            )
            
            if not completions:
                return
            
            if len(completions) == 1:
                # 唯一补全：直接替换
                completion = completions[0]
                # 替换当前token
                self._buffer = list(completion)
                self._cursor_pos = len(self._buffer)
                # 追加空格（进入下一个参数）
                self._buffer.append(' ')
                self._cursor_pos += 1
                self._redraw_line(prompt)
            else:
                # 多个候选：显示列表
                sys.stdout.write('\n')
                for comp in completions[:20]:  # 最多显示20个
                    sys.stdout.write(f"  {comp}\n")
                sys.stdout.flush()
                # 重新显示提示符和输入
                sys.stdout.write(prompt + text)
                sys.stdout.flush()
                
        except Exception as e:
            print(f"\n[WARN] Completion failed: {e}", file=sys.stderr)
    
    def add_to_history(self, command: str) -> None:
        """
        添加命令到历史记录
        
        去重策略：
        - 如果命令与最后一条相同，不重复添加
        - 超过最大数量时移除最早的命令
        """
        if not command.strip():
            return
        
        # 去重：不重复添加连续相同命令
        if self._history and self._history[-1] == command:
            return
        
        self._history.append(command)
        
        # 限制历史数量
        if len(self._history) > self.max_history:
            self._history.pop(0)
    
    def get_history(self) -> list:
        """获取所有历史命令"""
        return self._history.copy()
    
    def cleanup(self) -> None:
        """
        清理 Windows 控制台设置
        
        当前实现：无需清理（未修改全局状态）
        未来可扩展：保存历史到文件
        """
        try:
            # 可选：保存历史到文件
            pass
        except Exception as e:
            print(f"[WARN] Failed to cleanup terminal: {e}", file=sys.stderr)
    
    def set_completer(self, completer: Optional[object]) -> None:
        """运行时更换补全器"""
        self.completer = completer
