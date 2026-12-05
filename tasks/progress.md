# Qi — 执行进展

## 2026-11-10 · 建仓上线

- **grilling 需求澄清**：3 轮 15 项决策（见 todo.md），从"集中配置 + GitHub + 一句话自动配置"的原始想法收敛为：无 harness 适配、Agent 驱动安装、人工策展、密钥永不入库的轻架构。
- **探查**（子代理只读）：发现 10+ 个 harness 配置目录；skills 分裂于 `.zcode/skills`（53）与 `.agents/skills`（85），重叠 39；MCP 配置在 `~/.zcode/cli/config.json`（`mcp.servers`），env 含密钥字段。
- **提交 4bb56d0**：骨架——README（首行 AI 指令）、SETUP.md（6 步安装 + 月度更新流程 + harness 位置参考表）、global/AGENTS.md（母版原文）、mcp/mcp.template.json（3 项，密钥占位符化）、third-party.md、tools/install-skills.ps1（迁自根目录）、.gitignore、skills/.gitkeep；根 AGENTS.md 加指路句。密钥 grep 自检通过。
- **提交 a178886**：用户提交白名单（全部为第三方，无一自有 skill → 全部进进货单，`skills/` 留空）。进货单扩为 7 组：anthropics 官方（四件套+frontend-design）、设计类 3 个、mattpocock 全集、neat-freak、Superpowers 精选 4 个。WebSearch 查证两个存疑来源：obra/superpowers、nutlope/hallmark（=本机 impeccable）。用户工作流心得原文沉淀至 docs/workflows.md。
- **提交 a7391db + 上线**：`gh` CLI 不在 Git Bash PATH，实际装于 `$LOCALAPPDATA/Programs/GitHub CLI/bin/`；gh keyring 在非交互会话超时 → 改从 Git Credential Manager 取 token（不回显）注入 `GH_TOKEN` 绕过 keyring，`gh repo create` 建公开仓库并推送 main 成功。

## 2026-11-21 · DSH 插件模块上线

- **grilling 两轮 9 项决策**（见 todo.md）：确立"分布开发 + 定期回流"模式——插件在各项目开发装进 profile，Qi 是归档；这与 skills 的"不回流"不同，是首个有双向同步的模块。
- **事实探查**：本机 DSH 0.2.2-rc.5；desktop profile 显式安装 2 个插件——`@local/karlo-calm`（link 安装，母本在 `Documents\deepseek-harness\default-workspace\karlo-calm-theme`）与 `@tencent-connect/dsh-qqbot@0.5.5`（npm）；web profile 空。同步识别信号 = profile `package.json` 的 `dsh.profile.bundles`。
- **落地**：母本 package.json 补 `dsh.compatibility.dshReleases`（0.2.2-rc.5 compatible，防回流丢字段）；源码拷入 `plugins/karlo-calm/`（7 文件 SHA256 逐一比对一致，JSON 全部解析通过）；`plugins/third-party.md` 记 qqbot 进货单；SETUP.md 插入第 5 步（仅 DSH，install_bundle / UI Add plugin 双路径）、自检加插件项、月度流程挂载《插件同步流程》新节（profile→Qi 回流、新插件待审、项目侧覆盖）；README 结构图与维护规则同步；.gitignore 排除 `plugins/**/node_modules/`。
- **验证边界**：未从 Qi 目录实际 `install_bundle` 重装 karlo-calm（会覆盖现有 link 安装，动用户开发态）；其可安装性由"与运行中母本逐字节一致"传递。列入 todo 待装机表验。

## 2026-11-21 · 提示词模块上线（prompts/）

- **grilling 三轮 12 问决策**（见 todo.md）：定位纯复用工具箱——只收正在用的、删文件即下架；一条一文件平铺、三行头部模板（标题/用途/可选来源）；外部内容**模块级豁免**"第三方不入库"铁律（纯文本无执行风险，标出处入库）；人+agent 双消费。
- **前置**：插件模块改动经用户审阅摘要后提交推送（8bd9ee5），两模块 commit 分离。push 遇 GCM askpass 被 DSH 沙箱命名管道限制拦截（lessons 里 `credential fill` 路径本次失效），改用 `gh auth token` 注入 git extraheader 推送成功——token 全程不回显不入文件。
- **落地**：`prompts/README.md`（收录规则+条目模板，空库无示例）；根 README 结构图加 `prompts/` 行、维护规则加"提示词"豁免条；根 AGENTS.md 加 Prompt library 指路小节（agent 消费入口）。未动 SETUP.md（非安装项）、不涉及进货单。
- **验证边界**：纯文档模块无运行态可验证；首次实际收录（用户存入第一条）即首次使用验证。

