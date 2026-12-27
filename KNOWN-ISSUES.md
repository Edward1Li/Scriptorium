# Scriptorium 已知问题

这里跟踪工程工具、预览和导航问题。书内 Progress.md 保留实测结果并按编号引用本清单。
修复后保留原编号，补记验证环境、日期和结果。

## KI-001

**VS Code 内置 Markdown 预览打开章节后，部分小节链接停在篇首**

- 状态：已确认，暂缓处理。2026-12-25 登记。原因待查，不阻塞抄写。
- 复现：在本机 VS Code 内置预览打开 PCA 的 Table-of-Contents.md，点击 4.11.2.25。
- 预期：第十一讲打开后，第 25 项心理倾向标题直接可见。
- 实际：打开了正确文件 `Chapters/04-Talk-11.md`，但预览停在篇首。目标锚点 `s27` 已存在。
- 临时定位：在预览中查找 `Lollapalooza`。保留原编号与链接。
- 验收：分别在目标文件关闭和已打开时点击同一条目，确认无需手动滚动即可看到对应标题。
  复测 PCA §3.3.1，确认现有导航未受影响。记录 VS Code 版本与测试结果后再关闭问题。

## KI-002

**CALD 第四版本地扫描件重页、缺页，部分 L 词条无法检索**

- 状态：2026-12-27 登记，待补页或更换原件。
- 证据：PDF 910–911 与 912–913 均为印刷页 894–895。PDF 917、918 分别为 899、902。
  缺失印刷页 900–901。已调整页码映射，源文件仍有缺口。尚无证据表明整版印刷有误。
- 复现：English Lexicon 的 Headwords 和 Full text 均查不到 linear。
  可临时查阅 [Cambridge 在线词条][cald-linear]，网页不能确认第四版原页位置。
- 选版：优先找同版清晰、完整、有可选文字层的授权 PDF，或取得同版两页扫描件。
  [第四版][cald-four]（2013，ISBN 9781107619500 为附光盘平装本）沿用当前书目和引用。
  [第三版][cald-three]（2008）若采用须另建版本。官方样张不是全书。
  [旧版 App 已下架][cald-app]。尚未确认有可直接导入的官方完整 PDF。
- 切换：候选先放 Inbox，保留旧件。核对版权页、摘要、印刷页 894–902、插页、双栏和文字层。
  English Lexicon 的 cald.py 校验摘要，index_cald.py 依赖当前扫描布局、页数和行号。
  新文件需重新适配和验证，复核 dictionary.js 页码映射、书内链接及校订记录，再重建索引。
- 验收：复查缺页与重复页，验证 linear 和相邻词头、首尾词条及原页定位。
  保留个人词库和复习记录，确认无误再切换，记录新摘要和测试结果。

[cald-linear]: https://dictionary.cambridge.org/dictionary/english/linear
[cald-four]: https://assets.cambridge.org/97811076/19500/frontmatter/9781107619500_frontmatter.pdf
[cald-three]: https://assets.cambridge.org/97805218/58045/frontmatter/9780521858045_frontmatter.pdf
[cald-app]: https://dictionarycampaigns.cambridge.org/cambridge-dictionary-legacy-apps-notice
