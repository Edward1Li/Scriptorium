# Scriptorium

Scriptorium 是一个用 AI 辅助抄写、校对和管理学术书籍的 Markdown 工作区。
使用 Python 3 初始化书籍，在 VS Code 内置预览中阅读。AI 助手需能读取指定原书并编辑文件。

在 VS Code 中打开项目根目录，直接描述任务。AI 按 [AGENTS.md](AGENTS.md) 执行。
用实际书名或路径替换下列尖括号参数。可直接指定印刷页、PDF 页序或原书小节。

## 使用示例

- `INIT <书名>，原书见 <来源路径>。`
- `RESUME <书籍目录>，从上次停笔处继续。`
- `TRANSCRIBE <书籍目录>，抄写 <原书范围>。`
- `REVIEW <书籍目录>，逐页核对 <范围> 并检查排版。`
- `REPAIR <书籍目录>，修复 <位置> 的错漏和失效链接。`
- `EXTRACT <书籍目录>，整理 <范围> 的定义与参考文献。`
- `STATUS <书籍目录>，只读报告进度和疑点。`

## 文件分工

- [AGENTS.md](AGENTS.md) 是统一 AI 执行入口，涵盖启动、模式选择、工程规范、验收和交付。
- [KNOWN-ISSUES.md](KNOWN-ISSUES.md) 跟踪已确认的工程问题、临时处理方法和修复验收条件。
- [Templates/Book/](Templates/Book/README.md) 提供新书骨架。目录采用 [排版标准 v1.2](STYLE.md)。
- 每本书在根目录下独立维护。书内 README 记录版本与来源，Table-of-Contents.md 导航，
  Chapters/ 保存正文和插图，Progress.md 分别追踪抄写、文字与视觉校对。
  概念、定理与算法原文按章节汇入 Concepts.md。AI 归纳另存于 Key-Insights.md。

引用已登记的小节时使用书籍代号与固定层级编号，如 `PCA §3.3.1`。详见 [长期引用规则](STYLE.md)。

## 初始化与阅读

### PDF Books

把 PDF 放入 `Inbox/` 或提供本地路径。INIT 先按 [启动流程](AGENTS.md) 识别原书并核实版次，
再运行 `python3 init_book.py "<书籍目录名>" "<原件路径>"`。原件保留在原处。
[工具](init_book.py) 使用 Python 3 标准库检查摘要、复制 PDF 并补齐骨架。
AI 负责核实书目、填写 README、建立目录和进度。命名与冲突处理见 [规范第 5.1、6.1 节](AGENTS.md)。

### Web-native Books

用户选定作者或出版社的官方网页后，先按[规范第 5.2、6.2 节](AGENTS.md)核对目录、正文与可读范围。
在项目根目录执行以下命令。访问日期默认使用本机当天，也可用 `--accessed YYYY-MM-DD` 指定实际日期。

```sh
python3 init_book.py Poor-Charlies-Almanack --web https://stripe.press/poor-charlies-almanack/book
```

脚本只登记网址和建立骨架，不联网、不抄写正文。按 [AGENTS.md](AGENTS.md) 补齐书目、目录、
章节和进度。保留书内 README 的 `[book]` 引用定义作为官方来源标识。版本变化须另行核对。

### 共用工作流

两种模式互斥，共用 [Templates/Book](Templates/Book/README.md) 和 [目录样式](styles/contents.css)。
重复运行只补缺失文件，保留用户批注与进度。用 `python3 -B -m unittest -v test_init_book`
在临时目录运行回归测试。

在 VS Code 打开章节，运行 `Markdown: Open Preview to the Side`。
各书的 Style.css 经项目设置加载，首次试排时按本书原页设计并登记。

## 公开仓库与本地书籍

仓库采用 [MIT 许可证](LICENSE)，仅涵盖项目工具、模板、样式和文档。
请提供有权使用的 PDF 或指定官方网页版。新书目录和 Inbox 中的原件默认由 Git 忽略。
提交前检查 `git diff --cached`，特别留意工作区配置中可能出现的本地书名和路径。
