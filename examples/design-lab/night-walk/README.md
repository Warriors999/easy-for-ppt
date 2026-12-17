# 夜行笔记 · Night Walk

[同一份文案](../night.json)，四套 16∶9 演示，每套三页。以下是第 2 页的实际渲染。先看街角、斑马线前和巷口三个观察点在画面上的位置。

Four three-slide decks use the same Chinese copy. Compare slide 2 across versions.

| alpha.2 · 三栏对照 | alpha.3 · 街头摄影 |
| --- | --- |
| ![三栏对照](./alpha2-2.png) | ![街头摄影](./film-2.png) |
| **alpha.3 · 路线示意** | **alpha.3 · 手绘笔记** |
| ![路线示意](./route-2.png) | ![手绘笔记](./ink-2.png) |

## 完整案例 · Full decks

| 版本与构图 / Edition | 编辑 / Edit | 预览 / Preview |
| --- | --- | --- |
| alpha.2 · 三栏对照 / Baseline | [PPTX](alpha2.pptx) | [PDF](alpha2.pdf) |
| alpha.3 · 街头摄影 / Street photography | [PPTX](film.pptx) | [PDF](film.pdf) |
| alpha.3 · 路线示意 / Route diagram | [PPTX](route.pptx) | [PDF](route.pdf) |
| alpha.3 · 手绘笔记 / Field sketch | [PPTX](ink.pptx) | [PDF](ink.pdf) |

## 三套新稿 · All nine slides

横向依次是观察路线、记录方法和复查清单。纵向依次是摄影、路线和手绘。文字均可编辑，路线和节点是 PowerPoint 原生对象。摄影风格图和插画是 AI 生成的位图，地图仅作示意。

Rows show photography, route diagrams and field sketches. Columns show the walk, observation method and checklist. Text and route geometry are editable. The photographs and illustrations are AI-generated raster assets. The map is schematic.

![三套新稿的九页实稿](compare.png)

<details>
<summary>去掉颜色看构图 · Grayscale comparison</summary>

![灰度对照](gray.png)

</details>

## 如何复核 · Verification

[检查报告](audit.json)只在 alpha.3 的三套稿之间逐页比较。每对方案有 85.7% 至 100% 的标题、导语、条目名和说明框发生了显著位移或栏宽变化。背景和配色不计分。这个比例衡量排版差异，不能用来推算审美提升幅度。

The [report](audit.json) measures the fraction of text fields that moved or changed width across the three alpha.3 variants. It does not rate visual quality or measure improvement over alpha.2.

[构图脚本](../night_art.py)定义本案例的逐页布局。按[运行说明](../../../skills/easy-for-ppt/references/autonomous.md#逐页构图)安装依赖后，在仓库根目录复现新稿。字体与渲染器版本可能影响换行。

The [page plans](../night_art.py) were authored for this example. With the [dependencies](../../../requirements-v2.txt), LibreOffice and Heiti SC installed, run from the repository root.

```sh
python examples/design-lab/night_art.py
python skills/easy-for-ppt/scripts/art_direction.py examples/design-lab/night.json examples/design-lab/night-plans.json .local/night-art
```

[alpha.2 源码 / Source](https://github.com/Warriors999/easy-for-ppt/tree/v2.0.0-alpha.2) · [版本差异 / Code changes](https://github.com/Warriors999/easy-for-ppt/compare/v2.0.0-alpha.2...v2.0.0-alpha.3)