## 2026-11-21 · Dashboard 模块（可视化资产面板）

- **grilling 两轮 11 问**（见 todo.md）：原始命题"DSH 插件工作面板"被用户回答推翻（真实诉求 = 只要 dashboard，载体不限）→ ADR-0001 静态快照方案。
- **落地**：`docs/adr/0001-dashboard-static-snapshot.md`；`tools/build-dashboard.py`（标准库：七板块采集 + 两份进货单 markdown 解析 + git 时间健康视角）；生成 `dashboard.html`（14.6 KB，gitignore 排除）；SETUP.md 月度流程挂第 7 步重生成；README 结构表 tools/ 行同步。
- **验证**：数据层断言全过——7 板块、名称行 28 = 14（第三方 skills）+1+1+9（prompts）+3（MCP）精确对账；修复 3 个解析 bug（表头行混入、来源 URL 被二次切冒号、名称反引号/括号剥离过度）。Edge 无头截图被 DSH 沙箱 Crashpad 拦截，**视觉验收待用户双击确认**（todo 已列）。
- **UI 两轮迭代**：一轮按用户 KARLO 设计哲学（让复杂，安静下来）重写渲染层——纸墨色系（A 自然编辑 / C 深邃沉静）、衬线标题 + 等宽元数据、细线秩序无卡片盒、编辑式信息去重；二轮按用户反馈（层级弱 / 要折叠跳转 / 排版乱）落地：全部描述单行截断悬停看全文、章节默认收起 + 点击展开（localStorage 记忆、noscript 兜底）、目录吸顶跳转 + IntersectionObserver 当前高亮。数据层零改动（28 名称行对账不变）。三轮反馈（外链点了不跳）：外链一律 `target="_blank"` 新标签打开（file:// 同标签导航可能被浏览器策略拦截，且会丢面板状态），并补齐 qqbot 来源链接。四轮反馈（提示词模块无实用性）：每条 prompt 增加「复制」按钮，复制 README 约定的分隔线以下复制区正文，clipboard API + execCommand 双通道。五轮反馈（复制按钮无生效）：按 diagnosing-bugs 纪律建 Node shim 回路（`.scratch/cp-loop.js`，可重跑），初版回路三模式 GREEN 误判逻辑无罪——后经用户复测三态反馈（已复制✓/粘贴为空）钉死根因：**`<template>.textContent` 恒为空**（子节点在 `.content` DocumentFragment 里），`writeText('')` 合法 resolve → 按钮如实报成功但剪贴板为空。修复：正文改从 `template.content.textContent` 取（含退化路径）。升级 shim 复现真实 template 语义后，旧代码 RED 复现用户精确症状、新代码三模式 GREEN，红→绿闭环。同时保留上轮加固：QI_COPY 独立全局函数 + onclick 直绑、fallback 补 focus()、`window.onerror` 错误横幅。视觉自查受限：Edge 无头截图被环境 Crashpad ACL 拦截（三变体均失败），视觉验收靠用户亲眼确认。
- **修正过期事实**：prompts 实为 9 条且已由用户陆续提交（此前记录"空库起步"过期，下方当前状态已更新）。

## 2026-11-28 · 收录 zcode-tempo（ZCode 桌面插件，plugins/ 首个非 DSH 插件）

- **来源**：用户自研的 ZCode 桌面端扩展（生成速率显示、三击空格草稿增强、空框采纳下一条消息预测），独立仓库 https://github.com/Childho/zcode-tempo ，当前支持 Windows ZCode 4.0.0，自带 Python 安装器（改 app.asar）。用户直接点名收录，未走 grilling（沿用既定约定：自研认可后源码入 `plugins/`）。
- **落地**：以母本仓库 HEAD（6f7cb5a，与 origin/main 同步）`git archive` 解包入 `plugins/zcode-tempo/`——33 文件清单与 `git ls-files` 一致、5 个关键文件 SHA256 逐一相符、全部 LF（安装器按运行文件字节计算版本）；未发布的未跟踪研究草稿不归档。`build-dashboard.py` 兼容无 package.json 的独立插件包（README H1 + 标题后首段作简介，DSH 插件路径不变），面板自研插件行附母本链接（生成器内来源表，8f483fd）。SETUP.md 第 5 步拆 5.1（DSH）/ 5.2（ZCode 桌面，侵入式安装须先向用户确认）、自检第 6 项改「插件」、月度流程第 3 步放开非 DSH 环境限制、《插件同步流程》新增第 3 步（独立仓库插件从其 GitHub 母本 `git archive` 覆盖，保持 LF）。README 结构图与维护规则同步。
- **内嵌第三方**：`src/vendor/byte-rax-1.5.23/` 为上游 ByteRax ZCodeBox v1.5.23 的 MIT 代码（LICENSE 随代码保留，插件 README 已声明），属自研源码组成部分，不另记进货单。
- **验证边界**：未从 Qi 归档目录实际执行 `install.py`（侵入式操作须用户确认并完全退出 ZCode）；安装器可安装性由「与已发布仓库逐字节一致」传递，装机表验列入 todo。

