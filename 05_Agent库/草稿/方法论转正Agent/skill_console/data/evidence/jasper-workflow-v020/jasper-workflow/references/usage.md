# 运行手册

Python 3.10+，标准库。进入解压后的 jasper-workflow 目录。RUN 指向一个尚未创建的私有目录，实际使用时换成项目允许的位置。参数不用写入配置文件。

~~~sh
W="$PWD/scripts/workflow.py"
RUN="$HOME/jw-trial-01"
python3 "$W" plan '优化工作台交互，只做设计'
python3 "$W" start "$RUN" '优化工作台交互，只做设计' --route improve --limit '限独立原型，不改现有系统'
python3 "$W" status "$RUN"
~~~

- plan 不落盘。start 在新目录保存首份记录。可重复 --input 文件，登记实际输入摘要。--root 指向含多个技能文件夹的可信目录，可重复，会替换默认扫描根。默认仅检查 CODEX_HOME/skills 或 ~/.codex/skills，以及 ~/.agents/skills 中候选名称的入口。--catalog 可选，指向本地 Skill 工作台 library.sqlite3，按只读连接核对候选，缺省不连接。
- 遇到 clarify 尚未开始。先按交付物选择 --route，支持 improve / build / research / facts / ob / course / fact_review / report / deck / audit / learn / handoff。除非明确要实施，不加 --implement。该参数只给 improve 和 build 增加副本实施步骤，须明确 --limit，进入实施前冻结决策对象。用户已有明确授权可据实登记。
- 每次用 status 的 seq 和 next.id。以下为不同情形的调用片段，变量按当前记录替换。证据文件须已存在，单独另存每一步的记录。所有路径保存在私有账本中，文件变动会拦截继续。记录路径和摘要，不复制原件。

~~~sh
python3 "$W" record "$RUN" --seq 1 --step scope --via native --file "$RUN/范围.md" --note '核对本次目标及禁止事项'
python3 "$W" record "$RUN" --seq "$SEQ" --step design --via ui-ux-pro-max --entry "$HOME/.codex/skills/ui-ux-pro-max/SKILL.md" --file "$RUN/设计.md" --note '实际调用说明及核查结果'
python3 "$W" pause "$RUN" --seq "$SEQ" --reason '等待用户决定是否允许向指定服务传送脱敏样例及费用上限'
python3 "$W" block "$RUN" --seq "$SEQ" --file "$RUN/异常.md" --reason '上次执行结果未知，先对账'
python3 "$W" retry "$RUN" --seq "$SEQ" --reason '经查原系统未创建任务，已确认可重新尝试'
python3 "$W" handoff "$RUN" --brief
~~~

当前步骤成功才 record。--via 为 native（宿主工具或模型）、manual（有人工操作证据）或本步骤候选的真实目录名，后者须附冻结的 --entry。--file 可重复。check 文件须写明检查对象、方法、结果和未测项。block 表示遇阻，retry 只登记重新尝试，不实际发请求。

waiting 时不可再 record。列出 gate.scope 和待确认材料。本人暂缓时不操作。收到明确选择后才登记，以下变量均来自原始答复和当前 status，拒绝使用 reject。新范围不兼容旧限制时应新开记录。

~~~sh
python3 "$W" decide "$RUN" --seq "$SEQ" --gate "$GATE" --choice "$CHOICE" --by "$PERSON" --ref "$DECISION_RECORD"
~~~

ref 填答复日期、可定位记录和授权范围，不放私密对话。拒绝后该次终止，改稿另开新目录，在新范围文件记录原运行号。最后接受只表示内部认可。序号、摘要和门禁用于防误操作，无身份认证或抗恶意篡改能力。会话内执行前仍须核实真实授权。handoff --brief 省略原话、路径、文件名和人工决定细节。去掉 --brief 的完整版只在私有环境使用。handoff 输出到标准输出，如需保存请用新文件，勿覆盖。不要手改编号 JSON、移动运行中原件或把运行目录放进公开下载区。


## 离线自检

运行 python3 scripts/selftest.py。用临时目录和模拟授权验证流程路由、入口绑定、证据变动、恢复与人工确认，不对业务材料作真实性判定。Python 需正常启动，勿设置 -O。运行目录须支持硬链接，用本地磁盘。

## 试用示例

~~~sh
python3 scripts/workflow.py plan 'OB知识库提取新产品册子和保单条款，只做候选'
python3 scripts/workflow.py plan '客户方案系统提取产品小册子和保单条款'
python3 scripts/workflow.py plan '独立复核保险计划书已抽取金额与脚注'
python3 scripts/workflow.py plan '录音逐字稿做提案PPT'
python3 scripts/workflow.py plan '人民币汇率大行观点全景简报'
python3 scripts/scenarios.py
~~~

如需为独立复核显式加入未安装的保险 PDF 试用包，用两次 --root 分别指定常用技能目录和含 insurance-pdf-extract-trial 子目录的本地可信目录。脚本只查入口，不会安装或下载。旧运行记录仍按原步骤续接，采用新流程请另建运行目录。
