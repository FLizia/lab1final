# 命令参考手册

本文档详细说明文本编辑器系统的所有可用命令、语法格式和使用示例。

## 1. 文件操作命令

### 1.1 load - 加载文件

**语法**：
```
load <file_path>
```

**描述**：加载已存在的文件到编辑器，并设置为活动文件。

**参数**：
- `file_path`：要加载的文件路径（相对或绝对路径）

**示例**：
```
load test.txt
load "C:\Users\Documents\my file.txt"
load ./data/notes.txt
```

**注意事项**：
- 如果文件不存在，将报错
- 如果文件已打开，则直接切换为活动文件
- 文件首行包含 `#log` 时自动启用日志

---

### 1.2 init-buffer - 初始化新文件

**语法**：
```
init-buffer <file_path> [--with-log]
```

**描述**：创建新文件缓冲区（文件尚未在磁盘上创建）。

**参数**：
- `file_path`：新文件路径
- `--with-log`：可选，启用日志记录

**示例**：
```
init-buffer new.txt
init-buffer "project notes.txt" --with-log
```

**注意事项**：
- 文件在首次保存时才会创建到磁盘
- 使用 `--with-log` 自动启用日志

---

### 1.3 save - 保存文件

**语法**：
```
save                    # 保存当前活动文件
save --all              # 保存所有已修改的文件
save <file_path>        # 保存到指定路径
```

**描述**：将编辑器内容写入磁盘。

**示例**：
```
save
save --all
save backup.txt
```

**注意事项**：
- 保存后文件修改标记会被清除
- 保存到新路径不会改变活动文件路径

---

### 1.4 close - 关闭文件

**语法**：
```
close                   # 关闭当前活动文件
close <file_path>       # 关闭指定文件
```

**描述**：关闭文件并释放编辑器资源。

**示例**：
```
close
close test.txt
```

**注意事项**：
- 关闭有未保存修改的文件时不会提示（需在 exit 时确认）
- 关闭当前活动文件后，会自动切换到其他打开的文件

---

### 1.5 switch - 切换活动文件

**语法**：
```
switch <file_path>
```

**描述**：切换到已打开的文件。

**示例**：
```
switch test.txt
switch "my notes.txt"
```

**注意事项**：
- 只能切换到已打开的文件
- 使用 `editor-list` 查看所有打开的文件

---

## 2. 编辑操作命令

### 2.1 insert - 插入文本

**语法**：
```
insert <line:col> <text>
```

**描述**：在指定位置插入文本，支持跨行插入。

**参数**：
- `line:col`：插入位置（行号:列号，从 1 开始）
- `text`：要插入的文本（用双引号包裹带空格的文本）

**示例**：
```
insert 1:1 Hello
insert 2:5 "Hello World"
insert 3:1 "Line1\nLine2"    # 跨行插入（需在实际使用时输入真实换行符）
```

**位置规则**：
- 空文件只能在 `1:1` 插入
- 列号可以是行尾位置 + 1（追加到行尾）
- 超出范围会报错 "行号或列号越界"

**跨行插入**：
- 文本包含换行符时会拆分为多行
- 原行内容会被正确分割

---

### 2.2 delete - 删除文本

**语法**：
```
delete <line:col> <length>
```

**描述**：从指定位置删除指定长度的文本（不可跨行）。

**参数**：
- `line:col`：删除起始位置
- `length`：删除长度（字符数）

**示例**：
```
delete 1:1 5        # 删除第 1 行前 5 个字符
delete 3:10 3       # 删除第 3 行第 10 列开始的 3 个字符
```

**注意事项**：
- 删除长度不能超出行尾
- 不支持跨行删除

---

### 2.3 append - 追加文本

**语法**：
```
append <text>
```

**描述**：将文本追加到文件末尾。

**示例**：
```
append "New line"
append "Line1\nLine2"    # 追加多行
```

**注意事项**：
- 空文件也可以使用 append
- 包含换行符时会自动分割为多行

---

### 2.4 replace - 替换文本

**语法**：
```
replace <line:col> <length> <new_text>
```

**描述**：替换指定位置的文本。

**参数**：
- `line:col`：替换起始位置
- `length`：要替换的文本长度
- `new_text`：新文本

**示例**：
```
replace 1:1 5 "Hi"
replace 2:10 3 "abc"
```

**注意事项**：
- 替换长度不能超出行尾
- 新文本长度可以与原长度不同

---

## 3. 撤销/重做命令

### 3.1 undo - 撤销操作

**语法**：
```
undo
```

