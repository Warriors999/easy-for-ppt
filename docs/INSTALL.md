# Installation / 安装

## English

Clone this repository, then install the four folders under `skills/` in your agent's skill directory. Do not overwrite existing skills without comparing versions. For a standard Codex installation:

```bash
git clone https://github.com/Warriors999/easy-for-ppt.git
cd easy-for-ppt
mkdir -p "$HOME/.codex/skills"
for skill in easy-for-ppt warriors-work-principles visual-task-gate pinterest-reference-design; do
  if [ -e "$HOME/.codex/skills/$skill" ] || [ -L "$HOME/.codex/skills/$skill" ]; then
    echo "Existing entry; compare before updating: $skill"
  else
    ln -s "$PWD/skills/$skill" "$HOME/.codex/skills/$skill"
  fi
done
```

If your environment requires an external skill library, place the real folders there and link to those locations. Keep the external volume mounted. The author's local setup uses a Chinese category library and its own ingest/re-read tools; these tools are host maintenance dependencies, not part of the portable workflow.

Restart/reload skill discovery as your host requires. Invoke `$easy-for-ppt`. Follow your host's live instructions; if `~/.codex/AGENTS.md` is absent, use the host's equivalent instructions and the bundled skill, without creating or copying the author's private configuration.

The historical name `ppt-design-collaboration` is retained as a compatibility link on the author's machine. New installations should use `easy-for-ppt`.

Install a PPTX backend and renderer separately as described in [dependencies](DEPENDENCIES.md). The showcase build only requires Node.js and `npm install`; it reuses the included image. Python audit scripts require Python 3.10+ and Pillow. Image APIs are optional and need their own configuration; no credentials are included.

## 中文

克隆后，将 `skills/` 下四个目录安装到助手的技能目录。已有同名技能先比较版本，不盲目覆盖。上面的命令在默认 Codex 目录创建符号链接，遇现有目录或断链会跳过并提示。

使用外置分类库时，将实体文件放入外置库，再从技能入口创建链接，使用时保持外置盘挂载。作者本机的入库、索引和重读工具属于环境维护设施，不要求其他用户安装相同目录。

按宿主要求刷新技能列表，调用 `$easy-for-ppt`。本机没有 `~/.codex/AGENTS.md` 时遵循对应宿主指令及技能，不复制作者私人配置。旧名在作者本机保留兼容入口，新安装使用新名。

PPTX 制作工具、渲染器、可选图像服务见[依赖说明](DEPENDENCIES.md)。展示 PPT 的构建需要 Node.js 和 `npm install`，使用已有图片无需再次生图；检查脚本需要 Python 3.10+ 与 Pillow。无凭据随仓库分发。