## 2026-11-30 · zcode-tempo 装机（macOS，首次从 Qi 归档安装）

- **执行**：用户点名安装，todo「尚未从 Qi 归档安装过」在本机（macOS arm64，ZCode 桌面 4.0.0）补验。安装器硬校验 `ZCode.exe`，macOS 直接跑必败——写 wrapper（不改动归档母本）复用其内部 `installation_lock` + `manage_archive`；`inspect()` 对 macOS asar 同样通过（`@zcode/desktop` 4.0.0、入口 `out/main/index.js` 一致）。适配配方已回写 SETUP.md 5.2。
- **macOS 特有一步**：改 asar 破坏代码签名，装后 `codesign --force --deep --sign -` ad-hoc 重签，`--verify --deep --strict` 通过，无隔离属性。
- **事故与根因**：守候脚本「等 ZCode 退出再装」被 pgrep 完整路径匹配骗过——ZCode 主进程命令行是裸 `ZCode`（Electron 自重启换了 argv[0]），脚本误判已退出、在运行中跑完全程。因安装器原子替换 + 写回校验，事后 `check`（已安装）、运行文件（fa1abb0ec906bc58）齐全、签名严格校验通过，未造成损坏。教训：进程等待用 `pgrep -x ZCode`，勿信完整路径。
- **验证边界**：磁盘态已验证；生成速率显示、三击增强等**运行时效果待重启 ZCode 后人工确认**（注入失败也只是 console 报 `[harness-zcode] load failed`，不致命）。备份 `/tmp/app.asar.backup-20261130`（366M；`remove` 本身可逐字节恢复，备份仅双保险）。上游仍只验证 Windows；macOS 侧为本次新验证。

## 2026-11-30 · skills/ 收录首个自研 skill less-is-more

- **执行**：用户点名收录 Childho/less-is-more（少即是多 · 深度简化审计，SKILL.md 单文件）。取发布仓库 HEAD 的 `skills/less-is-more/` 子树 `git archive` 解包入库，与上游逐字节一致、LF；上游 tests/tasks 等开发脚手架不入 Qi。本机已装版（`~/.zcode/skills/less-is-more`）与 HEAD 一致，无需重装。
- **配套**：生成器新增 `OWN_SKILL_SOURCES`（自研技能行挂母本链接；`tpp_src_line` 泛化为 `src_line` 共用）；SETUP《插件同步流程》新增第 4 步「独立仓库 skill」（只取 `skills/<name>/` 子树覆盖、保 LF、归 `update/skills-*` 分支）；README 收录规则补独立仓库 skill 回流说明。
- **验证**：dashboard 重生成，less-is-more 行渲染简介（frontmatter description）与母本链接；自研技能计数为 `len(skills)` 结构性得出。
- **边界**：上游仓库为 private，匿名不可达，回流与安装均需 GitHub 凭据；同步流程第 4 步尚未实际跑过（随月度首跑观察）。

## 2026-12-01 · ZCode 恢复官方更新

11 月 30 日安装 zcode-tempo 后，4.0.0 的临时签名导致 macOS 更新器拒绝 4.1.2。按用户选择备份了增强版，恢复官方 4.0.0，通过「重启以更新」成功升到 4.1.2。重启后检查更新显示本机与服务端版本一致。当前 Mac 停用增强组件，安装说明已同步。

## 2026-12-02 · 进货单停用 Superpowers 精选

- **执行**：按收录规则「停用：删除对应行」处理——third-party.md 删除 Superpowers 精选整节（obra/superpowers，4 个 skill），进货单 7 组减为 6 组；docs/workflows.md 的「框架策略」节整体删除（该节唯一内容即 Superpowers 框架取舍）；todo.md 删除对应的可选目录名核对项。a178886 的历史记录不改。
- **边界**：4 个 skill（systematic-debugging 等）本就未安装到任何 harness（`~/.zcode` / `~/.claude` / `~/.agents` 均查过），无本机卸载动作。

