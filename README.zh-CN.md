# Easy for PPT v2.0.0-alpha.3

## 《夜行笔记》同页对比 · v2.0.0-alpha.2 → v2.0.0-alpha.3

同一句“同一个路口，换三个位置看”，从三栏文字变成街景照片下的说明、路线图旁的观察点和手绘路口两侧的注释。

| alpha.2 · 三栏对照 | alpha.3 · 街头摄影 |
| --- | --- |
| ![三栏对照](examples/design-lab/night-walk/alpha2-2.png) | ![街头摄影](examples/design-lab/night-walk/film-2.png) |
| **alpha.3 · 路线示意** | **alpha.3 · 手绘笔记** |
| ![路线示意](examples/design-lab/night-walk/route-2.png) | ![手绘笔记](examples/design-lab/night-walk/ink-2.png) |

[查看九页实稿、灰度对照，下载四套可编辑 PPTX 和 PDF](examples/design-lab/night-walk)

同文案多方案设计支持按页编排图片、路径和原生文字，逐页拦截只换背景的候选。

[个人审美学习与多页自动试排](skills/easy-for-ppt/references/autonomous.md) · [示例输入](examples/design-lab/night.json)

本地实验版 · [同文案试排、真实渲染与匿名评审](skills/easy-for-ppt/references/design-lab.md)。稳定版为 v1.2.0。

**从内容策划、视觉设计到可编辑交付与真实文件验收的 AI PPT 工作流。**

[English](README.md) · [完整工作流](docs/WORKFLOW.zh-CN.md) · [安装说明](docs/INSTALL.md) · [关键词索引](docs/KEYWORDS.md) · [原始文件清单](docs/source-manifest.json)

Easy for PPT 原名 `ppt-design-collaboration`，由 Warriors 的演示制作需求驱动，通过 AI 辅助编写和迭代。此次保留完整主技能、参考文档、检查脚本、场景评测输入，以及三个配套定制技能。这是讨论中的 PPT Master 融合之前的独立版本，未将 Master 的代码或资源混入。

## v1.2.0 · 2026-12-17

