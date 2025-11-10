"""测试文本编辑器模块

测试覆盖：
  - 基本插入、删除、追加、替换操作
  - 撤销/重做功能
  - 边界条件（空文件、越界操作）
  - 跨行插入
"""

import pytest
from core.text_editor import TextEditor


class TestTextEditor:
    """文本编辑器测试类"""
    
    def test_init_empty_editor(self):
        """测试初始化空编辑器"""
        editor = TextEditor("test.txt")
        assert editor.get_content() == ""
        assert len(editor.lines) == 0
        assert not editor.modified
    
    def test_load_content(self):
        """测试加载内容"""
        editor = TextEditor("test.txt")
        content = "line1\nline2\nline3"
        editor.load_content(content)
        
        assert len(editor.lines) == 3
        assert editor.lines[0] == "line1"
        assert editor.lines[1] == "line2"
        assert editor.lines[2] == "line3"
        assert not editor.modified
    
    def test_insert_empty_file(self):
        """测试空文件插入"""
        editor = TextEditor("test.txt")
        editor.insert(1, 1, "Hello")
        
        assert len(editor.lines) == 1
        assert editor.lines[0] == "Hello"
        assert editor.modified
    
    def test_insert_empty_file_invalid_position(self):
        """测试空文件无效位置插入"""
        editor = TextEditor("test.txt")
        
        with pytest.raises(ValueError, match="行号或列号越界"):
            editor.insert(2, 1, "Hello")
        
        with pytest.raises(ValueError, match="行号或列号越界"):
            editor.insert(1, 2, "Hello")
    
    def test_insert_single_line(self):
        """测试单行插入"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello World")
        editor.insert(1, 7, "Beautiful ")
        
        assert editor.lines[0] == "Hello Beautiful World"
    
    def test_insert_multiline(self):
        """测试跨行插入"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello World")
        editor.insert(1, 7, "Beautiful\nNew ")
        
        assert len(editor.lines) == 2
        assert editor.lines[0] == "Hello Beautiful"
        assert editor.lines[1] == "New World"
    
    def test_delete_basic(self):
        """测试基本删除"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello World")
        # 从第7列开始删除5个字符 "World"
        editor.delete(1, 7, 5)
        
        assert editor.lines[0] == "Hello "
    
    def test_delete_exceed_line_end(self):
        """测试删除超出行尾"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello")
        
        with pytest.raises(ValueError, match="删除长度超出行尾"):
            editor.delete(1, 3, 10)
    
    def test_append_single_line(self):
        """测试追加单行"""
        editor = TextEditor("test.txt")
        editor.load_content("Line1")
        editor.append("Line2")
        
        assert len(editor.lines) == 2
        assert editor.lines[1] == "Line2"
    
    def test_append_multiline(self):
        """测试追加多行"""
        editor = TextEditor("test.txt")
        editor.load_content("Line1")
        editor.append("Line2\nLine3")
        
        assert len(editor.lines) == 3
        assert editor.lines[1] == "Line2"
        assert editor.lines[2] == "Line3"
    
    def test_replace_basic(self):
        """测试基本替换"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello World")
        editor.replace(1, 1, 5, "Hi")
        
        assert editor.lines[0] == "Hi World"
    
    def test_show_all(self):
        """测试显示所有内容"""
        editor = TextEditor("test.txt")
        editor.load_content("Line1\nLine2\nLine3")
        result = editor.show()
        
        expected = "1: Line1\n2: Line2\n3: Line3"
        assert result == expected
    
    def test_show_range(self):
        """测试显示指定范围"""
        editor = TextEditor("test.txt")
        editor.load_content("Line1\nLine2\nLine3\nLine4")
        result = editor.show(2, 3)
        
        expected = "2: Line2\n3: Line3"
        assert result == expected
    
    def test_undo_insert(self):
        """测试撤销插入"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello")
        editor.insert(1, 6, " World")
        editor.undo()
        
        assert editor.get_content() == "Hello"
    
    def test_undo_delete(self):
        """测试撤销删除"""
        editor = TextEditor("test.txt")
        editor.load_content("Hello World")
        # 从第7列开始删除5个字符 "World"
        editor.delete(1, 7, 5)
        editor.undo()
        
        assert editor.get_content() == "Hello World"
    
    def test_undo_redo_cycle(self):
        """测试撤销重做循环"""
        editor = TextEditor("test.txt")
        editor.load_content("")
        editor.insert(1, 1, "Hello")
        
        assert editor.get_content() == "Hello"
        
        editor.undo()
        assert editor.get_content() == ""
        
        editor.redo()
        assert editor.get_content() == "Hello"
    
    def test_multiple_undo(self):
        """测试多次撤销"""
        editor = TextEditor("test.txt")
        editor.load_content("")
        editor.insert(1, 1, "A")
        editor.append("B")
        editor.append("C")
        
        assert editor.get_content() == "A\nB\nC"
        
        editor.undo()
        assert editor.get_content() == "A\nB"
        
        editor.undo()
        assert editor.get_content() == "A"
        
        editor.undo()
        assert editor.get_content() == ""
    
    def test_undo_without_history(self):
        """测试无历史记录时撤销"""
        editor = TextEditor("test.txt")
        
        with pytest.raises(ValueError, match="没有可撤销的操作"):
            editor.undo()
    
    def test_redo_without_history(self):
        """测试无历史记录时重做"""
        editor = TextEditor("test.txt")
        
        with pytest.raises(ValueError, match="没有可重做的操作"):
            editor.redo()
    
    def test_new_command_clears_redo_stack(self):
        """测试新命令清空重做栈"""
        editor = TextEditor("test.txt")
        editor.load_content("")
        editor.insert(1, 1, "A")
        editor.insert(1, 2, "B")
        editor.undo()
        
        # 此时可以重做
        assert editor.can_redo()
        
        # 执行新命令
        editor.insert(1, 2, "C")
        
        # 重做栈应该被清空
        assert not editor.can_redo()
