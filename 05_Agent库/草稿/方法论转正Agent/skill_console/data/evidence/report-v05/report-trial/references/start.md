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