**描述**：撤销上一次编辑操作。

**示例**：
```
insert 1:1 "Hello"
undo                # 撤销插入，恢复为空
```

**注意事项**：
- 仅编辑命令（insert/delete/append/replace）可撤销
- 显示命令（show）不会进入撤销栈
- 无可撤销操作时会报错

---

### 3.2 redo - 重做操作

**语法**：
```
redo
```

**描述**：重做已撤销的操作。

**示例**：
```
insert 1:1 "Hello"
undo
redo                # 重新插入 "Hello"
```

**注意事项**：
- 执行新编辑命令后，重做栈会被清空
- 无可重做操作时会报错

---

## 4. 视图命令

### 4.1 show - 显示文件内容

**语法**：
```
show                # 显示全部内容
show <start>        # 显示从 start 行到末尾
show <start> <end>  # 显示指定行范围
```

**描述**：显示文件内容，每行前显示行号。

**示例**：
```
show                # 显示全部
show 5              # 显示第 5 行到末尾
show 2 10           # 显示第 2 到 10 行
```

**输出格式**：
```
1: First line
2: Second line
3: Third line
```

---

### 4.2 editor-list - 显示打开的文件列表

**语法**：
```
editor-list
```

**描述**：列出所有打开的文件及其状态。

**示例输出**：
```
打开的文件:
  - /path/to/file1.txt [活动, 已修改]
  - /path/to/file2.txt [日志]
```

**状态标记**：
- `活动`：当前活动文件
- `已修改`：有未保存的修改
- `日志`：已启用日志记录

---

### 4.3 dir-tree - 显示目录树

**语法**：
```
dir-tree [path]
```

**描述**：以树形结构显示目录内容。

**参数**：
- `path`：可选，要显示的目录路径（默认为当前目录）

**示例**：
```
dir-tree
dir-tree ./src
dir-tree "C:\Projects"
```

**输出示例**：
```
project
├── core
│   ├── editor.py
│   └── workspace.py
├── cli
│   └── parser.py
└── README.md
```

---

## 5. 日志命令

### 5.1 log-on - 启用日志

**语法**：
```
log-on [file_path]
```

**描述**：启用指定文件的命令日志记录。

**参数**：
- `file_path`：可选，文件路径（默认为当前活动文件）

**示例**：
```
log-on              # 为当前文件启用日志
log-on test.txt     # 为 test.txt 启用日志
```

**日志文件位置**：
- 日志保存在 `.filename.log`（隐藏文件）
- 首次启用时写入 "session start at" 标记

---

### 5.2 log-off - 禁用日志

**语法**：
```
log-off [file_path]
```

**描述**：禁用指定文件的日志记录。

**示例**：
```
log-off
log-off test.txt
```

---

### 5.3 log-show - 显示日志内容

**语法**：
```
log-show [file_path]
```

**描述**：读取并显示日志文件内容。

**示例**：
```
log-show
log-show test.txt
```

**日志格式**：
```
session start at 2025-11-09 10:30:00
2025-11-09 10:30:15 insert 1:1 "Hello"
2025-11-09 10:30:20 append "World"
```

---

## 6. 其他命令

### 6.1 help - 显示帮助

**语法**：
```
help
```

**描述**：显示所有可用命令的简要说明。

---

### 6.2 exit - 退出程序

**语法**：
```
exit
```

**描述**：退出文本编辑器，自动处理未保存文件。

**退出流程**：
1. 检查所有文件是否有未保存的修改
2. 对每个修改过的文件询问是否保存
3. 保存工作区状态（打开的文件列表、活动文件等）
4. 退出程序

**示例交互**：
```
> exit

以下文件有未保存的修改:
  - test.txt

是否保存 test.txt? (y/n): y
已保存: test.txt

正在保存工作区状态...
再见！
```

---

## 7. 命令语法规则

### 7.1 参数引号规则

- **带空格的参数**必须用双引号包裹：
  ```
  insert 1:1 "hello world"    # 正确
  insert 1:1 hello world      # 错误，会被解析为多个参数
  ```

- 不带空格的参数可以不用引号：
  ```
  insert 1:1 hello            # 正确
  ```

### 7.2 位置参数格式

- 位置使用 `line:col` 格式，中间没有空格
- 行号和列号必须为正整数
- 示例：
  ```
  1:1     # 第 1 行第 1 列
  10:25   # 第 10 行第 25 列
  ```

### 7.3 文件路径

- 支持相对路径和绝对路径
- Windows 路径示例：
  ```
  load "C:\Users\Documents\file.txt"
  ```
