# Qi — 个人 AI 工具配置中心

> 🤖 **AI Agent 请先读 [SETUP.md](SETUP.md)**：按其指令把本仓库的配置安装到当前环境。

这是我的 AI 工作环境集中配置仓库：skills、全局指令母版、MCP 模板。换电脑、换 harness（AI 编程工具外壳）时，克隆本仓库并对 AI 说一句话即可完成配置。

## 新机器怎么用（3 步）

1. `git clone https://github.com/Childho/Qi`（任何位置）
2. 对你正在用的 AI 工具说：
   > 阅读 `<克隆路径>/SETUP.md`，按它的说明把我的环境配置好。
3. 按提示补填 API key（密钥只进本机，永不入库）。

## 仓库结构

| 路径 | 作用 |
|---|---|
| `SETUP.md` | 给 AI 的安装指令（唯一真源） |
| `global/AGENTS.md` | 用户级通用全局指令的唯一母版，换机恢复时使用；资产面板的「核心提示词」可查看和复制 |
| `skills/` | 我自己的 skills。**目录即收录清单**：在即收录，不在即未收录 |
| `plugins/` | 我自己的插件源码：DSH 插件包 + ZCode 桌面插件（zcode-tempo）。**目录即收录清单**，同 `skills/`。安装见 SETUP.md 第 5 步 |
| `plugins/third-party.md` | DSH 第三方插件进货单（来源 + 版本 + 已验证 DSH 版本，内容不入库） |
| `third-party.md` | 第三方 skills 进货单（来源 + 版本，内容不入库） |
| `prompts/` | 我常用的提示词收藏（纯文本）。**目录即收录清单**，一条一文件，规则见 [prompts/README.md](prompts/README.md) |
| `mcp/mcp.template.json` | MCP 配置模板（密钥一律占位符） |
| `tools/` | 平台参考脚本（如 Windows 安装脚本）与 dashboard 生成器（`build-dashboard.py` 扫描仓库生成根目录 `dashboard.html` 资产面板，生成物不入库）；`test-build-dashboard.py` 是生成器的自测，改生成器、速查文件格式或工作六步法那一页后跑一遍；它还存着 `docs/work-six-steps.html` 的指纹，那一页被改过会变红 |
| `docs/workflows.md` | 跨技能的串法：多个技能怎么接着用（场景 × 推荐 Flow），会画进资产面板里相关技能的使用详情；表下面是逐条的展开说明，给人读 |
| `docs/skills-guide.md` | 技能速查：每个技能一句话，点开看什么时候用、怎么说、按什么顺序用，子技能各一句话。内容以作者在 GitHub 上的介绍为准，是资产面板「技能」板块的来源 |
| `docs/work-six-steps.html` | 工作六步法：原样收录的一页方法论（我和 AI 协作的六步，各带一段提示词）。**正文一字不动，只由仓库所有者亲手改**。是资产面板「工作六步法」板块的来源：生成器只取它的文字，按原顺序排，按钮、目录、页脚不带 |
| `GLOSSARY.md` | 项目术语：技能、子技能、使用详情、进货单、收录、工作六步法 |
| `PRODUCT.md` | 产品事实卡（谁在用、要解决什么、哪些约束不能动），设计工具 impeccable 读它，它在本项目的设置在 `.impeccable/`；决策和规划仍以 `tasks/todo.md`、`docs/adr/` 为准 |
| `docs/agents/` | 本仓库的 agent 工作约定 |

## 查看资产面板

在仓库根目录运行 `python tools/build-dashboard.py`，然后双击 `dashboard.html`。首屏是一条按类型分段的资产条（技能｜插件｜提示词｜工作六步法｜MCP 模板），点一段跳到那一类清单；右上角的日期章记着这份快照是哪天生成的。快捷目录可跳到各类清单，常用提示词可直接复制，核心提示词可展开查看或复制。「工作六步法」是原样收录的一页方法论：提示词可直接复制，六步一步一行、行上就能复制，点开看格言、提示词全文和说明。「技能」板块是全部技能的清单，点一行展开使用详情：什么时候用、怎么说、按什么顺序用；点流程里的技能名会跳到它那一行。情况多、子技能多的技能，这两块在详情里先收起，点开再看。

## 维护规则

- **收录**：skill 先在本机试用，认可后手动拷入 `skills/` 并提交。仓库不做自动回流。自研 skill 若在独立 GitHub 仓库开发（如 [Childho/less-is-more](https://github.com/Childho/less-is-more)），Qi 只归档其 `skills/<name>/` 子树，回流以该仓库为准，同走《插件同步流程》。
- **DSH 插件**：在各项目里开发并装进本机 profile（DSH 是 DeepSeek Harness 的缩写，AI 工具外壳）。认可后源码入 `plugins/`（自研）或记一行进 `plugins/third-party.md`（第三方）。定期回流：月度任务自动兜底，或随时对 AI 说「按 Qi 的《插件同步流程》执行」；新插件只报告待审，不自动入库。
- **ZCode 桌面插件**：zcode-tempo 在独立仓库（[Childho/zcode-tempo](https://github.com/Childho/zcode-tempo)）开发发布，Qi 只归档其发布版到 `plugins/zcode-tempo/`，回流以该仓库为准，安装见 SETUP.md 第 5.2 节。
- **提示词**：只收实际在用的，一条一文件入 `prompts/`（模板见 [prompts/README.md](prompts/README.md)），不常用即删。提示词是纯文本、无执行风险，**豁免**"第三方内容不入库"：外部来源可直接入库，但条目内标一行出处（第三方代码/工具仍走进货单）。
- **第三方更新**：每月由定时任务触发 `SETUP.md` 的《月度更新流程》，自动开 PR，人工审阅合并。
- **技能速查**：`docs/skills-guide.md` 只收 `skills/` 和进货单里的技能，一个技能一条（进货单里的一行算一个，它自带的叫子技能，用 `####` 挂在下面）。新收录一个技能时补一条，生成器会和进货单逐一对账，缺了不出面板。写法以作者在 GitHub 上的介绍为准并附链接，大白话、写短：干什么不超过 30 字、什么时候用不超过 40 字、子技能不超过 25 字。单个技能内部的顺序写在该技能的「常规顺序」「遇到」下，多个技能怎么串记在 `docs/workflows.md`。
- **工作六步法**：`docs/work-six-steps.html` 原样收录，正文一字不动，要改只能仓库所有者亲手改。自测里存着它的指纹，改过就变红：确认是本人改的，再把 `tools/test-build-dashboard.py` 里的 `SIX_SHA256` 换成报错里给的新值。页面结构大改时生成器会报错指出哪里读不出来，不出面板。
- **安全红线**：任何 API key / token 不入库，模板只存占位符，密钥仅存在于本机配置。

人读的工作约定见 [AGENTS.md](AGENTS.md)。
