"""测试工作区模块

测试覆盖：
  - 文件加载和保存
  - 编辑器管理
  - 事件发布
  - 状态持久化
"""

import pytest
import os
import tempfile
from core.workspace import Workspace


class TestWorkspace:
    """工作区测试类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        self.workspace = Workspace()
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        # 清理临时文件
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_init_workspace(self):
        """测试初始化工作区"""
        assert len(self.workspace.editors) == 0
        assert self.workspace.active_file is None
    
    def test_init_buffer(self):
        """测试初始化缓冲区"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        assert file_path in self.workspace.editors
        assert self.workspace.active_file == file_path
    
    def test_init_buffer_with_log(self):
        """测试带日志的初始化缓冲区"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path, with_log=True)
        
        assert self.workspace.logger.is_log_enabled(file_path)
    
    def test_load_file(self):
        """测试加载文件"""
        # 创建测试文件
        file_path = os.path.join(self.temp_dir, "test.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("Test content")
        
        self.workspace.load_file(file_path)
        
        assert file_path in self.workspace.editors
        assert self.workspace.active_file == file_path
        
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == "Test content"
    
    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        file_path = os.path.join(self.temp_dir, "nonexistent.txt")
        
        with pytest.raises(FileNotFoundError):
            self.workspace.load_file(file_path)
    
    def test_save_file(self):
        """测试保存文件"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        # 修改内容
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        # 保存
        self.workspace.save_file()
        
        # 验证文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert content == "Hello"
    
    def test_close_file(self):
        """测试关闭文件"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        assert self.workspace.close_file()
        assert file_path not in self.workspace.editors
        assert self.workspace.active_file is None
    
    def test_switch_file(self):
        """测试切换文件"""
        file1 = os.path.join(self.temp_dir, "test1.txt")
        file2 = os.path.join(self.temp_dir, "test2.txt")
        
        self.workspace.init_buffer(file1)
        self.workspace.init_buffer(file2)
        
        assert self.workspace.active_file == file2
        
        self.workspace.switch_file(file1)
        assert self.workspace.active_file == file1
    
    def test_execute_command(self):
        """测试执行命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == "Hello"
    
    def test_undo_redo(self):
        """测试撤销和重做"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == "Hello"
        
        self.workspace.undo()
        assert editor.get_content() == ""
        
        self.workspace.redo()
        assert editor.get_content() == "Hello"
    
    def test_get_editor_list(self):
        """测试获取编辑器列表"""
        file1 = os.path.join(self.temp_dir, "test1.txt")
        file2 = os.path.join(self.temp_dir, "test2.txt")
        
        self.workspace.init_buffer(file1)
        self.workspace.init_buffer(file2)
        
        editor_list = self.workspace.get_editor_list()
        
        assert len(editor_list) == 2
        assert any(info['path'] == file1 for info in editor_list)
        assert any(info['path'] == file2 for info in editor_list)
    
    def test_has_unsaved_changes(self):
        """测试检查未保存的修改"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        assert not self.workspace.has_unsaved_changes()
        
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        assert self.workspace.has_unsaved_changes()
    
    def test_get_state(self):
        """测试获取状态"""
        file1 = os.path.join(self.temp_dir, "test1.txt")
        file2 = os.path.join(self.temp_dir, "test2.txt")
        
        self.workspace.init_buffer(file1)
        self.workspace.init_buffer(file2, with_log=True)
        
        state = self.workspace.get_state()
        
        assert 'open_files' in state
        assert 'active_file' in state
        assert 'log_status' in state
        assert len(state['open_files']) == 2
        assert state['log_status'][file2] == True
    
    def test_restore_state(self):
        """测试恢复状态"""
        # 创建测试文件
        file1 = os.path.join(self.temp_dir, "test1.txt")
        with open(file1, 'w', encoding='utf-8') as f:
            f.write("Content1")
        
        # 创建状态
        state = {
            'open_files': [file1],
            'active_file': file1,
            'modified_status': {},
            'log_status': {}
        }
        
        # 恢复状态
        self.workspace.restore_state(state)
        
        assert file1 in self.workspace.editors
        assert self.workspace.active_file == file1
