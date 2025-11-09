"""文本编辑器实现模块

职责：
  - 基于行数组的文本存储（行号/列号从1开始）
  - 命令模式实现（所有编辑操作可撤销/重做）
  - 支持 insert/delete/append/replace 等基本操作
  
扩展点：
  - 新增编辑命令：继承 TextCommand 类
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from core.editor import BaseEditor
from utils.validators import validate_position


class TextCommand(ABC):
    """文本编辑命令抽象基类（命令模式）"""
    
    def __init__(self, editor: 'TextEditor'):
        """初始化命令
        
        Args:
            editor: 文本编辑器实例
        """
        self.editor = editor
    
    @abstractmethod
    def execute(self) -> None:
        """执行命令"""
        pass
    
    @abstractmethod
    def undo(self) -> None:
        """撤销命令"""
        pass
    
    def redo(self) -> None:
        """重做命令（默认实现为再次执行）"""
        self.execute()


class InsertCommand(TextCommand):
    """插入文本命令"""
    
    def __init__(self, editor: 'TextEditor', line: int, col: int, text: str):
        """初始化插入命令
        
        Args:
            editor: 文本编辑器实例
            line: 行号（从1开始）
            col: 列号（从1开始）
            text: 要插入的文本（可包含换行符）
        """
        super().__init__(editor)
        self.line = line
        self.col = col
        self.text = text
        self.deleted_text = ""  # 用于撤销
        self.lines_added = 0     # 记录添加的行数
    
    def execute(self) -> None:
        """执行插入操作"""
        lines = self.editor.lines
        
        # 空文件只能在1:1插入
        if len(lines) == 0:
            if self.line != 1 or self.col != 1:
                raise ValueError("行号或列号越界")
            # 分割文本并插入
            text_lines = self.text.split('\n')
            self.editor.lines.extend(text_lines)
            self.lines_added = len(text_lines)
            self.editor.modified = True
            return
        
        # 验证位置有效性
        validate_position(lines, self.line, self.col)
        
        # 获取目标行
        target_line = lines[self.line - 1]
        
        # 检查列号是否在有效范围内（可以在行尾+1）
        if self.col > len(target_line) + 1:
            raise ValueError("行号或列号越界")
        
        # 分割要插入的文本
        text_lines = self.text.split('\n')
        
        if len(text_lines) == 1:
            # 单行插入
            before = target_line[:self.col - 1]
            after = target_line[self.col - 1:]
            lines[self.line - 1] = before + self.text + after
        else:
            # 多行插入
            before = target_line[:self.col - 1]
            after = target_line[self.col - 1:]
            
            # 第一行
            lines[self.line - 1] = before + text_lines[0]
            
            # 中间行
            for i in range(1, len(text_lines) - 1):
                lines.insert(self.line - 1 + i, text_lines[i])
            
            # 最后一行
            lines.insert(self.line - 1 + len(text_lines) - 1, 
                        text_lines[-1] + after)
            
            self.lines_added = len(text_lines) - 1
        
        self.editor.modified = True
    
    def undo(self) -> None:
        """撤销插入操作"""
        lines = self.editor.lines
        
        if len(self.text.split('\n')) == 1:
            # 单行插入的撤销
            target_line = lines[self.line - 1]
            before = target_line[:self.col - 1]
            after = target_line[self.col - 1 + len(self.text):]
            lines[self.line - 1] = before + after
        else:
            # 多行插入的撤销
            text_lines = self.text.split('\n')
            before = lines[self.line - 1][:self.col - 1]
            
            # 获取最后一行的剩余部分
            last_line_idx = self.line - 1 + len(text_lines) - 1
            after = lines[last_line_idx][len(text_lines[-1]):]
            
            # 删除插入的行
            for _ in range(len(text_lines) - 1):
                lines.pop(self.line)
            
            # 恢复原始行
            lines[self.line - 1] = before + after


class DeleteCommand(TextCommand):
    """删除文本命令"""
    
    def __init__(self, editor: 'TextEditor', line: int, col: int, length: int):
        """初始化删除命令
        
        Args:
            editor: 文本编辑器实例
            line: 行号（从1开始）
            col: 列号（从1开始）
            length: 删除长度（不可跨行）
        """
        super().__init__(editor)
        self.line = line
        self.col = col
        self.length = length
        self.deleted_text = ""  # 保存删除的文本用于撤销
    
    def execute(self) -> None:
        """执行删除操作"""
        lines = self.editor.lines
        
        # 验证位置有效性
        validate_position(lines, self.line, self.col)
        
        target_line = lines[self.line - 1]
        
        # 检查删除长度是否超出行尾
        if self.col - 1 + self.length > len(target_line):
            raise ValueError("删除长度超出行尾")
        
        # 保存删除的文本
        self.deleted_text = target_line[self.col - 1:self.col - 1 + self.length]
        
        # 执行删除
        before = target_line[:self.col - 1]
        after = target_line[self.col - 1 + self.length:]
        lines[self.line - 1] = before + after
        
        self.editor.modified = True
    
    def undo(self) -> None:
        """撤销删除操作"""
        lines = self.editor.lines
        target_line = lines[self.line - 1]
        before = target_line[:self.col - 1]
        after = target_line[self.col - 1:]
        lines[self.line - 1] = before + self.deleted_text + after


class AppendCommand(TextCommand):
    """追加文本命令"""
    
    def __init__(self, editor: 'TextEditor', text: str):
        """初始化追加命令
        
        Args:
            editor: 文本编辑器实例
            text: 要追加的文本
        """
        super().__init__(editor)
        self.text = text
        self.lines_added = 0
    
    def execute(self) -> None:
        """执行追加操作"""
        text_lines = self.text.split('\n')
        self.editor.lines.extend(text_lines)
        self.lines_added = len(text_lines)
        self.editor.modified = True
    
    def undo(self) -> None:
        """撤销追加操作"""
        for _ in range(self.lines_added):
            if self.editor.lines:
                self.editor.lines.pop()


class ReplaceCommand(TextCommand):
    """替换文本命令"""
    
    def __init__(self, editor: 'TextEditor', line: int, col: int, 
                 length: int, new_text: str):
        """初始化替换命令
        
        Args:
            editor: 文本编辑器实例
            line: 行号（从1开始）
            col: 列号（从1开始）
            length: 替换长度
            new_text: 新文本
        """
        super().__init__(editor)
        self.line = line
        self.col = col
        self.length = length
        self.new_text = new_text
        self.old_text = ""
    
    def execute(self) -> None:
        """执行替换操作"""
        lines = self.editor.lines
        
        # 验证位置有效性
        validate_position(lines, self.line, self.col)
        
        target_line = lines[self.line - 1]
        
        # 检查替换长度是否超出行尾
        if self.col - 1 + self.length > len(target_line):
            raise ValueError("替换长度超出行尾")
        
        # 保存旧文本
        self.old_text = target_line[self.col - 1:self.col - 1 + self.length]
        
        # 执行替换
        before = target_line[:self.col - 1]
        after = target_line[self.col - 1 + self.length:]
        lines[self.line - 1] = before + self.new_text + after
        
        self.editor.modified = True
    
    def undo(self) -> None:
        """撤销替换操作"""
        lines = self.editor.lines
        target_line = lines[self.line - 1]
        before = target_line[:self.col - 1]
        after = target_line[self.col - 1 + len(self.new_text):]
        lines[self.line - 1] = before + self.old_text + after


class TextEditor(BaseEditor):
    """文本编辑器实现
    
    使用行数组存储文本，行号和列号从1开始。
    所有编辑操作使用命令模式实现，支持撤销/重做。
    """
    
    def __init__(self, file_path: str):
        """初始化文本编辑器
        
        Args:
            file_path: 文件路径
        """
        super().__init__(file_path)
        self.lines: List[str] = []
        self.undo_stack: List[TextCommand] = []
        self.redo_stack: List[TextCommand] = []
    
    def load_content(self, content: str) -> None:
        """加载文件内容
        
        Args:
            content: 文件内容字符串
        """
        if content:
            self.lines = content.split('\n')
        else:
            self.lines = []
        self.modified = False
        self.undo_stack.clear()
        self.redo_stack.clear()
    
    def get_content(self) -> str:
        """获取当前编辑器内容
        
        Returns:
            编辑器内容字符串
        """
        return '\n'.join(self.lines)
    
    def save(self) -> str:
        """保存文件
        
        Returns:
            保存的文件内容
        """
        self.modified = False
        return self.get_content()
    
    def close(self) -> None:
        """关闭编辑器"""
        self.lines.clear()
        self.undo_stack.clear()
        self.redo_stack.clear()
    
    def execute_command(self, command: str, *args, **kwargs) -> Optional[str]:
        """执行编辑命令
        
        Args:
            command: 命令名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            命令执行结果（show 命令返回内容）
        """
        if command == "insert":
            line, col, text = args
            cmd = InsertCommand(self, line, col, text)
            self._execute_and_record(cmd)
        elif command == "delete":
            line, col, length = args
            cmd = DeleteCommand(self, line, col, length)
            self._execute_and_record(cmd)
        elif command == "append":
            text = args[0]
            cmd = AppendCommand(self, text)
            self._execute_and_record(cmd)
        elif command == "replace":
            line, col, length, new_text = args
            cmd = ReplaceCommand(self, line, col, length, new_text)
            self._execute_and_record(cmd)
        elif command == "show":
            start = args[0] if len(args) > 0 else None
            end = args[1] if len(args) > 1 else None
            return self.show(start, end)
        else:
            raise ValueError(f"未知命令: {command}")
        
        return None
    
    def _execute_and_record(self, command: TextCommand) -> None:
        """执行命令并记录到撤销栈
        
        Args:
            command: 要执行的命令
        """
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()  # 执行新命令后清空重做栈
    
    def can_undo(self) -> bool:
        """检查是否可以撤销
        
        Returns:
            是否可以撤销
        """
        return len(self.undo_stack) > 0
    
    def can_redo(self) -> bool:
        """检查是否可以重做
        
        Returns:
            是否可以重做
        """
        return len(self.redo_stack) > 0
    
    def undo(self) -> None:
        """撤销上一次操作"""
        if not self.can_undo():
            raise ValueError("没有可撤销的操作")
        
        command = self.undo_stack.pop()
        command.undo()
        self.redo_stack.append(command)
    
    def redo(self) -> None:
        """重做操作"""
        if not self.can_redo():
            raise ValueError("没有可重做的操作")
        
        command = self.redo_stack.pop()
        command.redo()
        self.undo_stack.append(command)
    
    def show(self, start: Optional[int] = None, end: Optional[int] = None) -> str:
        """显示文件内容
        
        Args:
            start: 起始行号（从1开始），None 表示从第一行
            end: 结束行号（从1开始），None 表示到最后一行
            
        Returns:
            格式化的行内容（行号: 内容）
        """
        if len(self.lines) == 0:
            return ""
        
        start = start if start is not None else 1
        end = end if end is not None else len(self.lines)
        
        # 验证范围
        if start < 1 or end > len(self.lines) or start > end:
            raise ValueError("行号范围无效")
        
        result = []
        for i in range(start - 1, end):
            result.append(f"{i + 1}: {self.lines[i]}")
        
        return '\n'.join(result)
    
    def insert(self, line: int, col: int, text: str) -> None:
        """插入文本（支持跨行插入）
        
        Args:
            line: 行号（从1开始）
            col: 列号（从1开始）
            text: 要插入的文本（可包含换行符）
        """
        cmd = InsertCommand(self, line, col, text)
        self._execute_and_record(cmd)
    
    def delete(self, line: int, col: int, length: int) -> None:
        """删除文本（不可跨行）
        
        Args:
            line: 行号（从1开始）
            col: 列号（从1开始）
            length: 删除长度
        """
        cmd = DeleteCommand(self, line, col, length)
        self._execute_and_record(cmd)
    
    def append(self, text: str) -> None:
        """追加文本到末尾
        
        Args:
            text: 要追加的文本
        """
        cmd = AppendCommand(self, text)
        self._execute_and_record(cmd)
    
    def replace(self, line: int, col: int, length: int, new_text: str) -> None:
        """替换文本
        
        Args:
            line: 行号（从1开始）
            col: 列号（从1开始）
            length: 替换长度
            new_text: 新文本
        """
        cmd = ReplaceCommand(self, line, col, length, new_text)
        self._execute_and_record(cmd)
