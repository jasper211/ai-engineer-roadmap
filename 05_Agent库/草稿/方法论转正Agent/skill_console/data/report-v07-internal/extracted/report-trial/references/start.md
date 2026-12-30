# 解压后在新任务中使用
无需正式安装。把整个目录交给可读本地文件的模型，附原始材料，复制相应指令。纯聊天模型不能操作文件时，可要求其生成 JSON 再在本机渲染。

**对标评估**  
读取本包 SKILL.md，用 executive / assessment 给没有参与项目的负责人做对标报告。先说各自擅长什么、建议保留和借鉴什么，用一个顾问与客户的场景讲清前后差别。将技术清单、计时方法和完整核查放入附录。不把评估改写成立项申请。正文要能单独阅读。原件与历史输出保留。

**正式申报**  
读取本包 SKILL.md，用 executive / approval 写审议稿，明确请求对象、批准内容、成本上限、不同意的影响以及仍需另批的事项。不虚构承诺或负责人。

**研究简报**  
读取本包 SKILL.md，采用 research。首段给出最有用的发现、对读者的影响和主要限制，分清事实、预测与判断。

本地验证示例（在解压后的 report-trial 目录执行，环境说明见 SKILL.md）：
```
node scripts/test.cjs
node scripts/readability.cjs examples/filing.json
node scripts/render.cjs examples/filing.json output-example
```
输出目录必须是新目录。不要把用户材料或密钥写入可转发的试用包。

**内部同步专刊**

读取本包 SKILL.md，采用 internal_sync，把随附材料写成给未参会负责人看的内部同步稿。先说目前能判断什么，说明关键根据、分歧、尚缺材料和影响。分开原话、纠偏、试算与建议。逐条列明谁在什么时间交什么，未知标待确认。不要编造录音核验、审批或进度。只使用随附资料，不沿用示例事实。另存逐页核查表和独立审阅稿。

在包根试跑虚构案例，输出路径使用未占用的文件名或目录。
```
node scripts/test.cjs
node scripts/audit-sync.cjs examples/sync.json audit-demo.json
node scripts/render.cjs examples/sync.json output-demo
```
若模型不能运行脚本，交付输入 JSON 并注明尚未试排。跨模型复测时固定材料、读者、时间范围及授权，比较关键遗漏、错误归因、图文差异、越权结论和读者能否复述任务。

**多页演示稿转内部专刊（v0.7）**

请读本包 SKILL.md 和 references/press.md，按 internal_sync 与 layout=press 制作独立审阅稿。逐页查看演示稿，核对同场转写，用一个真实工作问题串起背景、分歧、做法和责任表。保留每一项原始任务及日期。将新建议与会上已经确定的事项分开。按页列出出处，另外保存私有核查表，检查最终 PDF 后交付。不要改动原件。

在包根运行，示例为模拟维修业务。把输入替换成独立运行目录的 JSON 后即可用于新项目。
```
node scripts/test.cjs
node scripts/audit-sync.cjs examples/press.json audit-press.json
node scripts/render.cjs examples/press.json output-press
```
