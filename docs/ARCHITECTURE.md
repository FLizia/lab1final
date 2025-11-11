# 系统架构设计文档

## 1. 概述

本文本编辑器系统采用分层架构设计，严格遵循模块化和可扩展性原则，通过多种设计模式实现高内聚低耦合的代码结构。

## 2. 架构分层

系统采用四层架构设计：

```
├── core/               # 核心业务逻辑层
│   ├── workspace.py    # 工作区管理
│   ├── editor.py       # 编辑器基类与工厂
│   ├── text_editor.py  # 文本编辑器实现
│   └── logger.py       # 日志模块
├── persistence/        # 持久化层
│   ├── state_memento.py # 状态备忘录
│   └── log_handler.py  # 日志文件处理
├── cli/                # 命令行接口层
│   ├── parser.py       # 命令解析器
│   └── interface.py    # 主界面循环
└── utils/              # 工具层
    ├── dir_tree.py     # 目录树生成
    └── validators.py   # 验证器
```

### 2.1 依赖规则

- **禁止循环依赖**：`core/` 层禁止依赖 `cli/` 层
- **单向依赖**：`cli/` → `core/` → `utils/` 和 `persistence/`
- **松耦合**：各层通过抽象接口通信

## 3. 设计模式应用

### 3.1 观察者模式 (Observer Pattern)

**应用位置**：`core/workspace.py` 和 `core/logger.py`

**目的**：解耦工作区和日志模块，使日志功能可以独立于业务逻辑

**实现细节**：
- `Workspace` 作为**发布者（Subject）**，维护观察者列表
- `Logger` 作为**观察者（Observer）**，订阅工作区事件
- 事件类型：
  - `CommandEvent`：命令执行事件
  - `FileModifiedEvent`：文件修改事件

**代码示例**：
```python
# 在 Workspace 中发布事件
def _notify_command_event(self, command_str: str, file_path: str):
    event = CommandEvent(command_str, file_path, datetime.now())
    for observer in self._observers:
        observer.on_command_event(event)

# Logger 接收并处理事件
def on_command_event(self, event: CommandEvent):
    if self.log_enabled_per_file.get(event.file_path, False):
        self._write_log(event.file_path, event.command_str, event.timestamp)
```

**优势**：
- 新增观察者无需修改 `Workspace` 代码
- 日志功能可以随时启用/禁用
- 便于扩展其他监听器（如统计模块、自动保存等）

### 3.2 命令模式 (Command Pattern)

**应用位置**：`core/text_editor.py`

**目的**：实现可撤销/重做的编辑操作

**实现细节**：
- `TextCommand` 抽象基类定义 `execute()`、`undo()`、`redo()` 接口
- 具体命令类：
  - `InsertCommand`：插入文本
  - `DeleteCommand`：删除文本
  - `AppendCommand`：追加文本
  - `ReplaceCommand`：替换文本
- 维护两个栈：
  - `undo_stack`：已执行的命令
  - `redo_stack`：已撤销的命令

**代码示例**：
```python
class InsertCommand(TextCommand):
    def execute(self):
        # 执行插入操作
        ...
    
    def undo(self):
        # 撤销插入（删除刚才插入的内容）
        ...
```

**优势**：
- 所有编辑操作统一接口
- 自动支持撤销/重做
- 便于记录操作历史
- 可扩展为宏命令（批量操作）

### 3.3 备忘录模式 (Memento Pattern)

**应用位置**：`persistence/state_memento.py`

**目的**：保存和恢复工作区状态，实现会话持久化

**实现细节**：
- `WorkspaceMemento` 保存工作区快照（不包含 undo 历史）
- 状态包含：
  - 打开的文件列表
  - 活动文件路径
  - 文件修改状态
  - 日志启用状态
- 使用 pickle 序列化到 `~/.text_editor_state.pkl`

**代码示例**：
```python
# 创建备忘录
memento = WorkspaceMemento.create_from_workspace(workspace)
WorkspaceMemento.save_to_file(memento)

# 恢复状态
memento = WorkspaceMemento.load_from_file()
if memento:
    memento.restore(workspace)
```

**优势**：
- 状态封装性好
- 不破坏对象的封装性
- 用户体验流畅（退出后可恢复）

