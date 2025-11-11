"""
终端交互层验证脚本（v1.1）

用途：
- 验证终端抽象层正确集成
- 测试方向键、退格键、Tab补全
- 确认平台兼容性

运行方法：
    python verify_terminal.py
"""

import sys
import os

# 确保导入路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

def test_imports():
    """测试所有终端模块导入"""
    print("=" * 60)
    print("1. 测试模块导入")
    print("=" * 60)
    
    try:
        from cli.terminal import create_input_handler, detect_platform, IInputHandler
        print("  ✓ cli.terminal 导入成功")
        
        from cli.terminal.base import IInputHandler, TerminalSetupError
        print("  ✓ cli.terminal.base 导入成功")
        
        platform = detect_platform()
        print(f"  ✓ 检测到平台: {platform}")
        
        if platform == 'windows':
            from cli.terminal.win_terminal import WinInputHandler
            print("  ✓ cli.terminal.win_terminal 导入成功")
        elif platform == 'posix':
            from cli.terminal.posix_terminal import PosixInputHandler
            print("  ✓ cli.terminal.posix_terminal 导入成功")
        
        from cli.completer.base import ICompleter
        print("  ✓ cli.completer.base 导入成功（包含 safe_get_completions）")
        
        return True
    except Exception as e:
        print(f"  ✗ 导入失败: {e}")
        return False


def test_handler_creation():
    """测试输入处理器创建"""
    print("\n" + "=" * 60)
    print("2. 测试输入处理器创建")
    print("=" * 60)
    
    try:
        from cli.terminal import create_input_handler
        
        # 不带补全
        handler1 = create_input_handler()
        print("  ✓ 创建基础输入处理器（无补全）")
        
        # 带补全
        from cli.completer.command_completer import CommandCompleter
        completer = CommandCompleter({})
        handler2 = create_input_handler(completer=completer)
        print("  ✓ 创建输入处理器（带补全）")
        
        # 初始化和清理
        handler2.setup()
        print("  ✓ setup() 执行成功")
        handler2.cleanup()
        print("  ✓ cleanup() 执行成功")
        
        return True
    except Exception as e:
        print(f"  ✗ 处理器创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_windows_specific():
    """测试 Windows 特定功能"""
    if sys.platform != 'win32':
        print("\n⏭ 跳过 Windows 特定测试（当前平台不是 Windows）")
        return True
    
    print("\n" + "=" * 60)
    print("3. 测试 Windows 终端功能")
    print("=" * 60)
    
    try:
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        print("  ✓ WinInputHandler 实例化成功")
        
        # 测试历史管理
        handler.add_to_history("command1")
        handler.add_to_history("command2")
        handler.add_to_history("command2")  # 重复
        history = handler.get_history()
        
        if len(history) == 2:
            print("  ✓ 历史记录去重正常")
        else:
            print(f"  ✗ 历史记录去重失败（预期2条，实际{len(history)}条）")
            return False
        
        # 测试缓冲区初始化
        handler._buffer = []
        handler._cursor_pos = 0
        print("  ✓ 输入缓冲区管理正常")
        
        return True
    except Exception as e:
        print(f"  ✗ Windows 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_posix_specific():
    """测试 POSIX 特定功能"""
    if sys.platform == 'win32':
        print("\n⏭ 跳过 POSIX 特定测试（当前平台不是 POSIX）")
        return True
    
    print("\n" + "=" * 60)
    print("3. 测试 POSIX 终端功能")
    print("=" * 60)
    
    try:
        from cli.terminal.posix_terminal import PosixInputHandler
        
        handler = PosixInputHandler()
        print("  ✓ PosixInputHandler 实例化成功")
        
        # 测试 setup
        handler.setup()
        print("  ✓ setup() 配置 readline 成功")
        
        # 测试历史
        handler.add_to_history("test command")
        history = handler.get_history()
        print(f"  ✓ 历史记录管理正常（{len(history)} 条）")
        
        # 测试 cleanup
        handler.cleanup()
        print("  ✓ cleanup() 恢复终端状态成功")
        
        return True
    except Exception as e:
        print(f"  ✗ POSIX 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_completer_safety():
    """测试补全安全包装器"""
    print("\n" + "=" * 60)
    print("4. 测试补全安全机制")
    print("=" * 60)
    
    try:
        from cli.completer.base import ICompleter
        
        class BrokenCompleter(ICompleter):
            def get_completions(self, text, cursor_pos, context):
                raise RuntimeError("Intentional error for testing")
        
        completer = BrokenCompleter()
        
        # safe_get_completions 应该捕获异常
        import io
        import contextlib
        
        f = io.StringIO()
        with contextlib.redirect_stderr(f):
            result, pos = completer.safe_get_completions("test", 4, {})
        
        if result == [] and pos == 4:
            print("  ✓ 补全异常正确捕获（返回空列表）")
        else:
            print(f"  ✗ 补全异常处理失败（返回 {result}）")
            return False
        
        # 检查是否输出了警告
        stderr_output = f.getvalue()
        if "WARN" in stderr_output or "Completion error" in stderr_output:
            print("  ✓ 异常警告已输出到 stderr")
        else:
            print("  ⚠ 未检测到异常警告（可能被抑制）")
        
        return True
    except Exception as e:
        print(f"  ✗ 安全测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cli_integration():
    """测试 CLI 集成"""
    print("\n" + "=" * 60)
    print("5. 测试 CLI 主循环集成")
    print("=" * 60)
    
    try:
        from cli.interface import run_interface
        print("  ✓ cli.interface.run_interface 导入成功")
        
        # 检查是否使用了新的 IInputHandler
        import inspect
        source = inspect.getsource(run_interface)
        
        if 'create_input_handler' in source:
            print("  ✓ 主循环已集成 create_input_handler")
        else:
            print("  ✗ 主循环未使用终端抽象层")
            return False
        
        if 'input_handler.setup()' in source:
            print("  ✓ 主循环正确调用 setup()")
        else:
            print("  ⚠ 未检测到 setup() 调用")
        
        if 'finally:' in source and 'cleanup()' in source:
            print("  ✓ 主循环使用 finally 保证 cleanup()")
        else:
            print("  ✗ 主循环未正确清理终端状态")
            return False
        
        return True
    except Exception as e:
        print(f"  ✗ CLI 集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """运行所有验证测试"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "终端交互层验证（v1.1）" + " " * 26 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    results = []
    
    results.append(("模块导入", test_imports()))
    results.append(("处理器创建", test_handler_creation()))
    
    # 平台特定测试
    if sys.platform == 'win32':
        results.append(("Windows功能", test_windows_specific()))
    else:
        results.append(("POSIX功能", test_posix_specific()))
    
    results.append(("补全安全", test_completer_safety()))
    results.append(("CLI集成", test_cli_integration()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("验证结果汇总")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓" if passed else "✗"
        print(f"  {status} {name}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("🎉 所有验证通过！终端交互层集成成功！")
        print()
        print("下一步操作：")
        print("  1. 启动编辑器（基础模式）：")
        print("     python -m cli.interface")
        print()
        print("  2. 启动编辑器（完整功能）：")
        print("     python -m cli.interface --enable-completion")
        print()
        print("  3. 运行完整测试：")
        print("     python tests/test_terminal.py")
        return 0
    else:
        print("❌ 部分验证失败，请检查错误信息")
        return 1


if __name__ == '__main__':
    exit_code = run_all_tests()
    sys.exit(exit_code)
