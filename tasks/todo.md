# Qi — 项目规划与待办

## 项目定位

个人 AI 工具配置中心：skills 进货单 + 全局指令母版 + MCP 模板。公开仓库 https://github.com/Childho/Qi 。
新机器/新 harness 使用方式见 README.md；安装逻辑的唯一真源是 SETUP.md。

## 核心架构决策（2026-11-10 定，grilling 15 项）

1. 公开仓库；2. 不做 harness 适配（AI 读 SETUP.md 自主安装）；3. 单向、人工策展，不自动回流；
4. Agent 驱动；5. 密钥永不入库（模板占位符）；6. 白名单精选；7. 说明书平台无关；
8. Qi 即上传主体；9. 第三方只存来源+版本；10. 范围仅 skills + 全局 AGENTS.md + MCP 模板；
11. 入口三层分工 README → SETUP.md → 根 AGENTS.md；12. 月度更新=本机定时任务 + 开 PR 人工合并；
13. 白名单由用户亲自维护；14. AGENTS.md 原文入库不脱敏；15. MCP 只收 MiniMax / MiniMax-Media / rea。

## DSH 插件模块决策（2026-11-21 定，grilling 9 项）

1. 分层收录：自研源码入 `plugins/`（目录即清单），第三方只记 `plugins/third-party.md` 进货单；
2. **分布开发**：插件在任何项目里开发、装进 profile，Qi 是归档不是母本（skills 的"不回流"在此放宽为定期回流）；
3. 回流方向 profile → Qi，项目侧覆盖 Qi 侧，PR 人工兜底；Qi 版本更高时不覆盖、标冲突；
4. 触发双入口：月度任务自动兜底 + 随时一句话手动执行《插件同步流程》（SETUP.md）；
5. 新插件只报告待审，不自动入库；6. 密钥占位符红线不变；
7. 版本兼容：自研插件 package.json 记 `dsh.compatibility.dshReleases`，第三方清单记已验证 DSH 版本；
8. 同步信号：各 profile `package.json` 的 `dsh.profile.bundles` 数组（忽略 `@deepseek-ai/` 内置）；
9. 首批收录：karlo-calm（源码）+ dsh-qqbot@0.5.5（清单）。

## 插件模块扩展决策（2026-11-28 定，用户直接点名，未走 grilling）

1. `plugins/` 从「仅 DSH 插件包」扩展为「DSH 插件包 + 独立仓库插件」：无 package.json、自带安装器的桌面端插件也可收录，「目录即收录清单」不变；
2. 首个独立仓库插件：zcode-tempo（https://github.com/Childho/zcode-tempo ，ZCode 桌面测速 + 三击草稿增强 + 下一条消息预测），归档其发布仓库 HEAD，不用 submodule；
3. 独立仓库插件的回流母本 = 其 GitHub 发布仓库（`git archive` 覆盖、保持 LF，不走 DSH profile 遍历），落点：SETUP.md《插件同步流程》第 3 步、安装第 5.2 节；安装属侵入式修改（app.asar），执行前须向用户确认。

## 提示词模块决策（2026-11-21 定，grilling 三轮 12 问）

1. 定位**纯复用工具箱**：只收正在用的，不常用即删（删除=删文件）；不为学习拆解/永久归档/分享设计；
2. 用户亲自存入与策展：无批量导入、无收录自动化；空库起步，不留示例条目；
3. 小规模刻意为之：平铺无分类子目录、无索引页、无 frontmatter 元数据体系；
4. 一条一文件：英文 kebab-case 文件名 + 文件内中文标题，目录即收录清单（同 skills/）；
5. 条目结构：三行头部（标题 / 用途 / 可选来源）+ 分隔线 + 正文；**分隔线以下=复制区**，正文不包 code fence；
6. **外部内容模块级豁免**：提示词纯文本无执行风险，直接入库；外部来源标一行出处（第三方代码/工具仍守进货单铁律）；
7. 人+agent 双消费：agent 入口 = 根 AGENTS.md 的 Prompt library 指路小节；
8. 挂接最小化：根 README 结构图+维护规则各一行；不动 SETUP.md（非安装项）、不涉及 third-party.md、不走 .scratch 流程；
9. 与 global/AGENTS.md 互不干涉：提示词按需复用，不全局注入；
10. 收录标准：只收实际用过且有效的；外部条目必须标出处；每条必有一行用途说明。

## Dashboard 模块决策（2026-11-21 定，grilling 两轮 11 问）

