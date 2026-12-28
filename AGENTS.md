# Qi

个人 AI 工具配置中心。环境配置（skills / 全局指令 / MCP 的安装与月度更新）见 [SETUP.md](SETUP.md)，人读的介绍见 [README.md](README.md)。

## Agent skills

### Issue tracker

Issues are local markdown files under `.scratch/<feature-slug>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical triage roles, label strings equal to role names. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` plus `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Prompt library

用户的常用提示词收藏在 `prompts/`（一条一文件，用途见各文件头部；用户说「用我那个 XX 提示词」时去这里找）。收录规则与条目模板见 `prompts/README.md`。

工作六步法（我和 AI 协作的六步，各带一段提示词）不在 `prompts/` 里，在 [docs/work-six-steps.html](docs/work-six-steps.html)：用户说「用六步法第几步」「那个探索提示词」时去那里找。**那一页正文一字不动，任何 agent 都不许改它**，要改只能用户亲手改。改过之后 `python tools/test-build-dashboard.py` 会因为指纹对不上变红：确认是用户本人改的，再把测试里的 `SIX_SHA256` 换成新值。

## 技能速查

用户问「有哪些技能、该用哪个、某个技能怎么用」时，先读 [docs/skills-guide.md](docs/skills-guide.md)。这里的「技能」指进货单里的一行（mattpocock 全集算一个），它内部自带的叫「子技能」，术语见 [GLOSSARY.md](GLOSSARY.md)。要补一条时：内容以技能作者在 GitHub 上的介绍为准并附链接，格式照文件里现有的条目，写大白话、不超字数（干什么 30 字、什么时候用 40 字、子技能 25 字）；不要按某台机器上的安装状态来写。单个技能内部的顺序写在该技能的「常规顺序」「遇到」下，多个技能怎么串写 [docs/workflows.md](docs/workflows.md)。改完跑 `python tools/test-build-dashboard.py`。

## 产品事实

产品事实（谁在用、要解决什么、哪些约束不能动）记在 [PRODUCT.md](PRODUCT.md)，设计工具 impeccable 每次开工先读它；`.impeccable/config.json` 是该工具在本项目的设置。决策和规划仍以 `tasks/todo.md`、`docs/adr/` 为准：已确认的决策改变了产品事实时，回头把 PRODUCT.md 改到一致，不另起一份。