- Unix/Linux 路径示例：
  ```
  load /home/user/file.txt
  ```

### 7.4 命令不区分大小写

```
LOAD test.txt       # 等同于 load test.txt
InSeRt 1:1 Hello    # 等同于 insert 1:1 Hello
```

---

## 8. 常见使用场景

### 8.1 创建新文件并编辑

```bash
> init-buffer new.txt --with-log
已初始化缓冲区: new.txt (启用日志)

> insert 1:1 "Hello, World!"
文本已插入

> show
1: Hello, World!

> save
文件已保存
```

### 8.2 加载文件并修改

```bash
> load test.txt
已加载文件: test.txt

> show
1: Old content

> replace 1:1 3 "New"
文本已替换

> show
1: New content

> save
文件已保存
```

### 8.3 多文件编辑

```bash
> init-buffer file1.txt
已初始化缓冲区: file1.txt

> insert 1:1 "Content 1"
文本已插入

> init-buffer file2.txt
已初始化缓冲区: file2.txt

> insert 1:1 "Content 2"
文本已插入

> editor-list
打开的文件:
  - file1.txt [已修改]
  - file2.txt [活动, 已修改]

> switch file1.txt
已切换到: file1.txt

> save --all
所有文件已保存
```

### 8.4 使用撤销/重做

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

---

## 9. 错误处理

### 9.1 常见错误消息

| 错误消息 | 原因 | 解决方法 |
|---------|------|---------|
| "行号或列号越界" | 位置超出文件范围 | 使用 `show` 查看文件内容，确认有效行号 |
| "删除长度超出行尾" | 删除长度超过行剩余字符数 | 减少删除长度 |
| "文件不存在" | 加载不存在的文件 | 检查文件路径，或使用 `init-buffer` 创建 |
| "没有活动文件" | 未打开任何文件时执行编辑命令 | 先使用 `load` 或 `init-buffer` |
| "未知命令" | 输入了不存在的命令 | 使用 `help` 查看可用命令 |

---

## 10. 性能提示

- 大文件建议使用 `show start end` 限制显示范围
- 频繁编辑时建议启用日志，便于追踪操作历史
- 使用 `save --all` 批量保存，减少 I/O 操作

---

## 11. 快捷操作技巧

### 11.1 快速查看特定行

```bash
show 100 100    # 只显示第 100 行
```

### 11.2 批量追加内容

```bash
append "Line 1"
append "Line 2"
append "Line 3"
```

### 11.3 查看日志验证操作

```bash
log-on
insert 1:1 "Test"
delete 1:1 2
log-show
```

---

**提示**：输入 `help` 命令可随时查看命令简要说明！

---

## 补充：交互式 Tab 补全

本编辑器在交互式模式下支持 Tab 补全（可扩展、跨平台且安全）。下面说明补全行为与使用方法：

- 单次 Tab：若当前输入有唯一补全项，则直接补全并在补全后追加一个空格，以进入下一个参数位置。
  - 例：输入 `lo` 然后按 Tab → 自动补全为 `load `。
- 双击 Tab（连续按两次 Tab）：显示当前上下文下的所有匹配项及简短说明，便于选择。
  - 例：输入 `l` 然后按 Tab 两次 → 列出 `load`, `log-on`, `log-off` 等候选命令。

上下文感知：
- 命令补全会根据可用命令列表建议命令名。
- 当解析器识别当前命令需要文件路径参数（例如 `load`, `save`, `init-buffer`, `close` 等）时，补全会切换到文件补全模式，为文件路径提供建议。

安全与限流：
- 补全仅列出工作区根目录（`workspace.current_dir`）及其子目录内的文件/目录，禁止补全到父目录（`..`）以防路径遍历攻击。
- 默认隐藏以 `.` 开头的文件/目录；如果用户显式输入 `.` 开头，则会显示匹配项。
- 返回的建议条目最多为 20 项。目录列表使用短期缓存（约 10 秒）以提升性能。

启用方式：
- 在交互模式下通过命令行参数启用：

```powershell
python -m cli.interface --enable-completion
```

平台差异：
- 在 Unix-like 系统（Linux/macOS）会尽可能使用标准库 `readline` 提供原生体验；在 Windows 上使用纯 Python 回退实现以保持跨平台兼容且无需外部依赖。

扩展性：
- 补全系统采用可插拔的 Completer 接口，新增命令、子命令或新的补全策略（例如变量名、最近打开文件）时可以通过实现 Completer 接口并注册到 CLI 层来扩展。

