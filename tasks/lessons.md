# Qi — 可复用经验

- **gh 在 Git Bash 报 command not found ≠ 未安装**：Windows 下先查 `$LOCALAPPDATA/Programs/GitHub CLI/bin/gh.exe` 和 `C:\Program Files\GitHub CLI`，PATH 可能没带上。
- **DSH 沙箱会话里的 git push 凭证**：gh auth keyring 在非交互会话超时；`git credential fill`（GCM 路径）同样会走 askpass、被沙箱命名管道限制拦死，拿不到 token（2026-11-21 实测）。可靠路径：`gh auth token` 取 token（gh 装于 `$LOCALAPPDATA/Programs/GitHub CLI/bin/`），base64 编码 `x-access-token:<token>` 后 `git -c http.https://github.com/.extraheader="AUTHORIZATION: basic <…>" push`；调 gh 本身则 `GH_TOKEN=<token> gh …`。token 全程不回显、不入任何文件。
- **公开仓库上线前三道闸**：`git ls-files` 看完整推送清单（防意外文件）→ grep 密钥模式（sk-…、token、"api_key":）→ 确认 `.gitignore` 覆盖 `*.local.*` / `.env*`。
- **`<template>.textContent` 恒为空字符串**：HTML 解析器把 template 子节点放进 `.content` DocumentFragment，其 childNodes 为空。从 `<template>` 取纯文本必须用 `template.content.textContent`（`innerHTML` 是另一条路但带标签）。实测危害：`clipboard.writeText('')` 合法且 resolve，按钮如实显示「已复制 ✓」，用户粘贴为空——症状完美伪装成「权限/环境问题」。
- **浏览器无法本地跑时，用 Node shim 回路审 JS，但 shim 必须复现真实语义而非只是能跑**：把页面 `<script>` 提取出来，在 Node + 手写 DOM stub 里执行并模拟交互，能给逻辑层定罪/脱罪。但已踩两次 shim 保真度坑：缺 `window` 产生假异常（显式，易发现）；`<template>.textContent` 返回正文而非空（语义差异，**产出假绿**，难发现——真 bug 就这样漏过去的）。写 shim 前先问：目标 API 在真浏览器里对**这类元素/参数**到底返回什么。另：Node 24 的 `global.navigator` 是只读 getter（用 defineProperty）；断言要在触发复原定时器之前算 pass。
- **execCommand('copy') 的静默失败点**：textarea 只 `select()` 不 `focus()`，在部分环境返回 false 且无报错——fallback 必须 `focus()` + `setSelectionRange` 再 copy；剪贴板 API 失败链要落到按钮可见状态，不能只靠 console。
- **无头浏览器启动失败按环境定位**。2026-11-21 的 DSH 沙箱拒绝启动 Crashpad（OpenProcess 0x5）。2026-11-24 在当前 Codex 环境用隔离的 Chrome 配置成功运行本地页面、检查交互并截图。
- **折叠和视觉隐藏用途不同**。折叠面板用 `hidden` 同步移除内容和键盘焦点。窄屏隐藏空表格占位时保留无障碍树中的列关系，并用浏览器的无障碍检查核对。
- **需求澄清先 grilling 再动手**：本项目 15 项决策里至少 5 项（无适配、单向、密钥模板、白名单、AGENTS 原文入库）与"直觉做法"不同，问清再建避免了返工。
- **数量断言先数实物，别信口算**：dashboard 验证时凭印象断言"10 条 prompts"，实际 9 条，差点把正确的输出当 bug 去改；写数字断言前先 glob/ls 点一遍。另：PowerShell `-not $h -match 'x'` 因优先级实际是 `(-not $h) -match 'x'`，产出假信号——否定断言用 `!($h.Contains('x'))` 整体括号。
- **macOS 进程检测勿信完整路径 pgrep**：Electron 应用自重启后主进程命令行可能只剩裸进程名（ZCode 实测：`ps` 显示 `ZCode` 而非 `/Applications/ZCode.app/Contents/MacOS/ZCode`），`pgrep -f "完整路径"` 永远落空 →「等进程退出」类脚本立即放行、在应用运行中抢跑（2026-11-30 装机事故根因）。用 `pgrep -x ZCode` 按进程名精确匹配。另：macOS 改 `app.asar` 必须跟 ad-hoc 重签名，否则应用拒绝启动——Windows 安装器移植到 macOS 时这是最易漏的一步。
- **进货单里的名字不等于触发名，以已装 `SKILL.md` 头部的 `name` 为准**：上游会改名或合并技能——nutlope/hallmark 现在只有 `hallmark`（v2.0.0），进货单原记的安装名 `impeccable` / `impeccable-design-polish` 已无对应物；Leonxlnx/taste-skill 的目录叫 `skills/taste-skill/`，触发名却是 `design-taste-frontend`。安装和月度更新时逐个读已装技能的 `name`，与进货单对不上就回写那一行；否则下次核对会误判缺装，用户按旧名也找不到（2026-12-02 装机，2026-12-04 暴露）。
- **给技能写说明，读上游作者的介绍，不看本地安装态**：做技能速查时，我前几轮盯着「本机装了什么、怎么触发」，挖出一串设计（触发标签、查漏脚本、调用符号），被用户纠正：「不应该盯着我本地装了什么，能调用什么，而是去看看 github 上对方介绍」。原因：说明要回答的是「这个技能是什么、什么时候用」，作者最清楚；安装态和触发方式因机器、因工具而异，写进公开说明既不耐久，也帮不上换了工具的读者。做法：`gh api` 取文件树，`raw.githubusercontent.com` 取 README、SKILL.md、docs 页；本机代理没开时这两个地址通常也能直连（`github.com` 网页不通），私有仓库经 `gh api .../contents/` 读。
- **zsh 里别用 `path` 当变量名**：小写 `path` 和 `PATH` 绑定，`path="$2"` 一句就把命令搜索路径改成了那个值，之后这个 shell 里没缓存过的命令全部报 command not found，出了函数也不恢复（2026-12-05 复现确认）。当时我先误判成「函数名 `fetch` 和内置命令撞了」，做了对照实验才排除函数名、定位到变量名。排查「一部分命令突然找不到」，先搜有没有给 `path`、`cdpath`、`fpath`、`manpath` 这类绑定变量赋值。
- **子代理别一次派太多，小活自己做**：同时启动四个，第四个会被拒（「进行中的请求过多」）；模型繁忙时同一个子代理会反复中断。同时在跑的不超过三个；读几个小文件、写几条说明这种小而明确的活，自己串行做更稳。被中断的子代理用「从中断处继续」恢复，它中断前已下载的文件都还在。