### 3.4 工厂模式 (Factory Pattern)

**应用位置**：`core/editor.py`

**目的**：根据文件类型创建不同的编辑器实例

**实现细节**：
- `EditorFactory.create_editor()` 根据文件扩展名返回编辑器
- 当前仅支持 `TextEditor`，预留 XML 编辑器扩展点

**代码示例**：
```python
@staticmethod
def create_editor(file_path: str) -> BaseEditor:
    # 预留扩展点：Lab2 XML 编辑器
    # if file_path.endswith(".xml"):
    #     return XMLEditor(file_path)
    return TextEditor(file_path)
```

**优势**：
- 客户端无需关心具体编辑器类型
- 新增编辑器类型只需修改工厂
- 符合开闭原则

### 3.5 装饰器模式 (预留扩展点)

**应用位置**：未来在 `core/editor.py` 实现

**目的**：动态为编辑器添加功能（如日志、权限检查）

**预期实现**：
```python
class LogEnabledEditor(BaseEditor):
    def __init__(self, editor: BaseEditor, logger: Logger):
        self._editor = editor
        self._logger = logger
    
    def execute_command(self, command, *args, **kwargs):
        result = self._editor.execute_command(command, *args, **kwargs)
        self._logger.log(command)
        return result
```

## 4. 核心模块详解

### 4.1 Workspace（工作区）

**职责**：
- 管理所有打开的编辑器实例
- 协调文件的加载、保存、关闭
- 发布事件到观察者
- 提供状态快照接口

**关键方法**：
- `load_file(file_path)`：加载文件
- `init_buffer(file_path, with_log)`：初始化新文件
- `save_file(target, save_all)`：保存文件
- `execute_command(command_str, command, *args)`：执行编辑命令
- `get_state()` / `restore_state(state)`：状态管理

**设计要点**：
- 编辑器以字典形式存储：`{file_path: editor_instance}`
- 维护 `active_file` 指向当前活动文件
- 事件发布采用推送模式（主动通知）

### 4.2 TextEditor（文本编辑器）

**职责**：
- 基于行数组的文本存储（`lines: List[str]`）
- 实现基本编辑操作（插入、删除、追加、替换）
- 管理撤销/重做栈

**关键特性**：
- **行号/列号从 1 开始**（符合用户习惯）
- 支持跨行插入（文本包含 `\n`）
- 删除操作不可跨行
- 所有编辑操作封装为命令对象

**数据结构**：
```python
lines: List[str]           # 行数组
undo_stack: List[TextCommand]  # 撤销栈
redo_stack: List[TextCommand]  # 重做栈
```

### 4.3 Logger（日志模块）

**职责**：
- 监听工作区事件
- 写入日志文件（`.filename.log`）
- 管理日志开关状态

**日志格式**：
```
session start at 2025-11-09 10:30:00
2025-11-09 10:30:15 insert 1:1 "Hello"
2025-11-09 10:30:20 append "World"
```

**容错处理**：
- 日志写入失败时仅打印警告，不中断程序

### 4.4 CommandParser（命令解析器）

**职责**：
- 解析命令行输入（使用 `shlex` 支持双引号）
- 验证参数格式
- 分发命令到对应的处理函数

**命令注册表**：
```python
command_registry = {
    'load': _handle_load,
    'insert': _handle_insert,
    # ... 其他命令
}
```

**扩展性**：
- 新增命令只需在注册表添加条目
- 支持动态注册（Lab2 扩展）

## 5. 扩展点设计

### 5.1 新增编辑器类型（Lab2: XML 编辑器）

**步骤**：
1. 创建 `XMLEditor` 类继承 `BaseEditor`
2. 在 `EditorFactory.create_editor()` 中添加判断逻辑：
   ```python
   if file_path.endswith(".xml"):
       return XMLEditor(file_path)
   ```
3. 在 `state_memento.py` 的序列化中添加 `editor_type` 字段

### 5.2 新增命令

**步骤**：
1. 在 `cli/parser.py` 的 `CommandParser` 中添加处理函数
2. 在 `_setup_command_registry()` 中注册命令
3. 如需日志记录，在 `workspace.execute_command()` 中添加命令名到编辑命令列表

### 5.3 新增日志策略

