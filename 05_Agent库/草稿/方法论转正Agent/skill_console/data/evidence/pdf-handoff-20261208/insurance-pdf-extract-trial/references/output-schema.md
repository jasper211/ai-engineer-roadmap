# 输出约定 v0.1

raw.json.pages：page（1起始PDF页序）、printed_page_candidates（自动候选，必须复核）、text、blocks[{id,bbox,text}]、image、needs_ocr。
manifest.json：输入文件名、SHA256、文档类型、用户声明版本、依赖、时间和试用状态。

fields.json：数组；每项必须含 id、name、raw_value、normalized_value、unit、currency、conditions、exceptions、evidence、note_links、status、review。
evidence：至少一项 {block_id,quote}，quote必须出现在对应块文本中（仅空白可归一）；同一字段跨块/跨页则多项，不拼接后伪造单一块定位。
note_links：[{note_id,relation,basis,status}]，relation=direct/semantic/context；status=verified/needs_review。
notes.json：[{id,marker,text,evidence,status,review}]；text完整保存，evidence可多段。
review：未核时null；已核时 {reviewer,checked_at,method,evidence_ids,result:"pass"}。method建议逐页图/逐格/文字与坐标对照，按实际填写。
coverage.json：每页一条 {page,status:"pending"|"reviewed",linked_field_ids:[],linked_note_ids:[],reviewer:null,checked_at:null,comment:""}。
reviews.json：[{id,topic,field_ids:[],note_ids:[],pages:[],reason,required_material,status:"open"|"resolved"}]。

初始 fields/notes/reviews 为空，不代表无事实或无问题。extract.py会生成空白模板；模型完成后再validate。手工审阅不得改写raw.json/source.pdf；核验器检查归档原件哈希与raw.json基线哈希。
