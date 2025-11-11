"""
终端输入处理抽象接口

本模块定义终端交互的核心抽象层，用于解决：
1. 方向键失效问题
2. 退格键破坏提示符问题
3. 命令识别异常问题

设计原则：
- 终端状态隔离：提示符与输入缓冲区物理分离
- 平台适配：通过子类实现 POSIX/Windows 专用逻辑
- 异常安全：所有操作必须保证终端状态可恢复
"""

from abc import ABC, abstractmethod
from typing import Optional


class IInputHandler(ABC):
    """
    终端输入处理抽象接口
    
    职责：
    1. 安全读取用户输入（处理方向键、退格键、Tab键）
    2. 管理命令历史记录
    3. 集成补全功能
    4. 保护提示符不被破坏
    """
    
    @abstractmethod
    def setup(self) -> None:
        """
        初始化终端设置
        
        要求：
        - 配置按键绑定（方向键、Tab键等）
        - 注册补全器
        - 禁止修改全局终端状态（必须可恢复）
        
        实现注意：
        - POSIX: 配置 readline
        - Windows: 设置控制台模式（启用虚拟终端序列）
        """
        pass
    
    @abstractmethod
    def read_line(self, prompt: str) -> str:
        """
        安全读取一行输入
        
        :param prompt: 动态提示符（如 "[file.txt]> "）
        :return: 用户输入的命令（不包含提示符）
        
        关键保证：
        1. 退格键只删除输入内容，永不破坏提示符
        2. 方向键可导航历史命令（↑查看上一条，↓查看下一条）
        3. Tab键触发补全（单次补全，双击显示候选）
        4. 任何异常时返回空字符串（不中断主循环）
        5. EOF (Ctrl+D/Ctrl+Z) 时返回空字符串
        
        实现要点：
        - POSIX: 使用 input() + readline 自动处理
        - Windows: 手动管理输入缓冲区，逐字符解析
        """
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """
        恢复终端原始设置
        
        要求：
        - 必须在程序退出时调用（通过 finally 保证）
        - 清理临时配置（按键绑定、控制台模式等）
        - 保存命令历史到文件（可选）
        
        实现注意：
        - 不能抛出异常（捕获并记录日志）
        """
        pass
    
    def add_to_history(self, command: str) -> None:
        """
        添加命令到历史记录（可选实现）
        
        :param command: 用户输入的命令
        
        默认行为：子类可选择性实现
        - POSIX: readline 自动管理历史
        - Windows: 手动维护历史列表
        """
        pass
    
    def get_history(self) -> list:
        """
        获取命令历史列表（调试用）
        
        :return: 历史命令列表（最新的在最后）
        
        默认返回空列表（子类可覆盖）
        """
        return []
    
    def set_completer(self, completer: Optional[object]) -> None:
        """
        设置补全器（运行时可更换）
        
        :param completer: 实现 ICompleter 接口的对象
        
        允许子类在运行时更换补全策略
        """
        pass


class InputHandlerError(Exception):
    """终端输入处理异常基类"""
    pass


class TerminalSetupError(InputHandlerError):
    """终端初始化失败"""
    pass


class TerminalCleanupError(InputHandlerError):
    """终端清理失败"""
    pass
