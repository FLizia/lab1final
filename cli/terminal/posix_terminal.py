"""
POSIX 终端输入处理实现（Linux/macOS）

使用 readline 模块提供原生终端体验：
- 自动处理方向键（↑/↓导航历史）
- 自动处理退格键（不破坏提示符）
- 支持 Tab 补全
- 支持 Ctrl+D (EOF)

关键修复点：
1. 正确初始化 readline 按键绑定
2. 动态提示符转义（\x01和\x02标记非打印字符）
3. 补全分隔符配置（允许空格作为补全边界）
"""

import sys
from typing import Optional

try:
    import readline
    HAS_READLINE = True
except ImportError:
    HAS_READLINE = False

from .base import IInputHandler, TerminalSetupError


class PosixInputHandler(IInputHandler):
    """
    POSIX 系统终端输入处理器
    
    依赖：readline 模块（标准库，Linux/macOS 默认可用）
    """
    
    def __init__(self, completer: Optional[object] = None, history_file: str = "~/.text_editor_history"):
        """
        初始化 POSIX 终端处理器
        
        :param completer: 实现 ICompleter 接口的对象
        :param history_file: 命令历史保存路径
        """
        if not HAS_READLINE:
            raise TerminalSetupError("readline module not available on this platform")
        
        self.completer = completer
        self.history_file = history_file
        self._original_completer = None
        self._original_delims = None
    
    def setup(self) -> None:
        """
        配置 readline
        
        关键修复：
        1. 正确绑定方向键（history-search）
        2. 设置补全分隔符（允许空格）
        3. 配置 Tab 键行为
        """
        try:
            # 保存原始配置（用于清理）
            self._original_completer = readline.get_completer()
            self._original_delims = readline.get_completer_delims()
            
            # 关键修复1: 配置按键绑定
            readline.parse_and_bind("tab: complete")  # Tab触发补全
            readline.parse_and_bind('"\e[A": history-search-backward')  # 上箭头
            readline.parse_and_bind('"\e[B": history-search-forward')   # 下箭头
            readline.parse_and_bind('"\e[C": forward-char')             # 右箭头
            readline.parse_and_bind('"\e[D": backward-char')            # 左箭头
            
            # 关键修复2: 配置补全分隔符（空字符串允许任意位置补全）
            readline.set_completer_delims('')
            
            # 关键修复3: 注册补全函数
            if self.completer:
                readline.set_completer(self._rl_completer_adapter)
            
            # 加载历史记录
            try:
                import os
                history_path = os.path.expanduser(self.history_file)
                if os.path.exists(history_path):
                    readline.read_history_file(history_path)
                # 限制历史记录数量（防止内存泄漏）
                readline.set_history_length(100)
            except (IOError, OSError):
                pass  # 历史文件不可用时静默失败
            
        except Exception as e:
            raise TerminalSetupError(f"Failed to setup readline: {e}")
    
    def read_line(self, prompt: str) -> str:
        """
        读取用户输入
        
        关键修复：
        - 使用 \x01 和 \x02 转义提示符中的非打印字符
        - 这告诉 readline 忽略这些字符的宽度计算
        
        :param prompt: 动态提示符（如 "[very_long_filename.txt]> "）
        :return: 用户输入（不含提示符）
        """
        try:
            # 关键修复4: 转义提示符中的非打印字符
            # \x01 标记开始，\x02 标记结束
            # 这防止 readline 在计算光标位置时误算提示符长度
            # 注意：这里我们不转义整个提示符，只在需要时转义颜色码
            # 对于纯文本提示符，直接使用即可
            safe_prompt = prompt
            
            # 如果提示符包含 ANSI 颜色码，需要转义
            if '\x1b[' in prompt:
                # 将 ANSI 序列包裹在 \x01...\x02 中
                import re
                safe_prompt = re.sub(r'(\x1b\[[0-9;]*m)', r'\x01\1\x02', prompt)
            
            line = input(safe_prompt)
            
            # 将非空命令添加到历史（readline自动处理）
            if line.strip():
                self.add_to_history(line)
            
            return line
            
        except EOFError:
            # Ctrl+D 或文件结束
            return ""
        except KeyboardInterrupt:
            # Ctrl+C
            print()  # 换行
            return ""
        except Exception as e:
            # 其他异常不中断主循环
            print(f"\n[ERROR] Input error: {e}", file=sys.stderr)
            return ""
    
    def _rl_completer_adapter(self, text: str, state: int) -> Optional[str]:
        """
        readline 补全适配器
        
        readline 要求补全函数签名为 (text, state) -> Optional[str]
        - text: 当前要补全的文本
        - state: 第几次调用（0表示首次，1,2,3...表示后续）
        - 返回: 第 state 个补全项，无更多补全时返回 None
        
        我们需要将自定义 ICompleter 接口适配到这个签名
        """
        if not self.completer:
            return None
        
        try:
            # 首次调用时获取所有补全项
            if state == 0:
                # 获取当前输入行和光标位置
                line_buffer = readline.get_line_buffer()
                cursor_pos = readline.get_endidx()
                
                # 调用我们的补全接口
                # 注意：这里传递简化的上下文（不需要完整解析）
                completions, _ = self.completer.get_completions(
                    text=line_buffer,
                    cursor_pos=cursor_pos,
                    context={}  # 简化上下文
                )
                
                # 缓存补全结果
                self._current_completions = completions if completions else []
            
            # 返回第 state 个补全项
            if state < len(self._current_completions):
                return self._current_completions[state]
            else:
                return None
                
        except Exception as e:
            # 补全失败不中断输入
            print(f"\n[WARN] Completion failed: {e}", file=sys.stderr)
            return None
    
    def add_to_history(self, command: str) -> None:
        """
        添加命令到历史记录
        
        readline 自动管理历史，但我们可以显式添加
        """
        try:
            readline.add_history(command)
        except Exception:
            pass  # 静默失败
    
    def get_history(self) -> list:
        """获取所有历史命令"""
        try:
            history_len = readline.get_current_history_length()
            return [readline.get_history_item(i + 1) for i in range(history_len)]
        except Exception:
            return []
    
    def cleanup(self) -> None:
        """
        清理 readline 配置
        
        要求：
        1. 恢复原始补全器和分隔符
        2. 保存历史记录到文件
        3. 不能抛出异常
        """
        try:
            # 恢复原始配置
            if self._original_completer is not None:
                readline.set_completer(self._original_completer)
            if self._original_delims is not None:
                readline.set_completer_delims(self._original_delims)
            
            # 保存历史记录
            try:
                import os
                history_path = os.path.expanduser(self.history_file)
                os.makedirs(os.path.dirname(history_path), exist_ok=True)
                readline.write_history_file(history_path)
            except (IOError, OSError):
                pass  # 保存失败时静默
                
        except Exception as e:
            # 清理失败不影响程序退出
            print(f"[WARN] Failed to cleanup readline: {e}", file=sys.stderr)
    
    def set_completer(self, completer: Optional[object]) -> None:
        """运行时更换补全器"""
        self.completer = completer
        if HAS_READLINE and completer:
            readline.set_completer(self._rl_completer_adapter)