1. 原始命题「DSH 插件工作面板」被推翻：真实诉求是「可视化 dashboard，载体不限」→ 独立静态快照（备选与否决理由见 `docs/adr/0001`）；
2. `tools/build-dashboard.py`（Python 标准库，零依赖）扫描仓库 → 数据内嵌生成根目录 `dashboard.html`，双击即开；生成物不入库（.gitignore），重生成 = 重跑脚本；
3. 数据源仅 Qi 仓库，八板块：自研/第三方 skills、自研/第三方 plugins、prompts、核心提示词、MCP 模板、todo 规划 + 顶部统计条；不读本机 `~/.dsh`、`~/.agents` 安装态；
4. 健康度 = 时间视角（git 最后变更距今天数），无红绿灯；上游版本核对归月度流程，dashboard 不联网不越界；
5. 刷新 = 手动重跑兜底 + 月度更新流程末尾顺带重生成（已写入 SETUP.md 第 7 步）；不用 git hook（本机态、不提交的改动照样过期）；
6. 视觉与交互以 [ADR-0001](../docs/adr/0001-dashboard-static-snapshot.md) 为准。2026-11-24 重做资产总览、快捷目录和宽窄屏清单；2026-12-05 评审后精修；2026-12-07 首屏改版（通栏资产条、日期章，见 ADR 第 6 条）。
7. 2026-12-28 新增「工作六步法」板块（grilling 三轮后用户定）：数据源是原样收录的一页 `docs/work-six-steps.html`，**正文一字不动，只由用户亲手改**，自测里存着它的指纹；不重复抄进 `prompts/`，根 AGENTS.md 的 Prompt library 指过去；面板自己排版（提示词框可复制、六步一行一步、行上复制、点开看全文），不整页嵌入；资产条新开一类、按步数计，板块排在「核心提示词」后、MCP 前；不另起 ADR，在 ADR-0001 第 2、6 条带日期补记。

## 技能板块决策（2026-12-05 定；首版经 grilling 21 问做出，用户看过后否决，当天重做为二版）

1. 首版（独立的「技能速查」板块 + 流程条 + 场景按钮 + 搜索 + 37 张长卡片）被用户否决：想要的不是这个，而是「点每个技能，进入它的使用详情」，而且读起来成本高。教训见 lessons.md；
2. **「技能」= 进货单里的一行**（mattpocock 全集算一个），它内部自带的叫「子技能」。术语进 `GLOSSARY.md`；
3. 三个技能板块合成一个「技能」：技能按用途分组排成清单，每行一句话，点一行原地展开使用详情（同时只开一个，原生 details）。进货单原文、逐技能的变更时间不再展示；
4. 使用详情只留：什么时候用、怎么说、常规顺序、遇到什么情况、和其他技能搭配、子技能一句话、作者介绍。内容仍以作者介绍为准，大白话，字数由生成器卡死（30 / 40 / 25 字）；
5. 生成器和进货单逐一对账：`skills/` 和进货单里的每个技能都要有条目，每条也要对应收录的某个技能，对不上不出面板；
6. `docs/skills-guide.md` 记技能、子技能和单个技能内部的顺序；`docs/workflows.md` 只记跨技能的串法；
7. 明确不做：触发方式标签、按本机安装态查漏、使用统计、看技能原文、复制按钮、`prompts/` 和 MCP 进技能板块、搜索（11 行用不着）；
8. 挂接：ADR-0001 第 2、7 条改写；README、根 AGENTS.md、进货单指路同步；不动 SETUP.md。
9. 2026-12-05 补定（用户直接点名）：进货单「设计类」的第三个技能是 `impeccable`（pbakaus/impeccable）。nutlope/hallmark 是 2026-11-10 认错来源后装上的替代品，停用。

## 当前阶段

✅ 已上线（2026-11-10，main 已推送）。

## 待办 / 后续方向

