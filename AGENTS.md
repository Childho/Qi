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

## 技能速查

用户问「有哪些技能、该用哪个、某个技能怎么用」时，先读 [docs/skills-guide.md](docs/skills-guide.md)（逐技能：干什么、什么时候用、例句），再看 [docs/workflows.md](docs/workflows.md)（技能怎么串起来用）。要补一条说明时，以技能作者在 GitHub 上的介绍为准并附链接，格式照文件里现有的条目；不要按某台机器上的安装状态来写。
