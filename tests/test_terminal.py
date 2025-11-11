"""
终端交互测试用例

测试范围：
1. 方向键导航历史命令
2. 退格键保护提示符
3. 超长提示符处理
4. Tab补全集成
5. 历史记录去重

测试策略：
- 使用 mock 模拟按键输入
- 验证输出缓冲区状态
- 检查异常边界情况
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestTerminalBase(unittest.TestCase):
    """终端抽象接口测试"""
    
    def test_platform_detection(self):
        """测试平台检测"""
        from cli.terminal import detect_platform
        
        # 应该返回 'posix', 'windows', 或 'unknown'
        platform = detect_platform()
        self.assertIn(platform, ['posix', 'windows', 'unknown'])
    
    def test_create_handler_without_completer(self):
        """测试创建不带补全的输入处理器"""
        from cli.terminal import create_input_handler
        
        try:
            handler = create_input_handler()
            self.assertIsNotNone(handler)
        except Exception as e:
            self.fail(f"创建输入处理器失败: {e}")


class TestWindowsTerminal(unittest.TestCase):
    """Windows 终端处理器测试"""
    
    @unittest.skipUnless(sys.platform == 'win32', "Windows only test")
    def test_backspace_protection(self):
        """测试退格键不破坏提示符"""
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        
        # 模拟输入: "abc" + 3次退格 + 回车
        with patch('msvcrt.getwch') as mock_getch:
            mock_getch.side_effect = [
                'a', 'b', 'c',              # 输入 abc
                '\x08', '\x08', '\x08',     # 3次退格
                '\r'                        # 回车
            ]
            
            with patch('sys.stdout', new=StringIO()) as fake_out:
                result = handler.read_line("prompt> ")
                
                # 应该返回空字符串（所有字符被删除）
                self.assertEqual(result, "")
                
                # 检查输出中提示符出现（表示提示符被保护）
                output = fake_out.getvalue()
                self.assertIn("prompt>", output)
    
    @unittest.skipUnless(sys.platform == 'win32', "Windows only test")
    def test_arrow_key_history(self):
        """测试方向键导航历史"""
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        
        # 预填充历史
        handler.add_to_history("command1")
        handler.add_to_history("command2")
        
        # 模拟: 上箭头 + 回车
        with patch('msvcrt.getwch') as mock_getch:
            mock_getch.side_effect = [
                '\xe0', 'H',  # 上箭头（扩展键序列）
                '\r'          # 回车
            ]
            
            with patch('sys.stdout', new=StringIO()):
                result = handler.read_line("> ")
                
                # 应该返回最后一条历史命令
                self.assertEqual(result, "command2")
    
    @unittest.skipUnless(sys.platform == 'win32', "Windows only test")
    def test_long_prompt(self):
        """测试超长提示符处理"""
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        
        # 100字符的超长文件名
        long_prompt = "[" + "x" * 100 + "]> "
        
        # 模拟: 输入 "test" + 回车
        with patch('msvcrt.getwch') as mock_getch:
            mock_getch.side_effect = list("test") + ['\r']
            
            with patch('sys.stdout', new=StringIO()):
                result = handler.read_line(long_prompt)
                
                self.assertEqual(result, "test")


class TestPosixTerminal(unittest.TestCase):
    """POSIX 终端处理器测试"""
    
    @unittest.skipUnless(sys.platform != 'win32', "POSIX only test")
    def test_readline_integration(self):
        """测试 readline 集成"""
        try:
            from cli.terminal.posix_terminal import PosixInputHandler
            
            handler = PosixInputHandler()
            handler.setup()
            
            # 验证 readline 配置
            import readline
            completer = readline.get_completer()
            self.assertIsNotNone(completer)
            
            handler.cleanup()
        except ImportError:
            self.skipTest("readline not available")
    
    @unittest.skipUnless(sys.platform != 'win32', "POSIX only test")
    def test_history_persistence(self):
        """测试历史记录持久化"""
        import tempfile
        import os
        
        try:
            from cli.terminal.posix_terminal import PosixInputHandler
            
            # 使用临时文件
            with tempfile.NamedTemporaryFile(delete=False) as f:
                history_file = f.name
            
            try:
                handler = PosixInputHandler(history_file=history_file)
                handler.setup()
                
                # 添加历史
                handler.add_to_history("test command 1")
                handler.add_to_history("test command 2")
                
                # 清理（保存历史）
                handler.cleanup()
                
                # 验证文件存在
                self.assertTrue(os.path.exists(history_file))
            finally:
                # 清理临时文件
                if os.path.exists(history_file):
                    os.remove(history_file)
        except ImportError:
            self.skipTest("readline not available")


class TestCompleterSafety(unittest.TestCase):
    """补全安全性测试"""
    
    def test_safe_completer_wrapper(self):
        """测试补全异常包装器"""
        from cli.completer.base import ICompleter
        
        class BrokenCompleter(ICompleter):
            def get_completions(self, text, cursor_pos, context):
                raise RuntimeError("Intentional error")
        
        completer = BrokenCompleter()
        
        # safe_get_completions 应该捕获异常
        with patch('sys.stderr', new=StringIO()):
            result, pos = completer.safe_get_completions("test", 4, {})
            
            # 应该返回空列表（不抛出异常）
            self.assertEqual(result, [])
            self.assertEqual(pos, 4)


class TestRegressionCases(unittest.TestCase):
    """回归测试用例"""
    
    def test_long_prompt_backspace_regression(self):
        """
        回归测试：超长提示符下退格键行为
        
        Bug: 早期实现中，超长提示符 + 退格键会导致光标位置错乱
        Fix: 使用 \r + 全行重绘 + \x1b[K 清除残留
        """
        if sys.platform != 'win32':
            self.skipTest("Windows specific regression test")
        
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        prompt = "[" + "x" * 100 + "]> "
        
        # 模拟: "abc" + 2次退格 + 回车
        with patch('msvcrt.getwch') as mock_getch:
            mock_getch.side_effect = ['a', 'b', 'c', '\x08', '\x08', '\r']
            
            with patch('sys.stdout', new=StringIO()) as fake_out:
                result = handler.read_line(prompt)
                
                # 应该保留 'a'
                self.assertEqual(result, "a")
                
                # 验证输出包含清除序列（\x1b[K）
                output = fake_out.getvalue()
                self.assertIn('\x1b[K', output, "Missing erase-to-end-of-line sequence")
    
    def test_consecutive_duplicate_history(self):
        """
        回归测试：连续相同命令不重复添加到历史
        
        Bug: 重复执行同一命令导致历史记录膨胀
        Fix: add_to_history 检查最后一条命令去重
        """
        from cli.terminal.win_terminal import WinInputHandler
        
        handler = WinInputHandler()
        
        # 连续添加3次相同命令
        handler.add_to_history("same command")
        handler.add_to_history("same command")
        handler.add_to_history("same command")
        
        history = handler.get_history()
        
        # 历史中应该只有1条记录
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0], "same command")
    
    def test_tab_with_empty_buffer(self):
        """
        回归测试：空缓冲区按Tab不崩溃
        
        Bug: 补全器假设 text 非空导致索引越界
        Fix: 补全器检查 text 长度
        """
        from cli.completer.command_completer import CommandCompleter
        
        # 空注册表
        registry = {}
        completer = CommandCompleter(registry)
        
        # 空输入按Tab
        completions, start = completer.safe_get_completions("", 0, {})
        
        # 应该返回空列表（不崩溃）
        self.assertEqual(completions, [])


def run_terminal_tests():
    """运行所有终端测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 加载所有测试类
    suite.addTests(loader.loadTestsFromTestCase(TestTerminalBase))
    suite.addTests(loader.loadTestsFromTestCase(TestWindowsTerminal))
    suite.addTests(loader.loadTestsFromTestCase(TestPosixTerminal))
    suite.addTests(loader.loadTestsFromTestCase(TestCompleterSafety))
    suite.addTests(loader.loadTestsFromTestCase(TestRegressionCases))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_terminal_tests()
    sys.exit(0 if success else 1)
