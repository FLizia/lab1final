"""工作区管理模块

职责：
  - 全局状态协调（管理所有打开的编辑器）
  - 事件发布（观察者模式）
  - 状态持久化（备忘录模式）
  
扩展点：
  - 新增编辑器类型：继承 BaseEditor 并注册到工厂
  - 新增命令：扩展 cli/parser.py 的 COMMAND_REGISTRY
"""

import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from core.editor import BaseEditor, EditorFactory
from core.logger import Logger, CommandEvent, FileModifiedEvent


class Workspace:
    """工作区管理类
    
    管理所有打开的编辑器，协调文件操作，发布事件到观察者。
    """
    
    def __init__(self):
        """初始化工作区"""
        self.editors: Dict[str, BaseEditor] = {}  # 文件路径 -> 编辑器实例
        self.active_file: Optional[str] = None     # 当前活动文件
        self.logger = Logger()                     # 日志观察者
        self._observers: List[Logger] = [self.logger]
    
    def register_observer(self, observer: Logger) -> None:
        """注册观察者
        
        Args:
            observer: 观察者实例
        """
        if observer not in self._observers:
            self._observers.append(observer)
    
    def _notify_command_event(self, command_str: str, file_path: str) -> None:
        """通知命令事件
        
        Args:
            command_str: 命令字符串
            file_path: 文件路径
        """
        event = CommandEvent(
            command_str=command_str,
            file_path=file_path,
            timestamp=datetime.now()
        )
        for observer in self._observers:
            observer.on_command_event(event)
    
    def _notify_file_modified_event(self, file_path: str) -> None:
        """通知文件修改事件
        
        Args:
            file_path: 文件路径
        """
        event = FileModifiedEvent(file_path=file_path)
        for observer in self._observers:
            observer.on_file_modified_event(event)
    
    def load_file(self, file_path: str) -> None:
        """加载文件
        
        Args:
            file_path: 文件路径（相对或绝对路径）
            
        Raises:
            FileNotFoundError: 文件不存在
        """
        # 转换为绝对路径
        abs_path = os.path.abspath(file_path)
        
        # 检查文件是否已打开
        if abs_path in self.editors:
            self.active_file = abs_path
            return
        
        # 检查文件是否存在
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 读取文件内容
        try:
            with open(abs_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            raise IOError(f"读取文件失败: {e}")
        
        # 创建编辑器
        editor = EditorFactory.create_editor(abs_path)
        editor.load_content(content)
        
        # 检查文件首行是否包含 #log
        if content.startswith('#log'):
            self.logger.log_on(abs_path)
        
        # 添加到工作区
        self.editors[abs_path] = editor
        self.active_file = abs_path
    
    def init_buffer(self, file_path: str, with_log: bool = False) -> None:
        """初始化新文件缓冲区
        
        Args:
            file_path: 文件路径
            with_log: 是否启用日志
        """
        # 转换为绝对路径
        abs_path = os.path.abspath(file_path)
        
        # 检查文件是否已打开
        if abs_path in self.editors:
            self.active_file = abs_path
            return
        
        # 创建编辑器
        editor = EditorFactory.create_editor(abs_path)
        editor.load_content("")
        
        # 设置日志
        if with_log:
            self.logger.log_on(abs_path)
        
        # 添加到工作区
        self.editors[abs_path] = editor
        self.active_file = abs_path
    
    def save_file(self, target: Optional[str] = None, 
                  save_all: bool = False) -> bool:
        """保存文件
        
        Args:
            target: 目标文件路径（None 表示保存当前活动文件）
            save_all: 是否保存所有文件
            
        Returns:
            是否成功保存
        """
        if save_all:
            # 保存所有修改的文件
            for file_path, editor in self.editors.items():
                if editor.modified:
                    self._save_single_file(file_path, editor)
            return True
        else:
            # 保存单个文件
            file_path = target if target else self.active_file
            if not file_path:
                return False
            
            abs_path = os.path.abspath(file_path)
            if abs_path not in self.editors:
                return False
            
            self._save_single_file(abs_path, self.editors[abs_path])
            return True
    
    def _save_single_file(self, file_path: str, editor: BaseEditor) -> None:
        """保存单个文件
        
        Args:
            file_path: 文件路径
            editor: 编辑器实例
        """
        content = editor.save()
        
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        # 写入文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def close_file(self, file_path: Optional[str] = None) -> bool:
        """关闭文件
        
        Args:
            file_path: 文件路径（None 表示关闭当前活动文件）
            
        Returns:
            是否成功关闭
        """
        target = file_path if file_path else self.active_file
        if not target:
            return False
        
        abs_path = os.path.abspath(target)
        if abs_path not in self.editors:
            return False
        
        # 关闭编辑器
        self.editors[abs_path].close()
        del self.editors[abs_path]
        
        # 更新活动文件
        if self.active_file == abs_path:
            if self.editors:
                self.active_file = next(iter(self.editors.keys()))
            else:
                self.active_file = None
        
        return True
    
    def switch_file(self, file_path: str) -> bool:
        """切换活动文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否成功切换
        """
        abs_path = os.path.abspath(file_path)
        if abs_path in self.editors:
            self.active_file = abs_path
            return True
        return False
    
    def get_active_editor(self) -> Optional[BaseEditor]:
        """获取当前活动编辑器
        
        Returns:
            编辑器实例，如果没有活动文件则返回 None
        """
        if self.active_file:
            return self.editors.get(self.active_file)
        return None
    
    def execute_command(self, command_str: str, command: str, 
                       *args, **kwargs) -> Any:
        """在活动编辑器上执行命令
        
        Args:
            command_str: 原始命令字符串（用于日志）
            command: 命令名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            命令执行结果
            
        Raises:
            ValueError: 没有活动文件
        """
        editor = self.get_active_editor()
        if not editor:
            raise ValueError("没有活动文件")
        
        # 执行命令
        result = editor.execute_command(command, *args, **kwargs)
        
        # 发布命令事件（仅针对编辑命令）
        if command in ['insert', 'delete', 'append', 'replace']:
            self._notify_command_event(command_str, self.active_file)
            if editor.modified:
                self._notify_file_modified_event(self.active_file)
        
        return result
    
    def undo(self) -> None:
        """撤销当前活动编辑器的上一次操作"""
        editor = self.get_active_editor()
        if not editor:
            raise ValueError("没有活动文件")
        editor.undo()
    
    def redo(self) -> None:
        """重做当前活动编辑器的操作"""
        editor = self.get_active_editor()
        if not editor:
            raise ValueError("没有活动文件")
        editor.redo()
    
    def get_editor_list(self) -> List[Dict[str, Any]]:
        """获取编辑器列表
        
        Returns:
            编辑器信息列表
        """
        result = []
        for file_path, editor in self.editors.items():
            result.append({
                'path': file_path,
                'modified': editor.modified,
                'active': file_path == self.active_file,
                'log_enabled': self.logger.is_log_enabled(file_path)
            })
        return result
    
    def get_state(self) -> Dict[str, Any]:
        """获取工作区状态（用于持久化）
        
        Returns:
            工作区状态字典
        """
        open_files = list(self.editors.keys())
        modified_status = {path: editor.modified 
                          for path, editor in self.editors.items()}
        log_status = self.logger.get_state()
        
        return {
            'open_files': open_files,
            'active_file': self.active_file,
            'modified_status': modified_status,
            'log_status': log_status
        }
    
    def restore_state(self, state: Dict[str, Any]) -> None:
        """恢复工作区状态
        
        Args:
            state: 工作区状态字典
        """
        # 清空当前状态
        self.editors.clear()
        self.active_file = None
        
        # 恢复文件
        for file_path in state.get('open_files', []):
            if os.path.exists(file_path):
                try:
                    self.load_file(file_path)
                except Exception:
                    pass  # 忽略无法加载的文件
        
        # 恢复活动文件
        active_file = state.get('active_file')
        if active_file and active_file in self.editors:
            self.active_file = active_file
        
        # 恢复日志状态
        log_status = state.get('log_status', {})
        self.logger.restore_state(log_status)
    
    def has_unsaved_changes(self) -> bool:
        """检查是否有未保存的修改
        
        Returns:
            是否有未保存的修改
        """
        return any(editor.modified for editor in self.editors.values())
    
    def get_modified_files(self) -> List[str]:
        """获取所有修改过的文件路径
        
        Returns:
            修改过的文件路径列表
        """
        return [path for path, editor in self.editors.items() if editor.modified]
