"""主界面模块

职责：
  - 主循环实现
  - 用户交互界面
  - 退出流程处理
  
版本 v1.1: 集成终端抽象层，修复方向键/退格键问题
"""

import sys
from typing import Optional
from core.workspace import Workspace
from cli.parser import CommandParser
from persistence.state_memento import save_workspace_state, load_workspace_state
from cli.terminal import create_input_handler, IInputHandler, TerminalSetupError


def print_welcome():
    """打印欢迎信息"""
    print("=" * 60)
    print("文本编辑器系统 v1.0")
    print("=" * 60)
    print("输入 'help' 查看帮助，输入 'exit' 退出程序")
    print()


def print_help():
    """打印帮助信息"""
    help_text = """
可用命令:

文件操作:
  load <file_path>              - 加载文件
  init-buffer <file_path>       - 初始化新文件缓冲区
  init-buffer <file_path> --with-log - 初始化新文件并启用日志
  save                          - 保存当前文件
  save --all                    - 保存所有文件
  save <file_path>              - 保存到指定文件
  close                         - 关闭当前文件
  close <file_path>             - 关闭指定文件
  switch <file_path>            - 切换活动文件

编辑操作:
  insert <line:col> <text>      - 在指定位置插入文本
  delete <line:col> <length>    - 删除指定长度的文本
  append <text>                 - 追加文本到文件末尾
  replace <line:col> <length> <new_text> - 替换文本
  show [start] [end]            - 显示文件内容（可选行范围）

撤销/重做:
  undo                          - 撤销上一次操作
  redo                          - 重做操作

视图命令:
  editor-list                   - 显示所有打开的文件
  dir-tree [path]               - 显示目录树

日志命令:
  log-on [file_path]            - 启用日志（默认当前文件）
  log-off [file_path]           - 禁用日志
  log-show [file_path]          - 显示日志内容

其他:
  help                          - 显示此帮助信息
  exit                          - 退出程序

注意：
  - 行号和列号从 1 开始
  - 使用双引号包裹带空格的参数，如: insert 1:1 "hello world"
"""
    print(help_text)


def handle_exit(workspace: Workspace) -> bool:
    """处理退出流程
    
    Args:
        workspace: 工作区实例
        
    Returns:
        是否确认退出
    """
    # 检查是否有未保存的修改
    modified_files = workspace.get_modified_files()
    
    if modified_files:
        print("\n以下文件有未保存的修改:")
        for file_path in modified_files:
            print(f"  - {file_path}")
        
        # 询问是否保存
        for file_path in modified_files:
            while True:
                response = input(f"\n是否保存 {file_path}? (y/n): ").strip().lower()
                if response == 'y':
                    workspace.save_file(target=file_path)
                    print(f"已保存: {file_path}")
                    break
                elif response == 'n':
                    break
                else:
                    print("请输入 y 或 n")
    
    # 保存工作区状态
    print("\n正在保存工作区状态...")
    save_workspace_state(workspace)
    
    return True


def run_interface():
    """
    运行主界面循环（重构版 v1.1）
    
    关键改进：
    1. 使用 IInputHandler 抽象层替代原生 input()
    2. 自动适配 POSIX/Windows 平台
    3. 修复方向键、退格键、Tab补全问题
    4. 确保异常安全和终端状态恢复
    """
    # 创建工作区
    workspace = Workspace()
    
    # 尝试加载上次的工作区状态
    if load_workspace_state(workspace):
        print("已恢复上次的工作区状态\n")
    
    # 创建命令解析器
    parser = CommandParser(workspace)

    # 创建输入处理器（支持补全）
    input_handler: Optional[IInputHandler] = None
    enable_completion = '--enable-completion' in sys.argv
    
    try:
        if enable_completion:
            # 启用补全：创建 completer 并注入到终端处理器
            try:
                from cli.completer.multi_context import MultiContextCompleter
                completer = MultiContextCompleter(workspace, parser)
                input_handler = create_input_handler(completer=completer)
            except (ImportError, TerminalSetupError) as e:
                print(f"[WARN] 补全功能不可用: {e}")
                print("[INFO] 将使用基础输入模式（无补全）")
                input_handler = create_input_handler()  # 不带补全
        else:
            # 不启用补全：创建基础输入处理器
            input_handler = create_input_handler()
        
        # 初始化终端设置
        input_handler.setup()
    
    except TerminalSetupError as e:
        print(f"[ERROR] 终端初始化失败: {e}")
        print("[INFO] 将使用标准 input() 回退模式（功能受限）")
        input_handler = None

    # 打印欢迎信息
    print_welcome()
    
    if enable_completion and input_handler:
        print("[INFO] 补全已启用（按 Tab 键补全命令/文件路径）\n")

    # 主循环
    try:
        while True:
            try:
                # 构建动态提示符
                current_file = workspace.active_file or "(无活动文件)"
                prompt = f"[{current_file}] > "
                
                # 读取用户输入（使用终端抽象层）
                if input_handler:
                    command_line = input_handler.read_line(prompt)
                else:
                    # 回退模式：使用标准 input()
                    command_line = input(prompt)
                
                command_line = command_line.strip()
                
                # 跳过空行
                if not command_line:
                    continue
                
                # 处理特殊命令
                if command_line.lower() == 'exit':
                    if handle_exit(workspace):
                        print("\n再见！")
                        break
                    else:
                        continue
                
                if command_line.lower() == 'help':
                    print_help()
                    continue
                
                # 解析并执行命令
                result = parser.parse_and_execute(command_line)
                
                # 显示结果
                if result:
                    print(result)
            
            except KeyboardInterrupt:
                print("\n\n使用 'exit' 命令退出程序")
            except EOFError:
                print("\n")
                if handle_exit(workspace):
                    print("再见！")
                    break
            except Exception as e:
                print(f"发生错误: {e}")
    
    finally:
        # 关键修复：确保终端状态清理（必须在 finally 块中）
        if input_handler:
            try:
                input_handler.cleanup()
            except Exception as e:
                print(f"[WARN] 终端清理失败: {e}", file=sys.stderr)


def main():
    """主入口函数"""
    try:
        run_interface()
    except Exception as e:
        print(f"程序异常退出: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