- [ ] **新机器表验**：换机时首次按 SETUP.md 走一遍，暴露说明书盲区并回写修正。2026-12-02 在 macOS + ZCode 上跑过第 1–2 步（见 progress.md），盲区三处：进货单安装名与上游脱节（当时按上游回写，2026-12-05 查明是认错了来源，已改回 pbakaus/impeccable）；SETUP 的「克隆上游仓库」对大仓库在本机网络下走不通，缺替代取法；ZCode 上办公四件套会覆盖官方内置插件，SETUP 未写明默认装不装。后两处待定。
- [ ] **插件同步流程首跑观察**：首次（手动或月度触发）执行《插件同步流程》后，检查 profile 遍历、link 母本定位、PR 流程是否顺畅。
- [ ] **插件装机表验**：换机时按 SETUP.md 第 5 步从 `plugins/` 目录 `install_bundle`，验证 karlo-calm 在新 profile 上可用（本次未实际从 Qi 目录重装，装的是开发母本 link）；zcode-tempo 的 Windows 侧仍待换机表验。本机 macOS 已恢复官方更新，增强版已备份，见 2026-12-01 进展。
- [ ] **月度更新首跑观察**：首次定时任务触发后，检查 PR 流程是否顺畅（尤其非 gh 环境的手动开 PR 退化路径）。
- [ ] **首次月度定时任务尚未建立**：需在本机（Qi 仓库所在 workspace）按 SETUP.md 第 5 步建每月自动化。
- [ ] **同步流程 skill 回流首跑观察**：《插件同步流程》第 4 步（独立仓库 skill，less-is-more）首次执行时验证子树覆盖与分支归属是否顺畅。
- [ ] 进货单目前 6 组；`~/.agents/skills` 里还有 30+ 未溯源的第三方 skill（feishu 全家桶、股票分析、电商类等），用户未点名收录，待其试用认可后补入 third-party.md。
- [ ] **技能清单二版待用户过目**：11 个技能、50 个子技能的一句话，和 mattpocock 的 8 条「遇到」、impeccable 的 6 条「遇到」，是照作者介绍和原来的 workflows 笔记重写的，没有逐条经用户确认；「怎么说」例句只有 `pdf` 是作者给过的。看完面板有不对的直接说。
- [ ] **macOS 那台卸载 hallmark、补装或更新 impeccable**：2026-12-05 进货单停用 hallmark，来源改回 pbakaus/impeccable。macOS 的 `~/.zcode/skills/hallmark` 按收录规则在下次月度更新时卸载；那台装没装过 impeccable 没核对过，补装前先查，装了也要更到 4.13.1（取法见进货单该行，Windows 上的做法见当日进展）。Windows 这台没装过 hallmark，无需卸载；impeccable 已于当天从 4.8.0 更新到 4.13.1。
- [ ] **已装但不在技能清单里的 15 个技能去留**（清单范围跟随进货单，这些不在进货单里）：mattpocock 的 `in-progress` 类 7 个（chief-of-staff、claude-handoff、loop-me、setup-ts-deep-modules、writing-beats、writing-fragments、writing-shape，上游说明「会随时变或消失」）、`misc` 类 4 个（git-guardrails-claude-code、migrate-to-shoehorn、scaffold-exercises、setup-pre-commit）、已归档的 resolving-merge-conflicts（上游 v1.3.0 移出，无替代品）、来源不在进货单的 3 个（agent-reach、apple-reminders、ima-skill）。想收哪个，先按规则进进货单，再补一条速查。
- [ ] 首屏改版后没做的三个方向待定：③ 展开动效、⑤ 清单的账本感、⑥「按装机步骤看」的视角。（改版本体 2026-12-07 落进生成器——通栏资产条、日期章、「怎么说」引言条、标题改「资产面板」、相对时间按打开面板时间算；12-08 用户确认收尾、改动提交推送，仓库外临时残留同日清空。设计定稿见 ADR 第 6 条，过程见 progress.md。）
- [ ] **`prompts/` 里和工作六步法相近的条目怎么摆**：`cross-domain-analogy`（跨领域同构核查）和六步法第一步「探索」方向相近，`first-principles-explain`、`problem-definition-check` 和第二步「聚焦」沾边。文字不同、不是重复，2026-12-28 收录六步法时没动它们。按「只收正在用的」的规矩，是并存还是只留一处，待用户定。
- [ ] **`gpt-taste` 是否收录**：用户 2026-12-05 点名要用它。它是 taste 系列做落地页的经典款，和面板「零依赖、不联网、无脚本可用」的决策冲突，这次只借了它的通用纪律，没装也没进进货单。
- [ ] **评审提出的三个待议问题**：「变更 今天」的朱砂高亮要不要在首屏「仓库最近提交」旁边统一；要不要给「装机核对」这个场景单独一个入口；「不做搜索」的边界（现在 50 个子技能）要不要现在写进 ADR。
- [ ] **设计六步招式待用户过目**：2026-12-07 把三个设计技能的六步流程写进 `docs/workflows.md`（场景表一行进面板，表下是逐步的展开说明），每步说法都对照过作者原文，改了草稿里五处（见 progress.md 当日进展）。待定两件：(1) 第 2→3 步的分工——`design-taste-frontend` 自己发牌定方向，第 2 步只能带进去配色和字体，这是整条流程最弱的一环；备选是拆成两条各五步（官网只走 `design-taste-frontend`，工作界面只走 `frontend-design`）。先用一个真实项目跑一遍再定。(2) 后台、面板这类工作界面不在这一条里，要不要单独补一条。
- [ ] **本机 `frontend-design` 不是进货单登记的那个**：2026-12-07 查明，Windows 这台的 `~/.agents/skills/frontend-design-3-0.1.0/` 是技能市场装的同名转载（带市场的 `_meta.json`，slug `frontend-design-3`，2026-02-12 发布），正文和 anthropics/skills 历史上四版都对不上。按 SETUP.md 应该从官方仓库取 `skills/frontend-design/`。去留待用户定；macOS 那台没查。速查和这次的六步都是按官方版写的。
- [ ] **`taste` 本机落后上游**：Windows 这台 2026-11-02 装的是 v2，上游 2026-11-07 发了 2.5.1，流程重写（改成「发牌，不凭品味挑」，加了收尾闸门），说明里的适用范围是公司网站类页面（官网、产品页、店铺、酒店等），不再提仪表盘这类工作界面。等月度更新带上后，看速查里它的两句话要不要跟着改；macOS 那台没查。
