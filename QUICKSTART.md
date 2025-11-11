# 快速使用指南

## 🚀 快速开始（3 步启动）

### 步骤 1: 进入项目目录

### 步骤 2: 运行验证脚本（可选但推荐）
```powershell
python verify.py
```

**预期输出**：
```
✓ 所有基本功能验证通过！
✓ 所有设计模式验证通过！
🎉 系统验证完成！所有功能正常工作！
```

### 步骤 3: 启动程序
```powershell
python -m cli.interface
```

或者：
```powershell
python __main__.py
```

**推荐**（启用代码补全功能）：
```powershell
python -m cli.interface --enable-completion
```

> **v1.1 新特性**：启用补全后，自动修复终端交互问题：
> - ✅ 方向键正常导航历史命令（包括Windows小键盘方向键）
> - ✅ 退格键不破坏提示符（即使超长文件名）
> - ✅ Tab键智能补全命令和文件路径

## 📝 常用操作示例

### 场景 1: 创建新文件并编辑

```bash
# 启动后输入：
> init-buffer myfile.txt
已初始化缓冲区: myfile.txt

> insert 1:1 "Hello, World!"
文本已插入

> append "This is line 2"
文本已追加

> show
1: Hello, World!
2: This is line 2

> save
文件已保存
```

### 场景 2: 加载已有文件

```bash
> load existing.txt
已加载文件: existing.txt

> show
1: Existing content...

> insert 2:1 "New line"
文本已插入

> save
文件已保存
```

### 场景 3: 使用日志功能

```bash
> init-buffer test.txt --with-log
已初始化缓冲区: test.txt (启用日志)

> insert 1:1 "Hello"
文本已插入

> append "World"
文本已追加

> log-show
session start at 2025-11-09 20:00:00
2025-11-09 20:00:05 insert 1:1 "Hello"
2025-11-09 20:00:10 append "World"
```

### 场景 4: 多文件编辑

```bash
> init-buffer file1.txt
> insert 1:1 "File 1 content"

> init-buffer file2.txt
> insert 1:1 "File 2 content"

> editor-list
打开的文件:
  - file1.txt [已修改]
  - file2.txt [活动, 已修改]

> switch file1.txt
已切换到: file1.txt

> save --all
所有文件已保存
```

### 场景 5: 撤销和重做

```bash
> init-buffer test.txt
> append "Line 1"
> append "Line 2"
> append "Line 3"

> show
1: Line 1
2: Line 2
3: Line 3

> undo
已撤销

> show
1: Line 1
2: Line 2

> redo
已重做

> show
1: Line 1
2: Line 2
3: Line 3
```

## 💡 实用技巧

### 1. 带空格的文本必须用双引号
```bash
✅ 正确: insert 1:1 "hello world"
❌ 错误: insert 1:1 hello world
```

### 2. 位置格式：line:col
```bash
insert 1:1 "text"    # 第 1 行第 1 列
delete 2:5 3         # 第 2 行第 5 列，删除 3 个字符
```

### 3. 查看特定行范围
```bash
show          # 显示全部
show 10       # 从第 10 行到末尾
show 5 15     # 显示第 5 到 15 行
```

### 4. 批量保存
```bash
save          # 保存当前文件
save --all    # 保存所有已修改的文件
```

### 5. 查看目录结构
```bash
dir-tree      # 显示当前目录
dir-tree ..   # 显示上级目录
```

## 🎯 核心命令速查

| 命令 | 说明 | 示例 |
|-----|------|------|
| `load <path>` | 加载文件 | `load test.txt` |
| `init-buffer <path>` | 创建新文件 | `init-buffer new.txt` |
| `insert <pos> <text>` | 插入文本 | `insert 1:1 "Hello"` |
| `delete <pos> <len>` | 删除文本 | `delete 1:1 5` |
| `append <text>` | 追加文本 | `append "New line"` |
| `replace <pos> <len> <text>` | 替换文本 | `replace 1:1 5 "Hi"` |
| `show [start] [end]` | 显示内容 | `show` 或 `show 1 10` |
| `undo` | 撤销 | `undo` |
| `redo` | 重做 | `redo` |
| `save` | 保存 | `save` 或 `save --all` |
| `close` | 关闭文件 | `close` |
| `switch <path>` | 切换文件 | `switch test.txt` |
| `editor-list` | 文件列表 | `editor-list` |
| `log-on` | 启用日志 | `log-on` |
| `log-show` | 显示日志 | `log-show` |
| `help` | 帮助 | `help` |
| `exit` | 退出 | `exit` |

## 📚 详细文档

- **完整命令参考**：查看 `docs/COMMAND_REFERENCE.md`（10000+ 字）
- **架构设计文档**：查看 `docs/ARCHITECTURE.md`（8000+ 字）
- **项目说明**：查看 `README.md`

## 🔧 故障排除

### 问题 1: 命令找不到
**症状**: `未知命令: xxx`
**解决**: 输入 `help` 查看所有可用命令

### 问题 2: 行号越界
**症状**: `行号或列号越界`
**解决**: 使用 `show` 查看文件内容，确认正确的行号

### 问题 3: 无法保存文件
**症状**: 保存失败
**解决**: 检查文件路径和目录权限

### 问题 4: 状态恢复失败
**症状**: 启动时无法恢复上次状态
**解决**: 删除 `~/.text_editor_state.pkl` 文件

## ⚙️ 高级功能

### 自动状态恢复
程序会在退出时保存工作区状态，下次启动自动恢复：
- 打开的文件列表
- 活动文件
- 日志启用状态

### 未保存文件提示
退出时如果有未保存的修改，会逐个询问是否保存：
```bash
> exit

以下文件有未保存的修改:
  - test.txt

是否保存 test.txt? (y/n): y
已保存: test.txt

正在保存工作区状态...
再见！
```

### 日志文件位置
日志保存为隐藏文件：`.filename.log`

例如：
- 原文件：`test.txt`
- 日志文件：`.test.txt.log`

## 🎓 学习资源

### 设计模式示例

**观察者模式**：
```python
# Workspace 发布命令事件
workspace.execute_command("insert 1:1 Hello", ...)

# Logger 自动接收并记录
logger.on_command_event(event)
```

**命令模式**：
```python
# 所有编辑操作都是可撤销的命令
cmd = InsertCommand(editor, 1, 1, "Hello")
cmd.execute()  # 执行
cmd.undo()     # 撤销
```

**备忘录模式**：
```python
# 保存状态
memento = WorkspaceMemento.create_from_workspace(workspace)

# 恢复状态
memento.restore(workspace)
```

## 📞 获取帮助

1. **命令内帮助**: 输入 `help`
2. **详细文档**: 查看 `docs/` 目录
3. **验证测试**: 运行 `python verify.py`

## 🎉 开始使用吧！

```powershell
python -m cli.interface
```

输入 `help` 查看所有命令，祝使用愉快！

---

**提示**: 第一次使用建议先运行 `python verify.py` 确保所有功能正常工作。