**步骤**：
1. 定义 `LogStrategy` 抽象类：
   ```python
   class LogStrategy(ABC):
       @abstractmethod
       def format_entry(self, timestamp, command) -> str:
           pass
   ```
2. 实现具体策略（如 `JSONLogStrategy`）
3. 在 `Logger` 中注入策略实例

## 6. 异常处理策略

### 5.4 补全子系统（Completer）

为了实现安全、可扩展且跨平台的 Tab 补全，系统在 CLI 层引入了 Completer 抽象和多上下文路由器：

- 组件划分：
  - `ICompleter`：补全接口，定义 `get_completions(text, cursor_pos, context)` 方法，返回匹配项与替换起始位置。
  - `CommandCompleter`：基于 `command_registry` 提供命令名补全和简短帮助提示。
  - `FileCompleter`：在文件参数上下文提供文件与目录名补全，安全地限制到 `workspace.current_dir` 子树，并在目录后追加 `/` 表示可进入。
  - `MultiContextCompleter`：根据当前命令和解析器上下文路由到命令或文件补全器。

- 设计要点：
  - **上下文感知**：补全器根据解析结果（如第一个 token 为需要文件参数的命令）自动切换模式。
  - **安全限制**：FileCompleter 会对用户输入的路径进行规范化（`os.path.abspath`）并确保候选路径以 `workspace.current_dir` 为前缀，从而阻止 `..` 越权补全。
  - **性能**：目录枚举有短期缓存（默认 10 秒）并限制返回结果（默认 20 项），避免在大目录中耗尽时间。
  - **跨平台**：在 POSIX 尽量使用 `readline` 设置 completer，Windows 上使用纯 Python 实现的按键拦截回退，保证无需第三方依赖。
  - **可扩展性**：新的补全策略只需实现 `ICompleter` 并在 `cli/interface.py` 中注册。

此设计保持了对 core 层的零入侵：Completer 仅位于 `cli/` 层，使用 `parser.command_registry` 与 `workspace` 的只读信息，不修改核心业务接口。

### 5.5 终端交互层（v1.1 新增）

**问题背景**：  
早期补全实现直接使用 `input()` 和平台特定代码，导致：
- ❌ 方向键失效（Windows小键盘方向键、POSIX历史导航异常）
- ❌ 退格键破坏提示符（超长文件名场景下光标错乱）
- ❌ 命令识别异常（提示符污染输入缓冲区）

**解决方案架构**：

引入 `cli/terminal/` 终端抽象层，物理隔离提示符与输入缓冲区：

```
cli/terminal/
├── base.py              # IInputHandler 抽象接口
├── posix_terminal.py    # POSIX (Linux/macOS) 实现
├── win_terminal.py      # Windows 纯 Python 实现
└── __init__.py          # 平台检测工厂
```

**核心设计原则**：

1. **终端状态隔离**
   - 提示符与输入缓冲区物理分离存储
   - Windows: 手动维护 `buffer: List[str]` 和 `cursor_pos: int`
   - POSIX: 利用 `readline` 自动管理，但使用 `\x01..\x02` 转义保护提示符

2. **平台适配策略**
   - **POSIX** (`posix_terminal.py`):
     ```python
     # 关键修复1: 绑定方向键到 history-search
     readline.parse_and_bind('"\e[A": history-search-backward')
     readline.parse_and_bind('"\e[B": history-search-forward')
     
     # 关键修复2: 清空补全分隔符（允许空格）
     readline.set_completer_delims('')
     
     # 关键修复3: 转义提示符中的非打印字符
     safe_prompt = re.sub(r'(\x1b\[[0-9;]*m)', r'\x01\1\x02', prompt)
     ```
   
   - **Windows** (`win_terminal.py`):
     ```python
     # 关键修复1: 解析扩展键序列
     if ch in ('\x00', '\xe0'):
         ch2 = msvcrt.getwch()
         if ch2 == 'H':  # 上箭头
             self._handle_up_arrow()
     
     # 关键修复2: 安全重绘（保护提示符）
     def _redraw_line(self, prompt, buffer, cursor_pos):
         sys.stdout.write('\r')                    # 回到行首
         sys.stdout.write(prompt + ''.join(buffer)) # 重写提示符+内容
         sys.stdout.write('\x1b[K')                 # 清除行尾残留
         # 重新定位光标到 cursor_pos
     
     # 关键修复3: 退格键禁止删除提示符
     if ch == '\x08' and self._cursor_pos > 0:
         self._buffer.pop(self._cursor_pos - 1)
         # cursor_pos 永不小于 0，保护提示符区域
     ```

