"""状态备忘录模块

职责：
  - 备忘录模式实现
  - 工作区状态的保存和恢复
  - 序列化/反序列化处理
  
扩展点：
  - 序列化方法预留 editor_type 字段（区分 Text/XML）
"""

import os
import pickle
from typing import Dict, Any, Optional


class WorkspaceMemento:
    """工作区备忘录类
    
    保存工作区状态快照，支持序列化和反序列化。
    不包含 undo 历史。
    """
    
    def __init__(self, state: Dict[str, Any]):
        """初始化备忘录
        
        Args:
            state: 工作区状态字典，包含：
                - open_files: 打开的文件列表
                - active_file: 活动文件路径
                - modified_status: 文件修改状态
                - log_status: 日志启用状态
        """
        self._state = state.copy()
        self._version = "1.0"  # 版本号，用于未来兼容性
    
    def get_state(self) -> Dict[str, Any]:
        """获取状态
        
        Returns:
            状态字典
        """
        return self._state.copy()
    
    def restore(self, workspace: 'Workspace') -> None:
        """恢复工作区状态
        
        Args:
            workspace: 工作区实例
        """
        workspace.restore_state(self._state)
    
    @staticmethod
    def save_to_file(memento: 'WorkspaceMemento', 
                     file_path: Optional[str] = None) -> None:
        """保存备忘录到文件
        
        Args:
            memento: 备忘录实例
            file_path: 文件路径（默认为 ~/.text_editor_state.pkl）
        """
        if file_path is None:
            file_path = os.path.expanduser("~/.text_editor_state.pkl")
        
        try:
            # 确保目录存在
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # 序列化并保存
            with open(file_path, 'wb') as f:
                pickle.dump(memento, f)
        except Exception as e:
            print(f"[WARN] 保存工作区状态失败: {e}")
    
    @staticmethod
    def load_from_file(file_path: Optional[str] = None) -> Optional['WorkspaceMemento']:
        """从文件加载备忘录
        
        Args:
            file_path: 文件路径（默认为 ~/.text_editor_state.pkl）
            
        Returns:
            备忘录实例，如果加载失败则返回 None
        """
        if file_path is None:
            file_path = os.path.expanduser("~/.text_editor_state.pkl")
        
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'rb') as f:
                memento = pickle.load(f)
                return memento
        except Exception as e:
            print(f"[WARN] 加载工作区状态失败: {e}")
            return None
    
    @staticmethod
    def create_from_workspace(workspace: 'Workspace') -> 'WorkspaceMemento':
        """从工作区创建备忘录
        
        Args:
            workspace: 工作区实例
            
        Returns:
            备忘录实例
        """
        state = workspace.get_state()
        return WorkspaceMemento(state)


def save_workspace_state(workspace: 'Workspace', 
                        file_path: Optional[str] = None) -> None:
    """保存工作区状态（便捷函数）
    
    Args:
        workspace: 工作区实例
        file_path: 文件路径（默认为 ~/.text_editor_state.pkl）
    """
    memento = WorkspaceMemento.create_from_workspace(workspace)
    WorkspaceMemento.save_to_file(memento, file_path)


def load_workspace_state(workspace: 'Workspace', 
                        file_path: Optional[str] = None) -> bool:
    """加载工作区状态（便捷函数）
    
    Args:
        workspace: 工作区实例
        file_path: 文件路径（默认为 ~/.text_editor_state.pkl）
        
    Returns:
        是否成功加载
    """
    memento = WorkspaceMemento.load_from_file(file_path)
    if memento:
        memento.restore(workspace)
        return True
    return False
