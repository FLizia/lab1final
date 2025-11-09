"""编辑器基类模块

职责：
  - 定义编辑器抽象接口
  - 提供工厂方法（预留 XMLEditor 扩展点）
  
扩展点：
  - 新增编辑器类型：继承 BaseEditor 并在 EditorFactory 中注册
  - 装饰器模式：LogEnabledEditor 装饰器（Lab2 扩展用）
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseEditor(ABC):
    """编辑器抽象基类
    
    所有编辑器实现必须继承此类并实现所有抽象方法。
    """
    
    def __init__(self, file_path: str):
        """初始化编辑器
        
        Args:
            file_path: 文件路径
        """
        self.file_path = file_path
        self.modified = False
    
    @abstractmethod
    def load_content(self, content: str) -> None:
        """加载文件内容
        
        Args:
            content: 文件内容字符串
        """
        pass
    
    @abstractmethod
    def get_content(self) -> str:
        """获取当前编辑器内容
        
        Returns:
            编辑器内容字符串
        """
        pass
    
    @abstractmethod
    def save(self) -> str:
        """保存文件
        
        Returns:
            保存的文件内容
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        """关闭编辑器"""
        pass
    
    @abstractmethod
    def execute_command(self, command: str, *args, **kwargs) -> Any:
        """执行编辑命令
        
        Args:
            command: 命令名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            命令执行结果
        """
        pass
    
    @abstractmethod
    def can_undo(self) -> bool:
        """检查是否可以撤销
        
        Returns:
            是否可以撤销
        """
        pass
    
    @abstractmethod
    def can_redo(self) -> bool:
        """检查是否可以重做
        
        Returns:
            是否可以重做
        """
        pass
    
    @abstractmethod
    def undo(self) -> None:
        """撤销上一次操作"""
        pass
    
    @abstractmethod
    def redo(self) -> None:
        """重做操作"""
        pass


class EditorFactory:
    """编辑器工厂类
    
    根据文件扩展名创建对应的编辑器实例。
    """
    
    @staticmethod
    def create_editor(file_path: str) -> BaseEditor:
        """创建编辑器实例
        
        Args:
            file_path: 文件路径
            
        Returns:
            编辑器实例
            
        注意：
            当前仅支持文本编辑器，未来可扩展 XML 编辑器等。
        """
        # 预留扩展点：Lab2 XML 编辑器
        # if file_path.endswith(".xml"):
        #     return XMLEditor(file_path)
        
        from core.text_editor import TextEditor
        return TextEditor(file_path)
