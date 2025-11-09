"""日志文件处理器模块

职责：
  - 日志文件的读写操作
  - 日志格式化
"""

import os
from datetime import datetime
from typing import List, Optional


class LogHandler:
    """日志文件处理器
    
    负责日志文件的底层读写操作。
    """
    
    @staticmethod
    def get_log_file_path(file_path: str) -> str:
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
    
    @staticmethod
    def write_log(file_path: str, content: str, append: bool = True) -> bool:
        """写入日志
        
        Args:
            file_path: 日志文件路径
            content: 日志内容
            append: 是否追加模式
            
        Returns:
            是否成功写入
        """
        try:
            mode = 'a' if append else 'w'
            with open(file_path, mode, encoding='utf-8') as f:
                f.write(content)
                if not content.endswith('\n'):
                    f.write('\n')
            return True
        except Exception as e:
            print(f"[WARN] 写入日志失败: {e}")
            return False
    
    @staticmethod
    def read_log(file_path: str) -> Optional[str]:
        """读取日志
        
        Args:
            file_path: 日志文件路径
            
        Returns:
            日志内容，如果读取失败则返回 None
        """
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"[WARN] 读取日志失败: {e}")
            return None
    
    @staticmethod
    def format_log_entry(timestamp: datetime, command: str) -> str:
        """格式化日志条目
        
        Args:
            timestamp: 时间戳
            command: 命令字符串
            
        Returns:
            格式化的日志条目
        """
        timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        return f"{timestamp_str} {command}"
    
    @staticmethod
    def format_session_start(timestamp: datetime) -> str:
        """格式化会话开始标记
        
        Args:
            timestamp: 时间戳
            
        Returns:
            会话开始标记字符串
        """
        timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        return f"session start at {timestamp_str}"
    
    @staticmethod
    def parse_log_entries(content: str) -> List[dict]:
        """解析日志内容
        
        Args:
            content: 日志内容字符串
            
        Returns:
            日志条目列表，每个条目包含 timestamp 和 command
        """
        entries = []
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            # 尝试解析时间戳
            parts = line.split(' ', 2)
            if len(parts) >= 3:
                try:
                    timestamp_str = f"{parts[0]} {parts[1]}"
                    timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                    command = parts[2] if len(parts) > 2 else ""
                    entries.append({
                        'timestamp': timestamp,
                        'command': command
                    })
                except ValueError:
                    # 无法解析的行，作为普通文本处理
                    entries.append({
                        'timestamp': None,
                        'command': line
                    })
            else:
                entries.append({
                    'timestamp': None,
                    'command': line
                })
        
        return entries
