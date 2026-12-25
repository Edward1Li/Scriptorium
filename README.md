# Scriptorium

Scriptorium 是一个用 AI 辅助抄写、校对和管理学术书籍的 Markdown 工作区。
使用 Python 3 初始化书籍，在 VS Code 内置预览中阅读。AI 助手需能读取本地 PDF 和编辑文件。

在 VS Code 中打开项目根目录，把 [START.md](START.md) 交给 AI，并附上任务。
用实际书名或路径替换下列尖括号参数。可直接指定印刷页、PDF 页序或原书小节。

## 使用示例

- `读取 START.md，INIT <书名>，原书见 <来源路径>。`
- `读取 START.md，RESUME <书籍目录>，从上次停笔处继续。`
- `读取 START.md，TRANSCRIBE <书籍目录>，抄写 <原书范围>。`
- `读取 START.md，REVIEW <书籍目录>，逐页核对 <范围> 并检查排版。`
- `读取 START.md，REPAIR <书籍目录>，修复 <位置> 的错漏和失效链接。`
- `读取 START.md，EXTRACT <书籍目录>，整理 <范围> 的定义与参考文献。`
- `读取 START.md，STATUS <书籍目录>，只读报告进度和疑点。`

## 文件分工

- [AGENTS.md](AGENTS.md) 维护长期有效的质量规范、命名、预览与数据保护规则。
- [START.md](START.md) 负责每次任务的状态检查、模式选择、执行和验收。
- [Templates/Book/](Templates/Book/README.md) 提供新书骨架。目录采用 [排版标准 v1.0](STYLE.md)。
- 每本书在根目录下独立维护。书内 README 记录版本与来源，Table-of-Contents.md 导航，
  Chapters/ 保存正文和插图，Progress.md 分别追踪抄写、文字与视觉校对。
  专项摘录和 AI 笔记通过书内 README 访问。

## 初始化与阅读

把 PDF 放入 `Inbox/` 或提供本地路径。INIT 先按 [启动流程](START.md) 识别原书并核实版次，
再运行 `python3 init_book.py "<书籍目录名>" "<原件路径>"`。原件保留在原处。
[工具](init_book.py) 使用 Python 3 标准库检查摘要、复制 PDF 并补齐骨架。
AI 负责核实书目、填写 README、建立目录和进度。命名与冲突处理见 [规范第 10 条](AGENTS.md)。

在 VS Code 打开章节，运行 `Markdown: Open Preview to the Side`。
各书的 Style.css 经项目设置加载，首次试排时按本书原页设计并登记。

## 公开仓库与本地书籍

仓库采用 [MIT 许可证](LICENSE)，仅涵盖项目工具、模板、样式和文档。
请自行提供有权使用的 PDF。新书目录和 Inbox 中的原件默认由 Git 忽略。
提交前检查 `git diff --cached`，特别留意工作区配置中可能出现的本地书名和路径。
