# Easy for PPT v2.0.0-alpha.3

## Night Walk on the same slide · v2.0.0-alpha.2 → v2.0.0-alpha.3

Follow the same three viewpoints across slide 2. The original columns become captions below a street scene, stops on a route or notes around a sketched intersection.

| alpha.2 · Three columns | alpha.3 · Street photography |
| --- | --- |
| ![Three columns](examples/design-lab/night-walk/alpha2-2.png) | ![Street photography](examples/design-lab/night-walk/film-2.png) |
| **alpha.3 · Route diagram** | **alpha.3 · Field sketch** |
| ![Route diagram](examples/design-lab/night-walk/route-2.png) | ![Field sketch](examples/design-lab/night-walk/ink-2.png) |

[See all nine new slides, compare in grayscale and download four PPTX and PDF decks](examples/design-lab/night-walk)

Compose pictures, paths and editable text per page. Reject cosmetic-only variants using native text geometry.

[Local preference learning and editable deck generation](skills/easy-for-ppt/references/autonomous.md) · [Sample input](examples/design-lab/night.json)

Local experiment · [Compare editable layouts with fixed copy](skills/easy-for-ppt/references/design-lab.md). Stable baseline: v1.2.0.

**A content-first AI presentation workflow: from a clear brief to visual design and editable, verifiable PowerPoint delivery.**

[中文说明](README.zh-CN.md) · [Complete workflow](docs/WORKFLOW.en.md) · [Install](docs/INSTALL.md) · [Keyword index](docs/KEYWORDS.md) · [Source inventory](docs/source-manifest.json)

Easy for PPT helps an AI assistant plan, design, produce, revise and inspect presentations. It preserves the complete custom workflow previously named `ppt-design-collaboration`, with its reference documents, audit scripts and evaluation scenarios. Three custom companion skills are also included. This is the independent workflow snapshot taken before the proposed PPT Master integration.

## v1.2.0 · 2026-12-17

