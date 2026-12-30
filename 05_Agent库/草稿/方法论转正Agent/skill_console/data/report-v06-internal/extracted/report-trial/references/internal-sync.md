# 让未参会的人接得上工作

## 先查材料
用 examples/sync.json 对照字段。先按议题列出全部材料，再选择正文。首页用两三句话说清议题、当前判断及最大限制。每页解决一个实际问题。一个判断旁边紧跟依据和限制，专业名词首次出现时解释。无任务的情况允许只作情况说明。

- mode 固定为 internal_sync。title 刊名、date 出刊日期或注明的样本日期、audience 传阅范围、scope 材料边界均为公开在本稿页眉页脚的文字。不要放私人路径。origin 用 document（含只有成稿或节选）、transcript（有完整可分段的逐字稿）或 simulation（虚构）。多场分别建稿与台账，汇总时用 document 并逐项标场次。
- sources 每条含唯一 id、locator 文件版本及页表或时码、anchor 原文短句、disposition。include 可引用，exclude 异场或不纳入，pending 有疑点。后两类填 reason，不引用其中内容。标为正文待核的问题可引用有据可查的矛盾记录。每个来源须有去向。
- 完整逐字稿另填顶层 meeting、duration。sources 逐段填 meeting、speaker、start、end，按 HH:MM:SS 从零连续至总长。静音、缺段和拼接均占位并说明原因，重叠发言合并成时间段再分人标注。不可为通过测试补造时码。只有节选就写清缺口，不能声称听过原声。冲突先区分谁能确认什么。名称按主体文件或本人书面确认为准，发言按原声，交易按凭证，执行按回执。更正保留原词、适用范围和确认出处。无法裁定的移到问题表，不自动合并同音人名或相似机构。
- facts 用 id、name（含主体、期间、口径，整稿唯一）、source、basis、status 和 value。状态为转述、待核、模拟、推算、已核、计划、建议或假设。已核需 confirmation，写明原件位置与核对人。推算需 formula。数值另填 unit 和图中短名 label，百分数按百分点数值输入。文字另填 kind 为 person（含责任组）、entity、date 或 term。所有编号用小写字母开头，其余限小写字母、数字、下划线。
- 正文、标题和图注使用 {id} 共享同一值和单位，**重点** 可加粗。待核数字只在 issues 中比较。不同费目分别登记，不因数值相近而合并。文中明确标注谁说、是否估计、用于何处。脚本能拦截直接写入的数字和部分中文数量表达，无法判断同义词、外部凭证真实性或分母一致性。遇误报，优先把日期或专名登记为相应字段。

## 按内容选版
pages 每页填 source、title、lead、rows、boundary、credit。boundary 写结论适用范围或暂停条件，credit 写简短出处。rows 每行是一个或两个栏，每栏为模块数组。通栏放主判断、宽表，左右栏放能独立读完的说明和小图。过密就分页面，不缩字。每个模块必填 kind、heading、source。
- paragraph 用 text。corrections 的 items 逐行写 original、resolved、basis、source，逐字稿另填 confirmation 引用确认依据的来源编号。issues 的 items 逐行写 question、impact、resolve、source，说明未核之前哪些结论不可用。
- model 写 mechanism、condition、limit。核币种、周期、分母、假设和未计费用。case 写 failure、reason、better、test，区分实情、解释、示范和验证。lesson 写 text、condition、test，候选经验不直接变成制度。
- actions 模块的 ids 指向顶层 actions，各任务列一次。每项有 id、source、owner（person 编号）、due（date 编号）、task、dependency、proof、status。时间轴另用 label。无前提写明依据，无人或无期限以待确认填对应字段，状态同步填待确认。其余状态为拟议、已分派、进行中、已完成。完成须提供 receipt 引用回执来源。多人协作未定主责时保留原组别，不指定某人。计划时间不等于已经启动。
- graph 填 type、ids、caption。bar 用同单位非负数据和 reference 参考线。scale 用同分母百分数与 reference。waterfall 按带符号的变动额填 ids，total 指向推算事实，formula 为按序用 + 连接的编号，回款以负数录入。steps 用 term 编号和对应 details 表示原因假设。roles 用 root 写共同业务，person 编号与 details 列分工。timeline 直接引用任务编号，按原计划排序。无可比基准不用参考线图。

## 交稿检查
核查表记录每页涉及的来源、事实与行动，另列排除段和待核段。逐页对照原件，再反向检查未纳入事项是否影响结论。确认人名、货币、数量单位、图注、日期、完成状态和对外限制。不要把内部核查表并入读者稿。检查每页 PDF 字形、图线、阅读顺序、页脚及裁切。试读时只问读者能否说出现在知道什么、哪里还有疑问、自己要做什么和交什么。任何自动通过都不构成业务验收。
