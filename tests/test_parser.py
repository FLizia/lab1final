"""测试命令解析器模块

测试覆盖：
  - 命令解析（带空格参数）
  - 位置参数解析
  - 命令分发
"""

import pytest
import os
import tempfile
from core.workspace import Workspace
from cli.parser import CommandParser


class TestCommandParser:
    """命令解析器测试类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        self.workspace = Workspace()
        self.parser = CommandParser(self.workspace)
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_parse_simple_command(self):
        """测试解析简单命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        result = self.parser.parse_and_execute(f'init-buffer "{file_path}"')
        
        assert "已初始化缓冲区" in result
        assert file_path in self.workspace.editors
    
    def test_parse_command_with_spaces(self):
        """测试解析带空格的参数"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        result = self.parser.parse_and_execute('append "hello world"')
        assert "已追加" in result
        
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == "hello world"
    
    def test_parse_position_argument(self):
        """测试解析位置参数"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        result = self.parser.parse_and_execute('insert 1:1 "Hello"')
        assert "已插入" in result
        
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == "Hello"
    
    def test_parse_invalid_position(self):
        """测试解析无效位置"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        
        result = self.parser.parse_and_execute('insert abc "Hello"')
        assert "错误" in result
    
    def test_parse_unknown_command(self):
        """测试未知命令"""
        result = self.parser.parse_and_execute('unknown_command arg1 arg2')
        assert "未知命令" in result
    
    def test_parse_show_command(self):
        """测试 show 命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        self.workspace.execute_command("append Line1", "append", "Line1")
        self.workspace.execute_command("append Line2", "append", "Line2")
        
        result = self.parser.parse_and_execute('show')
        assert "1: Line1" in result
        assert "2: Line2" in result
    
    def test_parse_show_with_range(self):
        """测试带范围的 show 命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        self.workspace.execute_command("append Line1", "append", "Line1")
        self.workspace.execute_command("append Line2", "append", "Line2")
        self.workspace.execute_command("append Line3", "append", "Line3")
        
        result = self.parser.parse_and_execute('show 1 2')
        assert "1: Line1" in result
        assert "2: Line2" in result
        assert "3: Line3" not in result
    
    def test_parse_undo_command(self):
        """测试 undo 命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        result = self.parser.parse_and_execute('undo')
        assert "已撤销" in result
        
        editor = self.workspace.get_active_editor()
        assert editor.get_content() == ""
    
    def test_parse_save_command(self):
        """测试 save 命令"""
        file_path = os.path.join(self.temp_dir, "test.txt")
        self.workspace.init_buffer(file_path)
        self.workspace.execute_command("insert 1:1 Hello", "insert", 1, 1, "Hello")
        
        result = self.parser.parse_and_execute('save')
        assert "已保存" in result
        
        # 验证文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        assert content == "Hello"
    
    def test_parse_editor_list_command(self):
        """测试 editor-list 命令"""
        file1 = os.path.join(self.temp_dir, "test1.txt")
        file2 = os.path.join(self.temp_dir, "test2.txt")
        
        self.workspace.init_buffer(file1)
        self.workspace.init_buffer(file2)
        
        result = self.parser.parse_and_execute('editor-list')
        assert file1 in result
        assert file2 in result
