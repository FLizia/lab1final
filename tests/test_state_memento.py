"""测试状态备忘录模块

测试覆盖：
  - 备忘录创建和恢复
  - 序列化和反序列化
  - 状态保存和加载
"""

import pytest
import os
import tempfile
from core.workspace import Workspace
from persistence.state_memento import (
    WorkspaceMemento, 
    save_workspace_state, 
    load_workspace_state
)


class TestStateMemento:
    """状态备忘录测试类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        self.workspace = Workspace()
        self.temp_dir = tempfile.mkdtemp()
        self.state_file = os.path.join(self.temp_dir, "test_state.pkl")
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_create_memento(self):
        """测试创建备忘录"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        memento = WorkspaceMemento.create_from_workspace(self.workspace)
        state = memento.get_state()
        
        assert 'open_files' in state
        assert file_path in state['open_files']
    
    def test_restore_memento(self):
        """测试恢复备忘录"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("Test content")
        
        # 创建原始状态
        self.workspace.load_file(file_path)
        memento = WorkspaceMemento.create_from_workspace(self.workspace)
        
        # 创建新工作区
        new_workspace = Workspace()
        memento.restore(new_workspace)
        
        assert file_path in new_workspace.editors
    
    def test_save_and_load_state(self):
        """测试保存和加载状态"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("Test content")
        
        # 创建并保存状态
        self.workspace.load_file(file_path)
        save_workspace_state(self.workspace, self.state_file)
        
        # 创建新工作区并加载状态
        new_workspace = Workspace()
        result = load_workspace_state(new_workspace, self.state_file)
        
        assert result is True
        assert file_path in new_workspace.editors
    
    def test_load_nonexistent_state(self):
        """测试加载不存在的状态文件"""
        result = load_workspace_state(self.workspace, "nonexistent.pkl")
        assert result is False
    
    def test_memento_with_log_status(self):
        """测试备忘录包含日志状态"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path, with_log=True)
        
        memento = WorkspaceMemento.create_from_workspace(self.workspace)
        state = memento.get_state()
        
        assert 'log_status' in state
        assert state['log_status'].get(file_path) == True
    
    def test_memento_preserves_modified_status(self):
        """测试备忘录保留修改状态"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        memento = WorkspaceMemento.create_from_workspace(self.workspace)
        state = memento.get_state()
        
        assert 'modified_status' in state
