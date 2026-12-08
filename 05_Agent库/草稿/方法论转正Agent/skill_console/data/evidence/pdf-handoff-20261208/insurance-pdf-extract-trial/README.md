# 保险PDF抽取 · 可移交试用包 v0.1.0

这是可供其他模型在真实项目中执行的**试用工作流包**，不是已通用验收的自动抽取产品。运行器负责原文取证；模型负责语义字段、脚注关联及复核。无API密钥，无后台服务，无工作台数据库写入。

## 运行条件
- 有终端和本地文件读写能力的模型/Agent；纯聊天模型可阅读输出，但不能直接执行Python。
- Python 3.10+；本次实测版本见 validation/environment.json。依赖固定于 requirements.txt。
- 需要本地空间保存原件和逐页PNG；大型PDF可用 --dpi 100 降低大小。
- 文字型/混合型PDF可试用。扫描件只产出页图与 needs_ocr 队列，不含OCR引擎。加密PDF明确拒绝，不尝试破解。

## 在包目录内准备环境
```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```
Windows使用 `.venv\Scripts\python.exe`。联网下载依赖按所在环境授权执行；无需上传PDF。

## 参数化执行
```sh
.venv/bin/python scripts/extract.py --input "/项目/原件.pdf" --output "/项目/隔离试用/run-001" --profile policy --product-version "产品III/5年缴" --dpi 130 --tables
```
profile 可选 illustration / brochure / policy / generic。必须由调用方指定；产品版本仅是调用方声明，模型还要核对正文。每份文件一个新目录；已存在目录拒绝写入，绝不覆盖历史结果。批量文件逐份调用，产品比较保留每份来源标识。

CLI退出码：extract 0=原文取回完成（可能仍需OCR/复核），1=运行失败；validate 0=结构有效且无待核字段，2=结构有效但仍有待核/未覆盖项，1=数据或证据错误。0从不代表保险业务验收。

## 给其他模型的调用指令
> 读取此包的 SKILL.md。使用 scripts/extract.py 对我指定的PDF执行隔离试用，不改项目运行逻辑。逐页核对后填写字段、脚注、覆盖清单和复核记录，运行 validate.py。交付可用数据与待确认数据，所有结果附原文页码和证据。不要将提取成功当作业务验收，不安装Skill。

## 产物
source.pdf、manifest.json、raw.json、pages/、tables.json 是取证底座；fields.json、notes.json、coverage.json、reviews.json 是模型需完成的审阅数据；extraction-receipt.json记录原文取回，validation.json记录结构检查；index.html提供原页与文字入口。

## 已有试用范围
此前计划书II代单样本已核查；III代27页条款和34页手册做过首轮试用。这里只将其作为测试背景，不包含这些产品的硬编码字段或私人本机路径。包内不附商业PDF；在目标项目由用户提供原件。详见 validation/ 下本轮真实运行及边界测试记录。
