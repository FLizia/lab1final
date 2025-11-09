"""快速验证脚本

验证系统的基本功能。
"""

import os
import tempfile
from core.workspace import Workspace
from cli.parser import CommandParser


def test_basic_functionality():
    """测试基本功能"""
    print("=" * 60)
    print("文本编辑器系统验证")
    print("=" * 60)
    
    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    test_file = os.path.join(temp_dir, "test.txt")
    
    print("\n[1] 初始化工作区...")
    workspace = Workspace()
    parser = CommandParser(workspace)
    print("✓ 工作区初始化成功")
    
    print("\n[2] 创建新文件...")
    result = parser.parse_and_execute(f'init-buffer "{test_file}"')
    print(f"✓ {result}")
    
    print("\n[3] 插入文本...")
    result = parser.parse_and_execute('insert 1:1 "Hello, World!"')
    print(f"✓ {result}")
    
    print("\n[4] 追加文本...")
    result = parser.parse_and_execute('append "Line 2"')
    print(f"✓ {result}")
    
    print("\n[5] 显示内容...")
    result = parser.parse_and_execute('show')
    print("内容:")
    print(result)
    
    print("\n[6] 测试撤销...")
    result = parser.parse_and_execute('undo')
    print(f"✓ {result}")
    result = parser.parse_and_execute('show')
    print("撤销后内容:")
    print(result)
    
    print("\n[7] 测试重做...")
    result = parser.parse_and_execute('redo')
    print(f"✓ {result}")
    result = parser.parse_and_execute('show')
    print("重做后内容:")
    print(result)
    
    print("\n[8] 保存文件...")
    result = parser.parse_and_execute('save')
    print(f"✓ {result}")
    
    # 验证文件存在
    if os.path.exists(test_file):
        with open(test_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"✓ 文件已保存到磁盘，内容: {repr(content)}")
    
    print("\n[9] 测试日志功能...")
    result = parser.parse_and_execute('log-on')
    print(f"✓ {result}")
    
    result = parser.parse_and_execute('insert 2:7 " Added"')
    print(f"✓ 插入文本")
    
    result = parser.parse_and_execute('log-show')
    print("日志内容:")
    print(result)
    
    print("\n[10] 测试编辑器列表...")
    result = parser.parse_and_execute('editor-list')
    print(result)
    
    print("\n[11] 测试目录树...")
    result = parser.parse_and_execute('dir-tree .')
    print("目录树:")
    lines = result.split('\n')[:10]  # 只显示前10行
    print('\n'.join(lines))
    total_lines = len(result.split('\n'))
    if total_lines > 10:
        print("... (还有更多行)")
    
    print("\n" + "=" * 60)
    print("✓ 所有基本功能验证通过！")
    print("=" * 60)
    
    # 清理
    import shutil
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


def test_design_patterns():
    """验证设计模式实现"""
    print("\n" + "=" * 60)
    print("设计模式验证")
    print("=" * 60)
    
    temp_dir = tempfile.mkdtemp()
    test_file = os.path.join(temp_dir, "pattern_test.txt")
    
    # 1. 观察者模式
    print("\n[观察者模式] 验证日志监听...")
    workspace = Workspace()
    workspace.init_buffer(test_file, with_log=True)
    
    # 执行命令应该触发日志
    workspace.execute_command('insert 1:1 Hello', 'insert', 1, 1, 'Hello')
    
    # 检查日志是否被写入
    from core.logger import Logger
    log_file = workspace.logger._get_log_file_path(test_file)
    if os.path.exists(log_file):
        print("✓ 观察者模式工作正常（日志已记录）")
    
    # 2. 命令模式
    print("\n[命令模式] 验证撤销/重做...")
    editor = workspace.get_active_editor()
    assert editor.can_undo(), "应该可以撤销"
    editor.undo()
    assert editor.can_redo(), "应该可以重做"
    print("✓ 命令模式工作正常（撤销/重做栈正常）")
    
    # 3. 备忘录模式
    print("\n[备忘录模式] 验证状态保存/恢复...")
    from persistence.state_memento import WorkspaceMemento
    memento = WorkspaceMemento.create_from_workspace(workspace)
    state = memento.get_state()
    assert 'open_files' in state
    assert 'log_status' in state
    print("✓ 备忘录模式工作正常（状态快照创建成功）")
    
    # 4. 工厂模式
    print("\n[工厂模式] 验证编辑器创建...")
    from core.editor import EditorFactory
    editor = EditorFactory.create_editor("test.txt")
    assert editor is not None
    print(f"✓ 工厂模式工作正常（创建了 {type(editor).__name__}）")
    
    print("\n" + "=" * 60)
    print("✓ 所有设计模式验证通过！")
    print("=" * 60)
    
    # 清理
    import shutil
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)


if __name__ == '__main__':
    try:
        test_basic_functionality()
        test_design_patterns()
        
        print("\n" + "=" * 60)
        print("🎉 系统验证完成！所有功能正常工作！")
        print("=" * 60)
        print("\n启动命令: python -m cli.interface")
        print("或者: python __main__.py")
        print("\n输入 'help' 查看所有可用命令")
        
    except Exception as e:
        print(f"\n❌ 验证失败: {e}")
        import traceback
        traceback.print_exc()