[逐页验收](skills/easy-for-ppt/SKILL.md#pptx-逐页核对)支持核对非空文本框、原生表格和图表数量，区分内嵌工作簿、外链和断链，并定位每页首处文字差异的行列。数据值和编辑器中的实际联动仍需另验。

安装 Pillow 和 python-pptx 后运行 `python3 -m unittest discover -s skills/easy-for-ppt/scripts` 可执行全部 12 项测试。缺少 python-pptx 时会跳过 4 项集成测试。

## 历史更新（1.1）

保留完整内容策划与交付流程，补入[视觉执行方法](skills/easy-for-ppt/references/visual-design-execution.md)、参数化原生组件与字体取证工具。详见[变更与验证记录](docs/UPGRADE-20261105.md)。旧十页展示继续保留；新增[三页原生验证样例](examples/visual-execution/visual-execution.pptx) / [PDF](examples/visual-execution/visual-execution.pdf) / [预览](examples/visual-execution/preview.png)。此样例不是完整比赛，也不证明普遍优于 PPT Master。

## 看实际作品

以下十页 PPT 用来介绍工作流本身。文字与主要关系图形为原生对象，纸艺视觉为独立生成图片；英文版翻译相同内容并适配英文排版，不代表另一次独立能力测试。

| 语言 | 可编辑 PowerPoint | PDF | 真实 PPTX 渲染预览 |
| --- | --- | --- | --- |
| 中文 | [下载 PPTX](examples/showcase/Easy-for-PPT-showcase.zh-CN.pptx) | [查看 PDF](examples/showcase/Easy-for-PPT-showcase.zh-CN.pdf) | [页面总览](examples/showcase/preview.zh-CN.png) |
| English | [Download PPTX](examples/showcase/Easy-for-PPT-showcase.en-US.pptx) | [View PDF](examples/showcase/Easy-for-PPT-showcase.en-US.pdf) | [Preview](examples/showcase/preview.en-US.png) |

![中文能力展示](examples/showcase/preview.zh-CN.png)

[原始中文展示 PPT（已清理本机路径元数据）](examples/showcase/original-workflow-showcase.zh-CN.pptx) · [制作源码与素材](examples/showcase/) · [验证范围](docs/VERIFICATION.md)

## 主要能力

- 明确受众、核心问题、目标、场景、交付格式与编辑要求。
- 分别进行内容资料核对、适用场景规范研究和视觉参考分析。
- 完整新做时，依次用文字大纲、数字便签板块大纲、文字与板块策划稿组织内容。
- 根据信息关系选择版式：总分、并列、比较、递进、循环、单一重点；Bento 是可选方法之一。
- 把参考图转化为画布、区域比例、色彩、字体气质、材质、留白和保护项。
- 通过实际可用的制作工具生成文件，明确文字、图形、图表和图片各自的编辑深度。
- 处理局部返稿、模板填充、图片重建、可选动效和跨软件交接。
- 检查真实导出文件，分别记录结构、渲染、目标编辑器重开和放映证据。

本项目提供工作方法与辅助检查工具；生成引擎、图像服务和目标软件由运行环境提供。流程完整不等于每次作品自动精美，仍需要实际设计判断与修订。

## 完整顺序

**目标对齐 → 需求调研 → 内容资料检索与依据核对 → 文字大纲 → 数字便签板块大纲 → 文字与板块策划稿 → 风格与视觉设计 → 正式制作 → 真实文件验收与交付。**

节点可以往返调整；已有大纲、策划稿、视觉稿或生产稿的任务从对应阶段进入。每个节点不等于必须独立交文件或再次确认。策划稿用于检查内容与结构，视觉稿用于检查最终表现，生产稿落实约定的原生编辑对象。

## 包含哪些文件

| 目录 | 用途 |
| --- | --- |
| `skills/easy-for-ppt/` | 完整主技能：9 份参考文档、5 个检查/测试脚本、原生组件、场景评测输入、界面元数据 |
| `skills/warriors-work-principles/` | 研究、判断、执行与真实结果审查 |
| `skills/visual-task-gate/` | 视觉任务分类、路由与验收入口 |
| `skills/pinterest-reference-design/` | 参考研究与设计迁移；来源不限于 Pinterest |
| `docs/` | 双语流程、安装、依赖、来源、完整性与关键词索引 |
| `examples/showcase/` | 原始中文稿、品牌更新后的中英文 PPTX、PDF、预览、源码与素材 |

四个定制模块的 **21 个原始文件**均登记在清单中。更名、公开版路径适配和补充文档会明确记录，未按主观好坏筛选删除原工作流能力。第三方制作工具按依赖说明单独安装，不能将“完整工作流”误解为附带所有商业软件、插件和模型服务。

## 安装与使用

1. 按[安装说明](docs/INSTALL.md)安装四个技能；外置技能库用户将实体文件存放在外置库，通过符号链接接入。
2. 按[依赖说明](docs/DEPENDENCIES.md)准备实际 PPTX 制作工具、渲染工具及可选图片工具。
3. 在支持技能的助手中调用 `$easy-for-ppt`，提供主题或现有 PPT。建议说明受众、目的、资料、目标软件、输出比例及需要怎样修改。

```text
用 $easy-for-ppt 把这些资料整理为 16:9 可编辑演示。
先完成文字大纲、逐页便签分组和文字板块策划稿，再做视觉设计与制作。
准确保留数字与必要原文，交付前检查真实导出的 PPTX。
```

```text
用 $easy-for-ppt 修改现有 PPT 第 3、6 页。
沿用已定视觉，保留无关对象，同时检查改数关联结论、换行和实际渲染。
```

## 重建展示 PPT

需要 Node.js 与 PptxGenJS。仓库附有既有纸艺图片，重建无需再次生图或填写 API Key。

```bash
npm install
npm run showcase:zh
npm run showcase:en
```

检查脚本依赖 Pillow，可运行已有离线测试：

```bash
python3 -m pip install -r requirements.txt
python3 skills/easy-for-ppt/scripts/test_slide_audits.py
```

`evals/evals.json` 是场景评测输入，不代表已经运行过模型行为评测。核心执行规则主要保留中文原文，面向使用者的完整流程与说明提供中英两版。

## 来源与边界

详见[来源说明](docs/PROVENANCE.md)与[验证记录](docs/VERIFICATION.md)。工具、字体、编辑器和模型的可用性以实际环境为准；包检查成功不能替代视觉或兼容性验收。本次发布不擅自新增开源授权条款；公开可访问不等于额外授予再分发许可，第三方工具遵守各自条款。

## 检索关键词

AI PPT 工作流、演示文稿、PowerPoint、PPTX、可编辑 PPT、内容策划、文字大纲、数字便签、策划稿、视觉设计、字体排版、便当网格、参考复现、党校 PPT、实际渲染、交付验收、Codex Skill。

英文关键词与对应文档入口见[中英关键词索引](docs/KEYWORDS.md)。