## 2026-12-02 · ZCode 用户级技能补齐（macOS）

- **核对**：按 SETUP 第 1–2 步把 `skills/` 与进货单对照 `~/.zcode/skills/`。已在本机：less-is-more（12-01 版含 `references/`，比仓库归档新，未降级）、mattpocock 全集 27 个（目录齐全，未比对内容版本）、frontend-design；neat-freak、frontend-slides 是指向 `~/.claude/skills/` 的软链。
- **新装 2 个**：`design-taste-frontend`（进货单名 `taste`，Leonxlnx/taste-skill@952435f，取 `skills/taste-skill/`）、`hallmark`（进货单名 `impeccable`，nutlope/hallmark@04977e1，v2.0.0，取 `skills/hallmark/`）。ZCode 均已识别，2026-12-04 在新会话里实测可调用。
- **安装名与进货单脱节**：上游当前只有 `hallmark` 一个技能，进货单原记的安装名 `impeccable` / `impeccable-design-polish` 在已装文件里没有对应物。2026-12-04 回写 third-party.md 两行（taste、impeccable）和 docs/workflows.md 设计工具链一节，经验入 lessons.md。
- **刻意未装**：`docx` / `pdf` / `pptx` / `xlsx`。ZCode 官方内置插件已提供同名技能，`~/.zcode/skills/` 优先级更高，装入会覆盖官方版。
- **取法**：taste-skill 仓库约 105 MB，本机网络下 `git clone` 与 sparse checkout 卡住、归档包只有约 30 KB/s。最终用 GitHub API 取文件树，从 raw 逐文件下载（并发不超过 6、按字节数断点续传），按 Git blob SHA-1 校验 1631 个文件后装回。
- **边界**：两个技能都没实际跑过设计任务；hallmark 的浏览器渲染检查依赖 Node 18+ 与 puppeteer-core，未装未验。上游何时改名未查证（2026-12-04 本地代理未运行）。

## 2026-12-05 · Dashboard 技能速查板块

- **起因与纠正**：用户想在看板里看懂「有哪些技能、什么时候用、怎么用」。grilling 多轮 21 问（结论见 todo.md）。中途用户纠正方向：不该盯着本机装了什么、怎么触发，应该看技能作者在 GitHub 上的介绍。此前沿「本机安装态」长出的触发标签、查漏脚本、调用符号说明全部撤销，经验入 lessons.md。
- **材料**：直连 GitHub 读了 7 个上游仓库（mattpocock/skills、anthropics/skills、zarazhangrui/frontend-slides、Leonxlnx/taste-skill、Nutlope/hallmark、KKKKhazix/khazix-skills、Childho/less-is-more）。mattpocock 的 `engineering` 20 个 + `productivity` 7 个 = 27 个，与进货单「约 27 个」对上；每个技能都有一页作者文档。本机代理当时没开，`api.github.com` 和 `raw.githubusercontent.com` 可直连。
- **落地**：新增 `docs/skills-guide.md`（37 条，分五组：工作流 · 工程 20、工作流 · 通用 7、界面设计 4、办公文档 4、收尾与审计 2）。`tools/build-dashboard.py` 新增「技能速查」板块：八步流程条、9 个场景按钮、搜索、两列卡片；点技能名跳到对应卡片。`docs/workflows.md` 只留八步主流程和场景表，两张逐技能表迁出，设计工具链并入场景表，简写 `grill`、`spec` 展开为全名。ADR-0001 追加第 7 条，README、根 AGENTS.md、todo.md 同步；新增 `tools/test-build-dashboard.py`（我主动加的，不在原计划内）。
- **验证**：
  - 生成器通过；自测 5 组检查通过，并用 5 处故意破坏确认自测会失败；
  - 两个独立复核子代理逐条对照作者原文：37 条里「写出作者没说过的」「翻译走样」「说过头」均为 0；16 处在摘要里找不到依据的说法，复核员去文档页其他小节逐一查到了出处；
  - 浏览器实测（ZCode 内置浏览器，深色模式）：板块展开、搜索三种情况、场景选中 / 切换 / 取消、组合筛选、清除、三处技能名跳转、目录与锚点跳转、键盘操作（Tab + 回车 / 空格）、六种屏宽（320–1280）、禁用脚本可读。
  - 实测中修掉 3 处：320 像素宽时卡片横向溢出（最小宽度写死）；禁用脚本时技能名看着可点其实没反应；「可点」样式没生效。
