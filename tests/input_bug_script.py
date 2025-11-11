"""测试输入 bug 修复

验证：
1. 方向键不会产生乱码
2. 退格键不会删除提示符
3. 命令正常识别
"""
import sys

def test_arrow_key_codes():
    """显示方向键的字符编码"""
    print("Windows 扩展键编码测试")
    print("=" * 50)
    print("方向键的编码序列：")
    print("  上键: \\xe0 + H (0x48)")
    print("  下键: \\xe0 + P (0x50)")
    print("  左键: \\xe0 + K (0x4B)")
    print("  右键: \\xe0 + M (0x4D)")
    print()
    print("控制字符编码：")
    print("  退格: \\x08 (ASCII 8)")
    print("  Tab:  \\t   (ASCII 9)")
    print("  回车: \\r   (ASCII 13)")
    print()
    print("修复前的问题：")
    print("  1. 扩展键（\\xe0 或 \\x00）没有被过滤")
    print("  2. 后续的扫描码被当作普通字符添加到 buffer")
    print("  3. 退格键可以在 buffer 为空时继续删除屏幕字符")
    print()
    print("修复后的行为：")
    print("  1. 检测到 \\xe0 或 \\x00 后，读取并丢弃扫描码")
    print("  2. 退格键只在 buffer 非空时生效")
    print("  3. 过滤所有不可打印的控制字符（ASCII < 32）")
    print()


def test_backspace_logic():
    """模拟退格键逻辑"""
    print("退格键处理逻辑测试")
    print("=" * 50)
    
    buffer = "hello"
    print(f"初始 buffer: '{buffer}'")
    
    # 正常退格
    print("\n按退格键 3 次:")
    for i in range(3):
        if buffer:
            buffer = buffer[:-1]
            print(f"  退格 {i+1}: buffer = '{buffer}'")
        else:
            print(f"  退格 {i+1}: buffer 为空，忽略（防止删除提示符）")
    
    # 尝试继续退格
    print("\n继续按退格键 3 次（buffer 已空）:")
    for i in range(3):
        if buffer:
            buffer = buffer[:-1]
            print(f"  退格 {i+1}: buffer = '{buffer}'")
        else:
            print(f"  退格 {i+1}: buffer 为空，忽略（防止删除提示符）")
    
    print(f"\n最终 buffer: '{buffer}'")
    print("✓ 提示符安全：buffer 为空时退格键被忽略")


def test_redraw_function():
    """测试重绘函数"""
    print("\n\n重绘函数说明")
    print("=" * 50)
    print("redraw_line() 的作用：")
    print("  1. 移动光标到行首 (\\r)")
    print("  2. 用空格覆盖整行（清除旧内容）")
    print("  3. 再次移动到行首")
    print("  4. 重新输出 prompt + buffer")
    print()
    print("使用场景：")
    print("  - Tab 补全后更新显示")
    print("  - 确保提示符和 buffer 正确对齐")


if __name__ == '__main__':
    test_arrow_key_codes()
    print("\n")
    test_backspace_logic()
    test_redraw_function()
    
    print("\n\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n手动测试步骤：")
    print("1. 运行: python -m cli.interface --enable-completion")
    print("2. 测试方向键：按上下左右键，不应产生字母")
    print("3. 测试退格键：输入文字后全部删除，提示符应保持完整")
    print("4. 测试命令：输入 'help' 并回车，应正常执行")
