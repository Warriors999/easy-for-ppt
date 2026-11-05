# Dependencies / 依赖边界

## Bundled custom workflow / 已包含的定制工作流

`easy-for-ppt`, `warriors-work-principles`, `visual-task-gate` and `pinterest-reference-design` are included in full. No file from these four source modules was omitted. The original evaluation scenarios and unit tests are preserved.

四个模块完整收录，主技能及配套定制规则的原始文件均有清单。场景评测输入与脚本测试保留；存在评测文件不代表已运行模型评测。

## External execution capabilities / 外部执行能力

| Capability | Possible tools or skills | Requirement |
| --- | --- | --- |
| Editable PPTX production | PptxGenJS, python-pptx, an available presentation/Office tool | At least one real backend for deck production; PptxGenJS is used by the included example. |
| Real-file rendering | LibreOffice, PowerPoint or another compatible presentation engine | Needed to claim visual verification in that engine. |
| Target-editor compatibility | Requested PowerPoint/WPS/etc. version | Open/save/reopen testing is separate from rendering. |
| Image creation/editing | Host built-in image tool or an explicitly configured provider | Optional; follow [image routing](IMAGE-ROUTING.md). |
| Reference research | Available search/browser tools | Inspect actual references when visual judgment requires them. |
| Native app editing | Available app connector or reliable native-file tooling | Confirm real write/export capability before promising native objects. |

The original workflow can collaborate with installed `pptx`, `presentations`, `genoffice`, `pptx-slide-specification`, `pptx-deck-context`, `pptx-visual-assets`, `pptx-quality-gates`, `pptx-reference-deck-analysis`, vision and image skills. These names are conditional integration points, not proof of availability. Their independent implementations, licenses, large resource packs, API settings and applications are not redistributed here. PPT Master is not bundled or required by this snapshot.

上述名称是已有工作流的按需协作入口，不代表安装本项目就自动拥有所有工具。第三方技能与软件单独安装、遵守各自条款。本仓库包含完整的定制工作方法及辅助脚本；它不是离线打包所有商业软件、模型与第三方引擎的应用。

## Host routing precedence / 宿主路由优先级

The source snapshot preserves historical image-route wording. The public package includes the current capability-first routing policy in [IMAGE-ROUTING.md](IMAGE-ROUTING.md), referenced from the relevant skill entrypoints. Explicit user choice and current host rules take precedence. No authentication configuration is changed by installing this workflow.

原始文件中的旧图片默认路线仍可追溯；当前能力优先规则由附带规范明确补充，并从相关入口链接。当前用户选择与宿主规则优先，安装不改变认证配置。