3. **异常安全保证**
   - 所有 `setup()` 必须配对 `cleanup()`（通过 `finally` 块强制）
   - 补全失败返回空列表，不中断主循环
   - 任何平台下 EOF/Ctrl+C 返回空字符串

**接口定义**：

```python
class IInputHandler(ABC):
    def setup(self) -> None:
        """初始化终端（配置按键绑定）"""
    
    def read_line(self, prompt: str) -> str:
        """
        读取一行输入（核心方法）
        保证：退格键只删除输入，方向键导航历史，Tab触发补全
        """
    
    def cleanup(self) -> None:
        """恢复终端原始状态（必须在 finally 中调用）"""
```

**集成到主循环**：

```python
# cli/interface.py (run_interface)
handler = create_input_handler(completer=MultiContextCompleter(...))
handler.setup()

try:
    while True:
        line = handler.read_line(f"[{workspace.active_file}] > ")
        # 处理命令...
finally:
    handler.cleanup()  # 关键：保证终端状态恢复
```

**扩展点**：
- 新增终端类型：实现 `IInputHandler` 并在工厂中注册
- 自定义历史策略：覆盖 `add_to_history()` 方法
- 替换补全器：调用 `handler.set_completer(new_completer)` 运行时切换

**测试覆盖**：
- `tests/test_terminal.py` 包含方向键、退格键、超长提示符、历史去重等回归用例
- 模拟 `msvcrt.getwch()` 序列验证按键处理逻辑
- 跨平台测试通过 `unittest.skipUnless` 条件跳过

**性能指标**：
- 重绘延迟 < 16ms (60fps)
- 历史记录上限 100 条（防止内存泄漏）
- 补全响应时间不变（仍 < 50ms）

此设计完全保留原有架构，`core/` 和 `persistence/` 层无任何修改，补全和终端处理全部限制在 `cli/` 层。

## 6. 异常处理策略

- **业务异常**：`ValueError`（行号越界、命令格式错误等）
- **系统异常**：`FileNotFoundError`、`IOError`（文件不存在、权限不足等）

### 6.2 异常传播

- **Core 层**：抛出明确的异常类型
- **CLI 层**：捕获并转换为用户友好的错误消息

**示例**：
```python
# Core 层抛出
if line < 1 or line > len(lines):
    raise ValueError("行号或列号越界")

# CLI 层捕获
try:
    self.workspace.execute_command(...)
except ValueError as e:
    return f"错误: {e}"
```

## 7. 测试策略

### 7.1 单元测试

- **覆盖率目标**：80% 以上
- **测试框架**：pytest
- **测试文件**：
  - `test_text_editor.py`：编辑操作、撤销/重做
  - `test_workspace.py`：文件管理、事件发布
  - `test_state_memento.py`：状态持久化
  - `test_parser.py`：命令解析

### 7.2 集成测试

- 端到端场景测试（创建文件 → 编辑 → 保存 → 退出 → 恢复）
- 多文件协同操作测试

## 8. 性能考虑

### 8.1 内存管理

- 大文件时，考虑按需加载行（当前全部加载到内存）
- 撤销栈限制（可配置最大深度）

### 8.2 文件 I/O

- 使用 UTF-8 编码统一处理
- 异步保存（未来优化）

## 9. 安全性

- 文件路径使用 `os.path.abspath` 规范化
- 避免路径遍历攻击（未来验证相对路径）
- 日志文件权限控制（隐藏文件）

## 10. 总结

本系统通过合理应用设计模式，实现了：
- **高可维护性**：清晰的分层和模块化
- **高可扩展性**：多个预留扩展点
- **高可测试性**：依赖注入和接口抽象
- **用户体验**：状态持久化、撤销/重做

未来可继续优化：
- 插件系统（动态加载命令）
- 多用户协同编辑
- 版本控制集成
