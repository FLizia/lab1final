# 文本编辑器系统

一个基于 Python 的命令行文本编辑器系统，采用分层架构和多种设计模式实现，具有高可维护性和可扩展性。

## 功能特性

- ✅ 多文件编辑支持
- ✅ 基本文本编辑操作（插入、删除、追加、替换）
- ✅ 撤销/重做功能
- ✅ 命令日志记录
- ✅ 工作区状态持久化
- ✅ 目录树查看
- ✅ 会话管理（退出后恢复状态）

## 架构设计

采用四层架构：

```
├── core/               # 核心业务逻辑（观察者模式、命令模式）
├── persistence/        # 持久化层（备忘录模式）
├── cli/                # 命令行接口
└── utils/              # 工具模块
```

**应用的设计模式**：
- 观察者模式（日志系统）
- 命令模式（撤销/重做）
- 备忘录模式（状态持久化）
- 工厂模式（编辑器创建）

详见 [架构文档](docs/ARCHITECTURE.md)

## 快速开始

### 1. 安装依赖

```powershell
pip install pytest
```

### 2. 运行程序

```powershell
python -m cli.interface
```

或者：

```powershell
python __main__.py
```

### 3. 基本使用

```bash
# 创建新文件
> init-buffer test.txt

# 插入文本
> insert 1:1 "Hello, World!"

# 显示内容
> show
1: Hello, World!

# 保存文件
> save

# 退出
> exit
```

## 命令参考

### 文件操作
- `load <file_path>` - 加载文件
- `init-buffer <file_path> [--with-log]` - 初始化新文件
- `save` / `save --all` - 保存文件
- `close [file_path]` - 关闭文件
- `switch <file_path>` - 切换活动文件

### 编辑操作
- `insert <line:col> <text>` - 插入文本
- `delete <line:col> <length>` - 删除文本
- `append <text>` - 追加文本
- `replace <line:col> <length> <new_text>` - 替换文本

### 撤销/重做
- `undo` - 撤销
- `redo` - 重做

### 视图命令
- `show [start] [end]` - 显示内容
- `editor-list` - 显示打开的文件
- `dir-tree [path]` - 显示目录树

### 日志命令
- `log-on [file_path]` - 启用日志
- `log-off [file_path]` - 禁用日志
- `log-show [file_path]` - 显示日志

详见 [命令参考手册](docs/COMMAND_REFERENCE.md)

## 运行测试

```powershell
pytest tests/ -v
```

测试覆盖率：
```powershell
pytest tests/ --cov=core --cov=persistence --cov=cli --cov-report=html
```

## 项目结构

```
.
├── core/
│   ├── __init__.py
│   ├── editor.py           # 编辑器基类和工厂
│   ├── text_editor.py      # 文本编辑器实现
│   ├── workspace.py        # 工作区管理
│   └── logger.py           # 日志模块
├── persistence/
│   ├── __init__.py
│   ├── state_memento.py    # 状态备忘录
│   └── log_handler.py      # 日志处理器
├── cli/
│   ├── __init__.py
│   ├── parser.py           # 命令解析器
│   └── interface.py        # 主界面
├── utils/
│   ├── __init__.py
│   ├── validators.py       # 验证器
│   └── dir_tree.py         # 目录树生成
├── tests/
│   ├── test_text_editor.py
│   ├── test_workspace.py
│   ├── test_state_memento.py
│   └── test_parser.py
├── docs/
│   ├── ARCHITECTURE.md     # 架构设计文档
│   └── COMMAND_REFERENCE.md # 命令参考手册
├── __main__.py
└── README.md
```

## 扩展点

### 新增编辑器类型（如 XML 编辑器）

1. 创建新编辑器类继承 `BaseEditor`
2. 在 `EditorFactory.create_editor()` 中注册
3. 更新状态备忘录以支持新类型

### 新增命令

1. 在 `cli/parser.py` 中添加处理函数
2. 在 `command_registry` 中注册
3. 更新命令参考文档

详见 [架构文档 - 扩展点设计](docs/ARCHITECTURE.md#5-扩展点设计)

## 设计原则

- ✅ 单一职责原则（SRP）
- ✅ 开闭原则（OCP）
- ✅ 依赖倒置原则（DIP）
- ✅ 接口隔离原则（ISP）

## 验证场景

### 场景 1: 创建带日志的文件

```bash
> init-buffer test.txt --with-log
> insert 1:1 "Hello"
> append "World"
> show
1: Hello
2: World
> log-show
session start at 2025-11-09 10:30:00
2025-11-09 10:30:15 insert 1:1 "Hello"
2025-11-09 10:30:20 append "World"
```

### 场景 2: 退出后恢复状态

```bash
# 第一次运行
> init-buffer file1.txt
> insert 1:1 "Content"
> save
> exit

# 第二次运行
> (程序自动恢复 file1.txt)
> show
1: Content
```

### 场景 3: 撤销/重做

```bash
> init-buffer test.txt
> append "A"
> append "B"
> append "C"
> undo
> undo
> show
1: A
> redo
> show
1: A
2: B
```

## 故障排除

### 问题：无法导入模块

**解决**：确保在项目根目录运行，或设置 PYTHONPATH：
```powershell
$env:PYTHONPATH = "."
python -m cli.interface
```

### 问题：状态文件损坏

**解决**：删除状态文件：
```powershell
Remove-Item ~\.text_editor_state.pkl
```

### 问题：日志文件权限错误

**解决**：检查目录写入权限，或更改日志保存位置。

## 开发指南

### 添加新的文本命令

```python
# 1. 在 core/text_editor.py 中定义命令类
class MyCommand(TextCommand):
    def execute(self):
        # 实现命令逻辑
        pass
    
    def undo(self):
        # 实现撤销逻辑
        pass

# 2. 在 execute_command() 中注册
if command == "my_command":
    cmd = MyCommand(self, *args)
    self._execute_and_record(cmd)
```

### 添加新的观察者

```python
# 创建观察者类
class MyObserver:
    def on_command_event(self, event):
        # 处理命令事件
        pass

# 注册到工作区
workspace.register_observer(my_observer)
```

## 许可证

本项目仅用于教学目的。

## 联系方式

如有问题，请联系项目维护者 by wuyu1332@bupt.edu.cn

---
