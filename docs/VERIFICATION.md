# Verification record / 验证记录

Historical publication: **Easy for PPT 1.0.0**, 2026-11-05. This record describes the published snapshot, not every possible output of the workflow.

## English

| Check | Observed result |
| --- | --- |
| Source completeness | All 21 files from the four custom modules are listed in `source-manifest.json`; every published SHA-256 matched the file. The renamed core contains all 14 original files. |
| Original artifact preservation | `original-workflow-showcase.zh-CN.pptx` preserves the supplied showcase content, layout and assets. Only three image-description metadata attributes containing local file paths were replaced; source/publication hashes and affected parts are recorded in `showcase-provenance.json`. |
| Core skill structure | The installed skill-creator validator accepted the renamed core skill. This validates metadata/structure rather than model behavior. |
| Existing script tests | All 5 tests in `test_slide_audits.py` passed. No LLM evaluation or paid image generation was run for this publication. |
| Bilingual build | Both editions were built with PptxGenJS 4.0.1. The package lock records the example’s Node dependency tree. |
| File structure | Each published deck has 10 slides on a 16:9 wide canvas. ZIP integrity checks passed; no external file relationships were found. |
| Text fidelity | Both decks passed exact text comparison against the original Chinese content plus documented branding changes, using the translation map for English. Each has 163 native text shapes. The English slide XML has no remaining Chinese text. See the expected-text and audit JSON files in `examples/showcase/`. |
| Fonts | Slide text explicitly declares Heiti SC in Chinese and Arial in English. Real PDF output embeds STHeitiSC-Medium and Arial/Arial-BoldMT subsets respectively. Font names alone were not treated as proof of rendering. |
| Actual rendering | Both final PPTX files were rendered by LibreOffice to PDF, then rasterized by Poppler. All 20 pages were reviewed in contact sheets, with full-size checks of representative text/diagram/image pages. The previews are montages of actual rendered pages. |
| Visual corrections | Fixed Chinese missing glyphs by loading existing system fonts through a task-local fontconfig file; shortened English slide-3 labels; replaced the disconnected cycle outline and shortened slide-7’s accent line. Final affected pages were rendered again. The original deck is preserved separately. |
| Publication hygiene | Common credential-token patterns and personal absolute filesystem paths were checked in publishable text files. No matching credentials or private absolute paths were found. Local backups, renderer scratch files, caches and configuration are excluded from Git. |

### Reproduce the package checks

```bash
npm ci
npm run showcase:zh
npm run showcase:en
python3 -m pip install -r requirements.txt
python3 skills/easy-for-ppt/scripts/test_slide_audits.py
python3 skills/easy-for-ppt/scripts/pptx-content-audit.py \
  examples/showcase/Easy-for-PPT-showcase.en-US.pptx \
  --expected-text examples/showcase/expected-text.en-US.json --allowed-font Arial
```

Use Heiti SC and the Chinese expected-text file to audit the Chinese edition. The exact-text files were derived from the preserved original deck with the documented substitutions, rather than copied from the generated result.

For visual verification, install a compatible LibreOffice and Poppler and make the required fonts available, then convert the actual PPTX to PDF and rasterize it. Some packaged macOS headless engines need an explicit fontconfig file pointing at the system font directories and a writable cache; a successful export with square glyphs is a failed visual result. Font files themselves are not bundled.

### Not established by this release

- PowerPoint/WPS open, edit, save and reopen on a specific version have not been tested for these publication editions.
- Slideshow playback, animation triggers, projection at venue distance and cross-platform font fallback have not been tested. The showcase is static and does not demonstrate motion.
- The example demonstrates a single visual direction; it is not proof that all branches or scenarios perform equally well.
- The retained evaluation-scenario JSON has not been run as a model benchmark. Passing scripts and package checks do not establish aesthetic quality or universal correctness.

## 中文

本次保留四个定制模块共 **21 个原始文件**，其中主技能为 **14 个文件**；逐项校验发布 SHA-256。原始中文能力展示 PPT 保留此前文件的内容、版式和素材，仅清理三处图片描述中的本机绝对路径；原始与发布文件哈希及修改位置可查。另附更新名称的中英文两版。

主技能结构校验通过；已有 5 个脚本测试全部通过。未调用付费生图、未运行模型行为评测。两份新版 PPT 使用 PptxGenJS 4.0.1 构建，均为 16:9、10 页、163 个原生文字对象；包检查通过且没有外部文件关系。中英文都通过对原稿文字与已登记更名/翻译内容的精确比对，英文页面无残留中文。

两版最终 PPTX 均经过 LibreOffice 实际渲染，再由 Poppler 输出逐页图片；查看全部 20 页总览，并检查代表页原尺寸。中文实际使用并嵌入 STHeitiSC-Medium 子集，英文使用 Arial/Arial-BoldMT 子集。曾发现中文缺字、英文第三页标签拥挤、第七页装饰线靠近标题等问题，修正后重新渲染。循环图轮廓也作了小修，原始 PPT 的页面内容与版式不受影响。

常见凭据模式与私人绝对路径扫描未发现命中；本机备份、缓存与临时字体配置均排除在 Git 外。仓库中的来源清单、逐字比对源文件、审计 JSON、PDF 与预览可供核对。

**仍未验证：** 指定版本 PowerPoint/WPS 的打开编辑、保存重开；现场投影与放映；动画与跨平台字体替换。展示稿为静态样稿，不能当作动效能力证明。此次校验不代表所有场景与分支均经实测，也不把脚本通过等同于审美合格。

## Local 1.1 update / 本机 1.1 更新

The 1.0 record above remains historical. Current additions, exercised resources and limitations are recorded in [UPGRADE-20261105.md](UPGRADE-20261105.md). 上述记录对应 1.0 历史发布，不能自动代表新增资源的验证状态。
