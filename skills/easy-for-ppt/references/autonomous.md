# v2.0.0-alpha.3 · 偏好学习与整套试排

## 入口

适用于短标题、短段落的流程说明、同维度比较、检查清单，可混合成多页。先按主技能完成场景复核、来源核验和参考拆解。将用户确认的文案拆成 [示例 JSON](../../../examples/design-lab/night.json) 同形的内容。没有提供 JSON 时由助手整理。照片叙事可使用下方逐页构图。遇到原生图表、特殊母版、非 16:9、固定页数或长文硬约束，沿用主技能定制制作，不能为了使用此引擎删改文案。

- scope 是用户授权复用的场景，精确匹配。theme 可选 auto、light、dark。font 指定实际可用的字体，默认 Heiti SC。
- pages 按叙事顺序排列。每页需 section、title、lead、kind 和 items。kind 用 steps 表达过程，compare 表达比较，check 表达清单。items 含 1–12 组「名称、说明」字符串对。不要嵌入换行或手写自动编号。
- 有锁定的风格时遵守原约定。无明确授权不读取个人档案、不导入选票、不把合作项目当作训练集。第一次设计可直接无档案运行。

## 生成和复查

从仓库根目录运行。需 Python 3.10+（本地亦在 3.9 验证）、soffice 和 pdftoppm。安装依赖时使用隔离环境。维护私有档案时使用本地 .local 目录，避免放入 Git。

```sh
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements-v2.txt
S=skills/easy-for-ppt/scripts
python "$S/compose.py" examples/design-lab/night.json .local/first --review-page 1
```

输出目录必须是新路径。默认不制作选票。--review-page 指最终拆页后的页码，至少两种可用候选才可盲评。先看 final/*.png 和 final/presentation.pdf，核对原文、字体、图文层级、留白、页间衔接和版式适合度。交付 final/presentation.pptx。若 final 不存在，只能报告失败，检查 decisions.json 及 round-*.pdf 后修复。checked 仅为暂存区。

系统按内容关系筛选横向路径、纵向清单、开放分栏和深浅配色。渲染候选后，比对每个文字区域的非空白字符顺序、缺失字形线索和越界。所有候选失败时按条目拆分，保留编号，至多两轮。无法解决的过长标题等问题需人工智能重新设计。用动态规划在可用候选中平衡内容、偏好和相邻页重复，重新生成并渲染整套。机器检查不能判定审美、文字被非文本遮住、所有替代字体或目标编辑器兼容性。

## 仅在明确授权后学习

匿名评审只分享 review/review.html。保留本地原始候选和 review 目录，key.json 含本地路径。仅处理可信输入。选票导出到本机后，确认学习场景和选票归属，才运行以下相应操作。示例路径需换成真实文件。不要用模拟数据更新用户档案。

```sh
P=.local/preferences.json
python "$S/taste.py" "$P" vote --scope 城市观察 --review .local/first/review --file vote.json --approved
python "$S/taste.py" "$P" reference --scope 城市观察 --file approved.pptx --page 4 --approved
python "$S/taste.py" "$P" show --scope 城市观察
python "$S/compose.py" examples/design-lab/night.json .local/next --profile "$P"
python "$S/taste.py" "$P" forget --scope 城市观察 --id EVENT_ID
```

按场景与来源去重。同一轮重投覆盖前一选择。平局或退回不写入，若要撤销既有记录使用 forget。它不会删除原始文件或历史输出。选票中的文字理由不执行、不入档，用户明确的文字限制另按任务处理。新评审检查图像与源稿摘要，旧版缺少摘要时逐一重渲染比对。摘要只能检查漂移，无法认证投票人。

模型记录最大显式字号文本框的中心位置、图片面积占比（按外框加总，上限为 1）、编号对齐方向、图形与正文对象数比值和显式纯色背景明暗。比较候选与胜出者及其他稿的特征距离，偏好修正绝对值上限为 0.65。权重是工程参数，不能解读为胜率。授权参考页还可提取纯色背景及有足够对比的显式文字色。同一明暗类别取最近登记的可用色板。图片、渐变、组合内部及继承主题不保证可识别。档案只需范围、来源摘要、特征与色板，不保存幻灯片原文。

## 复现实验

```sh
npm ci --ignore-scripts
python -m unittest discover -s skills/easy-for-ppt/scripts
python examples/design-lab/verify.py .local/check-transfer
```

verify.py 从展示稿第 4 页构建两次相反的模拟选择，检查新主题的首屏分化、重复导入、场景隔离、撤销以及十条内容自动拆页。结果只验证程序行为。保留 v1.2.0 作稳定基线。


## 逐页构图

先锁定内容和画幅。为每个方向写一句可验证的设计意图，例如摄影稿让读者先看现场，路线稿让读者沿节点移动，手册稿围绕观察对象读注释。对照稿必须用同一份原文。助手按内容自行编写构图计划，无需用户填坐标。示例中的照片风格图和插画由 AI 生成，路线是示意图，不作现场证据。

```sh
python examples/design-lab/night_art.py
python skills/easy-for-ppt/scripts/art_direction.py examples/design-lab/night.json examples/design-lab/night-plans.json .local/night-art
```

计划 JSON 的键为方案名，值为与原文逐页对应的数组。参考 [night_art.py](../../../examples/design-lab/night_art.py) 编写新计划。坐标单位为英寸，画布 13⅓ × 7.5。每页包含以下字段。

- bg 是六位 RGB 色值。layers 按绘制顺序排列，文字最后绘制。rect 和 oval 用 [类型, 色值, x, y, 宽, 高]，line 用 [类型, 色值, 起点横坐标, 起点纵坐标, 终点横坐标, 终点纵坐标, 磅数]。
- picture 用 ["picture", 相对计划路径, x, y, 宽, 高]，可追加归一化左、上、右、下边界，区域内居中裁切。原图完整嵌入文件，裁切不能用于隐藏隐私。
- text 包含 section、page、title、lead 和从 0 开始的 n0、name0、detail0 等，每项为 [x, y, 宽, 高, 字号磅数, 色值, 粗体开关, 对齐]，对齐为 L、C 或 R。可用 breaks 指定字段对应的软换行位置，按字符计数。更换文案后重审断句。
- 仅经授权可追加 --profile 路径。用同场景参考和选票对整套候选的逐页得分求平均，在 audit.json 中降序列出。并列不推断用户选择。此入口不自动写入偏好。

检查退出码和 audit.json。两两比较每一页的标题、导语、条目名与说明。左边界移动至少 0.85 英寸、上边界移动至少 0.6 英寸或短栏宽度低于长栏的 72% 算一处变化。每页至少一半字段有变化才通过。该规则只筛除近似排版。检查导出的 PDF 和 PNG，核对断句、层级、遮挡、图片裁切与路线含义，修正后重跑。计划需要助手设计，程序不会凭空生成新主题的图片或坐标。
