"""日志模块

职责：
  - 观察者模式实现（监听工作区事件）
  - 日志文件管理（.filename.log）
  - 会话管理（记录会话开始时间）
  
扩展点：
  - LogStrategy 抽象类：支持不同的日志格式（Lab2 扩展用）
"""

import os
from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class CommandEvent:
    """命令事件数据类"""
    command_str: str     # 完整的命令字符串
    file_path: str       # 命令作用的文件路径
    timestamp: datetime  # 事件时间戳


@dataclass
class FileModifiedEvent:
    """文件修改事件数据类"""
    file_path: str       # 被修改的文件路径


class Logger:
    """日志模块（观察者模式）
    
    监听工作区的命令事件和文件修改事件，并写入日志文件。
    """
    
    def __init__(self):
        """初始化日志模块"""
        self.log_enabled_per_file: Dict[str, bool] = {}
        self.session_start_time = datetime.now()
    
    def on_command_event(self, event: CommandEvent) -> None:
        """处理命令事件
        
        Args:
            event: 命令事件对象
        """
        if self.log_enabled_per_file.get(event.file_path, False):
            self._write_log(event.file_path, event.command_str, event.timestamp)
    
    def on_file_modified_event(self, event: FileModifiedEvent) -> None:
        """处理文件修改事件
        
        Args:
            event: 文件修改事件对象
        """
        # 可用于记录文件修改统计信息
        pass
    
    def log_on(self, file_path: str) -> None:
        """启用文件的日志记录
        
        Args:
            file_path: 文件路径
            
        注意：
            仅设置开关，不修改文件内容
        """
        self.log_enabled_per_file[file_path] = True
        
        # 如果日志文件不存在，创建并写入会话开始标记
        log_file = self._get_log_file_path(file_path)
        if not os.path.exists(log_file):
            self._write_session_start(file_path)
    
    def log_off(self, file_path: str) -> None:
        """禁用文件的日志记录
        
        Args:
            file_path: 文件路径
        """
        self.log_enabled_per_file[file_path] = False
    
    def is_log_enabled(self, file_path: str) -> bool:
        """检查文件是否启用日志
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否启用日志
        """
        return self.log_enabled_per_file.get(file_path, False)
    
    def log_show(self, file_path: str) -> str:
        """读取并返回日志内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            日志内容字符串
        """
        log_file = self._get_log_file_path(file_path)
        
        if not os.path.exists(log_file):
            return f"日志文件不存在: {log_file}"
        
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"读取日志文件失败: {e}"
    
    def _get_log_file_path(self, file_path: str) -> str:
        """获取日志文件路径
        
        Args:
            file_path: 原始文件路径
            
        Returns:
            日志文件路径（.filename.log）
        """
        directory = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        log_filename = f".{filename}.log"
        return os.path.join(directory, log_filename)
    
    def _write_session_start(self, file_path: str) -> None:
        """写入会话开始标记
        
        Args:
            file_path: 文件路径
        """
        log_file = self._get_log_file_path(file_path)
        timestamp_str = self.session_start_time.strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"session start at {timestamp_str}\n")
        except Exception as e:
            print(f"[WARN] Log write failed: {e}")
    
    def _write_log(self, file_path: str, command_str: str, 
                   timestamp: datetime) -> None:
        """写入日志条目
        
        Args:
            file_path: 文件路径
            command_str: 命令字符串
            timestamp: 时间戳
        """
        log_file = self._get_log_file_path(file_path)
        timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp_str} {command_str}\n"
        
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"[WARN] Log write failed: {e}")
    
    def get_state(self) -> Dict[str, bool]:
        """获取日志状态
        
        Returns:
            文件路径 -> 日志开关状态的字典
        """
        return self.log_enabled_per_file.copy()
    
    def restore_state(self, state: Dict[str, bool]) -> None:
        """恢复日志状态
        
        Args:
            state: 日志状态字典
        """
        self.log_enabled_per_file = state.copy()
