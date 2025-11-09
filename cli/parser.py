"""命令解析器模块

职责：
  - 解析命令行输入
  - 支持带空格的双引号参数
  - 命令分发和参数验证
  
扩展点：
  - COMMAND_REGISTRY 支持动态注册新命令（Lab2 扩展用）
"""

import shlex
from typing import List, Callable, Any, Dict, Optional
from utils.validators import parse_position


class CommandParser:
    """命令解析器
    
    解析用户输入的命令并执行相应操作。
    """
    
    def __init__(self, workspace: 'Workspace'):
        """初始化命令解析器
        
        Args:
            workspace: 工作区实例
        """
        self.workspace = workspace
        self._setup_command_registry()
    
    def _setup_command_registry(self) -> None:
        """设置命令注册表"""
        # 命令注册表：命令名 -> 处理函数
        self.command_registry: Dict[str, Callable] = {
            'load': self._handle_load,
            'init-buffer': self._handle_init_buffer,
            'save': self._handle_save,
            'close': self._handle_close,
            'insert': self._handle_insert,
            'delete': self._handle_delete,
            'append': self._handle_append,
            'replace': self._handle_replace,
            'show': self._handle_show,
            'undo': self._handle_undo,
            'redo': self._handle_redo,
            'editor-list': self._handle_editor_list,
            'dir-tree': self._handle_dir_tree,
            'log-on': self._handle_log_on,
            'log-off': self._handle_log_off,
            'log-show': self._handle_log_show,
            'switch': self._handle_switch,
            # 预留扩展点：Lab2 新增命令可在此注册
            # 'custom_cmd': None
        }
    
    def parse_and_execute(self, command_line: str) -> Optional[str]:
        """解析并执行命令
        
        Args:
            command_line: 命令行字符串
            
        Returns:
            命令执行结果（如果有）
        """
        if not command_line.strip():
            return None
        
        # 使用 shlex 解析命令行（支持双引号）
        try:
            parts = shlex.split(command_line)
        except ValueError as e:
            return f"命令解析错误: {e}"
        
        if not parts:
            return None
        
        command = parts[0].lower()
        args = parts[1:]
        
        # 查找并执行命令
        handler = self.command_registry.get(command)
        if handler:
            try:
                return handler(command_line, args)
            except ValueError as e:
                return f"错误: {e}"
            except FileNotFoundError as e:
                return f"错误: {e}"
            except Exception as e:
                return f"执行命令时发生错误: {e}"
        else:
            return f"未知命令: {command}"
    
    def _handle_load(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 load 命令"""
        if len(args) != 1:
            return "用法: load <file_path>"
        
        self.workspace.load_file(args[0])
        return f"已加载文件: {args[0]}"
    
    def _handle_init_buffer(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 init-buffer 命令"""
        if len(args) < 1:
            return "用法: init-buffer <file_path> [--with-log]"
        
        file_path = args[0]
        with_log = '--with-log' in args
        
        self.workspace.init_buffer(file_path, with_log)
        return f"已初始化缓冲区: {file_path}" + (" (启用日志)" if with_log else "")
    
    def _handle_save(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 save 命令"""
        if len(args) == 0:
            # 保存当前文件
            if self.workspace.save_file():
                return "文件已保存"
            else:
                return "没有活动文件或保存失败"
        elif args[0] == '--all':
            # 保存所有文件
            self.workspace.save_file(save_all=True)
            return "所有文件已保存"
        else:
            # 保存到指定文件
            self.workspace.save_file(target=args[0])
            return f"文件已保存到: {args[0]}"
    
    def _handle_close(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 close 命令"""
        if len(args) == 0:
            if self.workspace.close_file():
                return "文件已关闭"
            else:
                return "没有活动文件"
        else:
            if self.workspace.close_file(args[0]):
                return f"文件已关闭: {args[0]}"
            else:
                return f"文件未打开: {args[0]}"
    
    def _handle_insert(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 insert 命令"""
        if len(args) != 2:
            return "用法: insert <line:col> <text>"
        
        line, col = parse_position(args[0])
        text = args[1]
        
        self.workspace.execute_command(command_line, 'insert', line, col, text)
        return "文本已插入"
    
    def _handle_delete(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 delete 命令"""
        if len(args) != 2:
            return "用法: delete <line:col> <length>"
        
        line, col = parse_position(args[0])
        length = int(args[1])
        
        if length < 0:
            return "删除长度必须为正数"
        
        self.workspace.execute_command(command_line, 'delete', line, col, length)
        return "文本已删除"
    
    def _handle_append(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 append 命令"""
        if len(args) != 1:
            return "用法: append <text>"
        
        text = args[0]
        self.workspace.execute_command(command_line, 'append', text)
        return "文本已追加"
    
    def _handle_replace(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 replace 命令"""
        if len(args) != 3:
            return "用法: replace <line:col> <length> <new_text>"
        
        line, col = parse_position(args[0])
        length = int(args[1])
        new_text = args[2]
        
        if length < 0:
            return "替换长度必须为正数"
        
        self.workspace.execute_command(command_line, 'replace', line, col, length, new_text)
        return "文本已替换"
    
    def _handle_show(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 show 命令"""
        start = None
        end = None
        
        if len(args) == 1:
            start = int(args[0])
        elif len(args) == 2:
            start = int(args[0])
            end = int(args[1])
        elif len(args) > 2:
            return "用法: show [start] [end]"
        
        result = self.workspace.execute_command(command_line, 'show', start, end)
        return result if result else "(空文件)"
    
    def _handle_undo(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 undo 命令"""
        self.workspace.undo()
        return "已撤销"
    
    def _handle_redo(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 redo 命令"""
        self.workspace.redo()
        return "已重做"
    
    def _handle_editor_list(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 editor-list 命令"""
        editors = self.workspace.get_editor_list()
        
        if not editors:
            return "没有打开的文件"
        
        lines = ["打开的文件:"]
        for info in editors:
            status = []
            if info['active']:
                status.append("活动")
            if info['modified']:
                status.append("已修改")
            if info['log_enabled']:
                status.append("日志")
            
            status_str = f" [{', '.join(status)}]" if status else ""
            lines.append(f"  - {info['path']}{status_str}")
        
        return '\n'.join(lines)
    
    def _handle_dir_tree(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 dir-tree 命令"""
        from utils.dir_tree import generate_simple_tree
        
        if len(args) == 0:
            path = "."
        else:
            path = args[0]
        
        return generate_simple_tree(path)
    
    def _handle_log_on(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 log-on 命令"""
        if len(args) == 0:
            # 对当前活动文件启用日志
            if not self.workspace.active_file:
                return "没有活动文件"
            file_path = self.workspace.active_file
        else:
            file_path = args[0]
        
        self.workspace.logger.log_on(file_path)
        return f"已启用日志: {file_path}"
    
    def _handle_log_off(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 log-off 命令"""
        if len(args) == 0:
            if not self.workspace.active_file:
                return "没有活动文件"
            file_path = self.workspace.active_file
        else:
            file_path = args[0]
        
        self.workspace.logger.log_off(file_path)
        return f"已禁用日志: {file_path}"
    
    def _handle_log_show(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 log-show 命令"""
        if len(args) == 0:
            if not self.workspace.active_file:
                return "没有活动文件"
            file_path = self.workspace.active_file
        else:
            file_path = args[0]
        
        return self.workspace.logger.log_show(file_path)
    
    def _handle_switch(self, command_line: str, args: List[str]) -> Optional[str]:
        """处理 switch 命令"""
        if len(args) != 1:
            return "用法: switch <file_path>"
        
        if self.workspace.switch_file(args[0]):
            return f"已切换到: {args[0]}"
        else:
            return f"文件未打开: {args[0]}"