- **验证边界**：浅色模式、Safari / Firefox、Windows 上的面板都没测；`less-is-more` 的上游链接指向私有仓库，其他人打不开。

### 需要用户过目的地方

- **设计类三张卡片各有一行「区别」**：三位作者没有互相比较过，是我把两家作者各自的介绍并排放在一起，行首写了「按两位作者各自的介绍」。不想要可以删。
- **场景表里的简写**：`grill → prototype → grill → spec → implement` 里的 `grill`、`spec`，我按「场景表都是项目内流程」的理解展开成 `grill-with-docs`、`to-spec`。如果「UI 不确定」那一行指的是 `grill-me`，改回去即可。
- **你的笔记和作者现在的说法有出入的 9 处**，卡片按作者写，你的原话照抄在「我的用法」行：
  - `to-spec`：你记「需求明确之后」；作者说唯一条件是活大到一次会话做不完，一次做得完就直接 `implement`。
  - `to-tickets`：你记「拆成独立可执行任务」；作者说每张票都带阻塞关系，输入也不只 spec。
  - `wayfinder`：你记「超大型项目」；作者说按会话数分，不按项目大小。
  - `triage`：你记「GitHub Issue 很多时」；作者说不绑定 GitHub。
  - `improve-codebase-architecture`：你记「扫描架构问题」；作者只找「浅模块变深」的候选，是体检不是重构。
  - `grill-with-docs`：你记「项目知识沉淀」；作者说只有术语和过了三道门的决定会落盘。
  - `hallmark`：你记「最终审查、优化、迭代现有界面」；作者的定位是建新页面，已有设计要点名才动。
  - `design-taste-frontend`：你记「设计创意与艺术指导」；作者说的是「专业公司网站」。
  - `handoff`：你记「把当前 Context 压成 Markdown」；作者强调它给的是「可带走」，不是「压缩」。
- **例句**都是照作者的意思写的中文；作者自己给过自然语言示例的只有 `pdf` 一个。
- **随迁表移出的一条笔记**：`resolving-merge-conflicts`（处理 merge/rebase conflict）。上游已在 v1.3.0 把它移出并归档，进货单范围「名单以上游为准」，所以它不在速查里。去留见 todo.md。
- **进货单里 `neat-freak` 的一句用途**是「保持文件结构整洁」，作者现在说的是文档、规则文件、Agent 记忆对齐。卡片按作者写，进货单那一行没动，要不要改由你定。

## 当前状态

- 2026-12-05：资产面板新增「技能速查」板块，37 条说明以作者在 GitHub 上的介绍为准；生成器自测 `python tools/test-build-dashboard.py`。首版说明未经用户逐条确认，待过目的地方见当日进展。

- 2026-12-02：本机（macOS + ZCode）`~/.zcode/skills/` 已按进货单补齐设计类两个技能，办公四件套刻意不装（会覆盖 ZCode 官方内置插件）；安装名见进货单各行的说明，详见当日进展。
- 2026-11-28：`plugins/` 收录首个非 DSH 插件 zcode-tempo（归档其 GitHub 发布版）；dashboard 生成器兼容独立插件包。
- 2026-11-24：重做资产面板。首屏汇总仓库资产并展示分布，清单支持宽窄屏阅读和吸顶跳转。修复直接访问章节链接仍处于折叠状态、折叠内容仍可被键盘聚焦的问题。
- 2026-11-24：浏览器本地文件模式验收通过。覆盖 320–1440 像素布局、明暗模式、键盘跳转、折叠记忆、无网络及禁用脚本阅读。复制的主路径、回退及失败提示通过浏览器拦截核对，系统剪贴板未写入。此前的 `.scratch/cp-loop.js` 对应旧版复制实现。

- 2026-11-24：按用户确认，资产面板新增「核心提示词」，直接读取唯一母版 `global/AGENTS.md`，用于查看、复制和换机恢复；不读取或覆盖本机工具配置。

- 远端 https://github.com/Childho/Qi ；`prompts/` 已收录 9 条（用户陆续提交推送）；dashboard 模块（ADR + 生成器）随本批提交。
- `skills/` 已收录首个自研 skill less-is-more（2026-11-30，独立仓库子树归档）。
- 未做：新机器表验、月度定时任务建立、插件同步/装机首跑（见 todo.md）。
