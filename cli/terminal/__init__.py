"""
终端输入处理模块

提供跨平台终端输入抽象，自动检测并使用合适的实现：
- POSIX (Linux/macOS): 使用 readline
- Windows: 使用 msvcrt 纯 Python 实现

使用方法：
```python
from cli.terminal import create_input_handler

# 创建输入处理器
handler = create_input_handler(completer=my_completer)

# 初始化
handler.setup()

try:
    while True:
        line = handler.read_line(">>> ")
        if not line:
            break
        process_command(line)
finally:
    # 清理（必须！）
    handler.cleanup()
```
"""

import sys
from typing import Optional

from .base import IInputHandler, TerminalSetupError


def detect_platform() -> str:
    """
    检测当前平台
    
    :return: 'posix', 'windows', 或 'unknown'
    """
    if sys.platform == 'win32':
        return 'windows'
    elif sys.platform in ('linux', 'darwin', 'freebsd', 'openbsd'):
        return 'posix'
    else:
        return 'unknown'


def create_input_handler(
    completer: Optional[object] = None,
    force_platform: Optional[str] = None,
    **kwargs
) -> IInputHandler:
    """
    工厂函数：创建平台适配的输入处理器
    
    :param completer: 补全器对象（实现 ICompleter 接口）
    :param force_platform: 强制使用特定平台实现（用于测试）
                          可选值：'posix', 'windows'
    :param kwargs: 传递给具体实现的额外参数
                   - history_file: 历史文件路径（POSIX）
                   - max_history: 最大历史数（Windows）
    :return: IInputHandler 实例
    :raises TerminalSetupError: 平台不支持或初始化失败
    
    示例：
    ```python
    # 自动检测平台
    handler = create_input_handler(completer=my_completer)
    
    # 指定历史文件
    handler = create_input_handler(
        completer=my_completer,
        history_file='~/.my_app_history'
    )
    
    # 测试时强制使用特定实现
    handler = create_input_handler(
        force_platform='windows',
        completer=mock_completer
    )
    ```
    """
    platform = force_platform or detect_platform()
    
    if platform == 'posix':
        try:
            from .posix_terminal import PosixInputHandler
            return PosixInputHandler(completer=completer, **kwargs)
        except ImportError as e:
            raise TerminalSetupError(
                f"Failed to create POSIX input handler: {e}\n"
                "readline module may not be available."
            )
    
    elif platform == 'windows':
        try:
            from .win_terminal import WinInputHandler
            return WinInputHandler(completer=completer, **kwargs)
        except ImportError as e:
            raise TerminalSetupError(
                f"Failed to create Windows input handler: {e}\n"
                "msvcrt module may not be available."
            )
    
    else:
        raise TerminalSetupError(
            f"Unsupported platform: {sys.platform}\n"
            "This terminal input module supports POSIX (Linux/macOS) and Windows only."
        )


# 导出公共接口
__all__ = [
    'IInputHandler',
    'create_input_handler',
    'detect_platform',
    'TerminalSetupError',
]