The [PPTX audit](skills/easy-for-ppt/SKILL.md#pptx-逐页核对) now checks per-slide counts of nonempty text shapes, tables and charts. It distinguishes embedded workbooks from external links and locates the first text mismatch by line and column. Workbook values and editor behavior still need separate checks.

For all 12 tests, install Pillow and python-pptx, then run `python3 -m unittest discover -s skills/easy-for-ppt/scripts`. Without python-pptx, four integration tests are skipped.

## Version 1.1 update

The complete planning and delivery workflow is preserved. Additions include an [execution guide](skills/easy-for-ppt/references/visual-design-execution.md), parameterized native helpers and a font-evidence tool. See the [change and validation record](docs/UPGRADE-20261105.md). The original ten-slide showcases remain intact; a [three-page native exercise](examples/visual-execution/visual-execution.pptx), [PDF](examples/visual-execution/visual-execution.pdf) and [preview](examples/visual-execution/preview.png) exercise the new resources. This is not a full comparative benchmark or proof of superiority over PPT Master.

## See the actual work

The ten-slide showcase presents the workflow itself. It uses native text and basic diagram shapes plus an independent AI-generated paper-art image. The English edition translates the Chinese showcase and adapts the typesetting; it is not a separate capability benchmark.

| Language | Editable PowerPoint | PDF | Actual PPTX render |
| --- | --- | --- | --- |
| 中文 | [Download PPTX](examples/showcase/Easy-for-PPT-showcase.zh-CN.pptx) | [View PDF](examples/showcase/Easy-for-PPT-showcase.zh-CN.pdf) | [Preview](examples/showcase/preview.zh-CN.png) |
| English | [Download PPTX](examples/showcase/Easy-for-PPT-showcase.en-US.pptx) | [View PDF](examples/showcase/Easy-for-PPT-showcase.en-US.pdf) | [Preview](examples/showcase/preview.en-US.png) |

![English showcase preview](examples/showcase/preview.en-US.png)

[Original Chinese showcase (local path metadata removed)](examples/showcase/original-workflow-showcase.zh-CN.pptx) · [Build source and asset](examples/showcase/) · [Verification scope](docs/VERIFICATION.md)

## What the workflow does

- Establish the audience, purpose, use conditions and editing requirements.
- Keep content research, scenario requirements and visual reference research distinct.
- Develop a written outline, a digital sticky-note grouping and a text-and-block planning deck before visual styling for complete new decks.
- Choose composition from the information relationship: hierarchy, comparison, sequence, cycle or a single focal point. Bento grids are one option.
- Translate references into concrete layout, typography, color, material and safe-area decisions.
- Preserve editable text, shapes and data at the agreed depth, using an available production backend.
- Handle scoped revisions, template fills, image-to-editable reconstruction, optional motion and production handoffs.
- Inspect the exported file and distinguish package checks, actual rendering, target-editor reopen and slideshow testing.

These are workflow instructions and supporting tools, not a promise of flawless design or a bundled standalone slide-generation engine.

## Workflow

**Goal alignment → requirements research → content and source verification → written outline → digital sticky-note grouping → text-and-block planning deck → visual design → production → real-file acceptance and delivery.**

The nodes can iterate. Existing work enters at the relevant stage. A node does not automatically require its own file or a new approval. A planning deck contains real text and neutral blocks; a visual design adds the final graphic treatment; the production deck carries the requested editable objects.

## Repository contents

| Path | Purpose |
| --- | --- |
| `skills/easy-for-ppt/` | Complete core skill: nine references, five audit/test scripts, native resources, scenarios and UI metadata |
| `skills/warriors-work-principles/` | Research, design judgment, execution and evidence-based review |
| `skills/visual-task-gate/` | Visual task classification, routing and inspection |
| `skills/pinterest-reference-design/` | Visual reference research and transfer; Pinterest is one possible source |
| `docs/` | English/Chinese usage, workflow, dependencies, provenance and search index |
| `examples/showcase/` | Original-design and branded Chinese/English PPTX, PDF, previews, build source and image |

All 21 files from the four original custom source modules are accounted for in the historical [1.0 source manifest](docs/source-manifest.json). That publication changed naming, portable host routing and supplemental documentation. The [1.1 update record](docs/UPGRADE-20261105.md) and [incremental manifest](docs/upgrade-manifest.20261105.json) describe the later additions; neither release selects and discards earlier workflow capabilities.

## Get started

1. Follow [installation](docs/INSTALL.md) to install the four included skills. For an external skill library, install them there and link from the host's skill directory.
2. Read the [dependency guide](docs/DEPENDENCIES.md). Provide a compatible PPTX authoring tool and renderer; image generation and proprietary host skills are not bundled.
3. Ask your assistant to use `$easy-for-ppt` and provide the brief or existing deck. A useful brief names the audience, goal, source material, output, target editor and editing depth.

Example requests:

```text
Use $easy-for-ppt to turn this brief into a 16:9 editable presentation.
First organize the content into an outline, page-level groups and a planning
deck. Then develop a visual direction and produce the final PPTX.
Keep figures and source wording accurate. Inspect the real exported file.
```

```text
Use $easy-for-ppt to revise slides 3 and 6 of this existing deck.
Keep the agreed visual direction and unrelated objects. Check changed figures,
dependent conclusions, wrapping and actual rendered pages.
```

## Rebuild the showcase

Requires Node.js and PptxGenJS. The paper-art asset is included; no image-generation call or API key is needed to rebuild it.

```bash
npm install
npm run showcase:zh
npm run showcase:en
```

To run the existing audit-script tests, install `requirements.txt` and run:

```bash
python3 -m pip install -r requirements.txt
python3 skills/easy-for-ppt/scripts/test_slide_audits.py
```

The scenario JSON is a set of evaluation inputs, not evidence that an LLM behavioral evaluation has been run.

## Scope, provenance and availability

The original core rules are primarily Chinese; the complete user-facing workflow and usage guide are provided in both English and Chinese. The assistant should respond in the user's requested language. External tools, model availability, fonts and editor support depend on the host environment. Package success does not prove visual quality or native-editor compatibility.

See [provenance](docs/PROVENANCE.md) for authorship and reference boundaries, [dependencies](docs/DEPENDENCIES.md) for included/external components, and [verification](docs/VERIFICATION.md) for tested and untested behavior. No new redistribution license is imposed by this publication; public availability alone does not grant an additional license. Third-party tools retain their own terms.

## Search keywords

**English:** AI presentation workflow, PowerPoint, PPT, PPTX, editable slides, presentation planning, slide design, content-first design, digital sticky notes, Bento Grid, typography, visual references, quality assurance, Codex skill.

**中文：** AI PPT 工作流、演示文稿、可编辑 PPT、内容策划、文字大纲、数字便签、策划稿、视觉设计、字体排版、便当网格、参考复现、党校 PPT、实际渲染、交付验收。See the [bilingual index](docs/KEYWORDS.md) for direct links.
