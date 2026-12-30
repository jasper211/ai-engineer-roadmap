# 管理层字段
先看 examples/filing.json。title 是对象，subject 为全篇业务问题，type 为报告类型，recipient 为受众。每页 lead 回答问题，后续 pages 用 question 提示该页问题。blocks 包含 heading 和 text，可选表格、场景、图解、决策信息。note 只写限制或下一步。source 只放人能读懂的来源定位。附录 appendix 另起页，模型制作说法不得出现在任一读者版本。
- 对标场景在正文块下写 scene，字段 situation、before、after、impact。实际案例交代来源；假设场景明确标注。示例列的是工具可以如何帮助人，实际效果要单独验证。
- decision 含 priority、cost、cap、benefit、alternative、test、ask。对标稿 ask 写下一步建议，不冒充真实授权。允许完整决策表放在 appendix，正文仍需独立写清重要代价、限制和建议。正式申报正文必须有 decision。没有批准、预算或人手时写明待谁核定，不把零采购写成零投入。比较同口径工作量，注明单次开发、持续复核和机会成本。停止条件要能推翻建议。
- 对标稿以原始清单建立 inventory，附录表格首列逐项对齐，其余至少三列写依据、业务价值和取舍、责任与验证。只覆盖部分时标明节选。审批稿按要核查的议题建清单。表有 caption、table、readout，详见示例。
- graph 选 compare 或 gate。共同起点 start，分支 upper、lower，合并用 end 或分流用 yes、no。另填 caption 和 meaning。节点十字内。流程可用 flow，分阶段用 stages，职责用 lanes。无连续数据不要插值画图。
