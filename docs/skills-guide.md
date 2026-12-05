# 技能速查

> 这里是本仓库收录的技能的中文速查：每个技能是干什么的、什么时候用、怎么开口。「干什么」「什么时候用」「区别」取自技能作者在 GitHub 上的介绍，每条附原文链接；「我的用法」是我自己记的心得，和作者说法不一致时以作者为准。
> 用法：在你的 AI 编程工具里点名这个技能，或者照例句直接说。

## 工作流 · 工程

### grill-with-docs
> 干什么：就一个计划或设计一轮一轮追问你，直到你和 AI 对它的理解一致；边聊边把定下来的术语写进 `GLOSSARY.md`（术语表），只有难逆转、缺了背景会让人意外、又确实是真实权衡的决定，才会记成 ADR（架构决策记录）。别的访谈类技能聊完只留在你脑子里，这个会在磁盘上留下文件。
> 什么时候用：在一个代码仓库里要动手改动之前都可以用，尤其是方案还模糊、东西的叫法还没定的时候；仓库里完全没有领域文档、手上也没具体功能时，也可以对着整个仓库用它。不用于不在仓库里的场合，也不用于一次会话聊不完的大活。
> 例句：grill-with-docs 我要做登录功能，方案还没想清楚，先问明白
> 我的用法：深度需求访谈 + 项目知识沉淀；新功能、新设计、新决策
> 和 grill-me 的区别：同一种访谈。`grill-me` 不需要有代码仓库、不写任何文件；`grill-with-docs` 对着代码仓库访谈，并且边聊边把结果写进文件。分界就是你在不在一个仓库目录里。
> 和 wayfinder 的区别：按会话数分，不是按项目大小分。`grill-with-docs` 管一次会话能聊完的规划；`wayfinder` 管要跨多次会话的规划，更慢更重。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/grill-with-docs.md

### to-spec
> 干什么：把刚才聊过的内容整理成一份 spec（规格说明），发布到工单系统，成一个 issue（工单）。它不重新访谈，只综合已经聊清楚的东西，来源是对话、代码库、术语表 `GLOSSARY.md` 和 ADR（架构决策记录）。spec 是记录做过的决定的地方，不是做新决定的地方。
> 什么时候用：已经聊明白、但活大到一次 AI 会话做不完、要拆成几次做的时候，这是它唯一的使用条件。还没决定任何事先用 `grill-with-docs`；已决定、一次会话做得完，直接 `implement`；`wayfinder` 的地图走完后再接 `to-spec`。动笔前它会先把要测试的接缝（seam）勾出来跟你确认，但不会再访谈一轮。纯重构、调模块边界这类活，作者说它的模板不太合身。
> 例句：to-spec 把刚才聊的登录功能整理成 spec
> 我的用法：把已讨论清楚的内容生成 Spec；需求明确之后
> 和 grill-with-docs 的区别：决定是 `grill-with-docs` 帮你做的；`to-spec` 只负责把做过的决定记下来，不会再访谈一轮。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md

### to-tickets
> 干什么：把一份计划、spec（规格说明）或者当前对话，拆成一组 ticket（任务票）发到工单系统。每张票的大小以一个全新的上下文窗口做得完为准；每张票都是一条「曳光弹」（tracer bullet）：窄但完整地打穿这次改动的每一层，一落地就能单独演示。票上还写明它被哪几张票卡着。
> 什么时候用：有 spec、而且活要跨几次会话才做得完的时候；计划只在对话里聊过、没写成 spec，也可以直接让它读对话。整个改动一次会话做得完，不拆票，直接 `implement`；什么都还没决定先用 `grill-with-docs`。它只出票不派活，发布前会先把清单给你过目。
> 例句：to-tickets 把这份 spec 拆成 ticket
> 我的用法：把 Spec 拆成独立可执行任务；中大型开发
> 和 triage 的区别：`to-tickets` 拆出来的票天生就是 AI 能直接开工的，别再拿 `triage` 过一遍；`triage` 是给从别人那里来的工作用的。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-tickets.md

### implement
> 干什么：照着一份 spec（规格说明）、一张 ticket（任务票）或对话里谈定的计划把代码写出来：边写边在事先约定的接缝（seam）上跑 `tdd`，收尾跑一遍 `code-review`，然后提交到你当前所在的分支。它不重新讨论计划，上游定了什么就做什么。
> 什么时候用：工作已经定了、开始写代码的时候。一张票开一次会话，票和票之间清空上下文；spec 很小就直接照着做，spec 没拆、活又跨会话就先 `to-tickets`。计划只在对话里、活也小，可以当场用，但开口时要说清「计划只在对话里」。
> 例句：implement 把 #42 这张 ticket 做了
> 我的用法：根据 Spec/Ticket 真正实现；开始写代码
> 和 implement-spec 的区别：`implement` 一次调用只做一张票，哪张票能做了要你自己盯着；`implement-spec` 把调度交给一个负责调度的会话，就绪的票并行开工，代价是你不再逐张看过程，只在最后看集成分支。
> 和 tdd 的区别：`tdd` 只管测试先行的循环规则，本身不负责把整件事做完；`implement` 在约定的接缝上驱动 `tdd`，一路做到提交。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/implement.md

### implement-spec
> 干什么：拿一份 spec（规格说明）和它拆好的 ticket（任务票），一次全部做完。它把票当成一张任务依赖图而不是清单：每张票交给一个 subagent（子代理）在独立的 git worktree（工作目录）里做，前面的票都已落地的那些票同时开工，最后对整条集成分支跑一遍 `code-review`。
> 什么时候用：spec 已经拆成带阻塞关系的票、想一口气做完的时候。票还没拆先用 `to-tickets`；想一张一张做、每张票用自己的上下文，或者活很小，用 `implement`。它要求运行环境能让多个子代理在后台同时干活，否则它只是一个更慢的 `implement`。
> 例句：implement-spec 把这份 spec 的票并行做完
> 和 implement 的区别：`implement` 一次调用只做一张票，哪张票能做了要你自己盯着；`implement-spec` 把调度交给一个负责调度的会话，就绪的票并行开工，代价是你不再逐张看过程，只在最后看集成分支。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/implement-spec.md

### tdd
> 干什么：用测试先行的方式做一个功能或修一个 bug：先写一个会失败的测试，再写刚好够让它通过的代码，再做下一个行为。它同时是一份参考，规定什么样的测试值得留、测试放在哪、mock（模拟对象）是干什么的，以及会让整套测试变得没用的三个反模式。
> 什么时候用：有一个具体的行为要做成，输入和能观察到的输出都明确，并且希望测试在重构之后还能活下来的时候。你要求测试先行，或者提到「red-green-refactor」，AI 会自己用它。它不会在你没同意的接缝（seam）上写测试：动手前会先列出打算在哪些公开边界上测，停下来等你确认。配置、接线、单纯的增删改查转发，作者说这套里没有合适的做法。
> 例句：登录限流这块逻辑先写测试再做
> 我的用法：验证行为
> 和 implement 的区别：`tdd` 只管测试先行的循环规则，本身不负责把整件事做完；`implement` 在约定的接缝上驱动 `tdd`，一路做到提交。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/tdd.md

### code-review
> 干什么：审查你的改动和一个固定点之间的差异（diff），从两个方向各审一遍：「规范」看代码是不是按这个仓库的写法写的，外加一套常见的代码坏味道（smell）基线；「需求」看代码是不是做到了最初的 issue（工单）或 spec（规格说明）要的。两个方向各由一个 subagent（子代理）来审，互不看对方的推理。它不把两个结论合并成一个总分，因为合规但做错了事的代码，和做对了事但不合规的代码，都会被总分掩盖。
> 什么时候用：你请 AI 审查一个分支、一个 PR（合并请求）、还没提交的改动，或说「审一下某个点之后的改动」时，AI 会自己用它。固定点要你来给：某个提交、分支、标签、`main`、`HEAD~5`。不用于在改动里找具体的 bug（空值路径、竞态、差一错误），也不用于整个代码库都偏了的情况。什么都没写、想先写测试，用 `tdd`。
> 例句：审一下这个分支相对 main 的改动
> 我的用法：验收质量
> 和 improve-codebase-architecture 的区别：`code-review` 只看一份改动；整个代码库都偏了的时候，用 `improve-codebase-architecture`。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/code-review.md

### diagnosing-bugs
> 干什么：对疑难 bug 和性能退化做六阶段诊断：先做出能稳定复现的例子，把它缩小，排列假设，加监测，带回归测试修复，最后清理。在有一条「紧」的反馈回路之前，它不许 AI 下结论：回路就是一条命名过的命令，已经跑过一次，这个 bug 存在时变红、修好后变绿。没有这样的命令，就没有第二阶段。
> 什么时候用：用在难啃的问题上：第一眼看不出的 bug、时有时无的偶发故障、两个已知正常状态之间引入的退化；接口变慢、前后对比明确的也算。你说「诊断」「调试」，或者报告什么东西坏了、报错、变慢时，AI 会自己用它。它故意做得又慢又彻底，不用于想在一条消息里得到答案的问题，也不用于「这个代码库的瓶颈在哪」这种没有具体症状的审计。
> 例句：这个 bug 先别急着改，按诊断流程帮我查清根因
> 我的用法：找根因（出问题时）
> 和 triage 的区别：别人交来的原始 bug 报告，还没确认也没写清楚时，先过 `triage`，再到这里。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/diagnosing-bugs.md

### pr
> 干什么：规定 PR（合并请求）描述该长什么样：一段让人一眼看懂的摘要、它确实能工作的改前改后证据，以及一个「合并风险」判断，即这是回头成本高的单向门、还是容易回头的双向门，弄错了会波及多大。摘要是一张图而不是一段话：选最小的视图把要点讲清，比如伪代码、调用树、文件树或一张图。它只是一份格式参考：不推分支、不开 PR、也不决定里面放什么。
> 什么时候用：AI 写 PR 描述时会自己用它。分支准备好了、需要一段审阅的人能快速扫完的描述时，就是用它的时候。代码写完了但还没人审过，先 `code-review` 再 `pr`。
> 例句：给这个分支写一段 PR 描述，摘要用调用树
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/pr.md

### retro
> 干什么：一次会话结束后回头看，找出 AI 哪些地方干得吃力，提出改进它「工作环境」的建议，最严重的排前面。它改的是环境（导航、自动检查、编码规范、引导文件、工具），不是代码；而且只提建议，你选了哪条它才动。
> 什么时候用：一场会话干得比应该的费劲的时候，比如 AI 找东西找了半天、犯了一个工具本可以拦住的错、拿不到需要的信息。顺利的会话没什么可总结的，可以跳过。想给这次写出来的代码下结论，不用它，用 `code-review`。
> 例句：retro 刚才这一轮改得挺费劲，看看哪里可以改进
> 和 code-review 的区别：`code-review` 评判的是这次写出来的代码；`retro` 不评判代码，它看这次会话哪里费劲，改的是代码周围的环境。
> 和 improve-codebase-architecture 的区别：`improve-codebase-architecture` 只需要代码，找的是代码结构上的改进；`retro` 要有会话记录，改的是 AI 的工作环境，不碰代码。两个都用，谁也替代不了谁。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/retro.md

### ask-matt
> 干什么：你描述眼下的处境，它告诉你该用哪个技能、或者按什么顺序走哪条流程，哪几步要你拍板也会标出来。它只推荐不执行：不访谈、不写 spec（规格说明）、不替你启动技能。
> 什么时候用：有想法却不知道从哪开始、别人提的 bug 和需求一堆涌进来、两个技能看着差不多分不清、会话太长不知道接下来怎么处理，这四种情况。已经选好技能就直接用那个。它是一张手写的地图，只认 mattpocock 这套技能，不给你自己写的或别人写的技能指路。
> 例句：ask-matt 我有个想法但不知道从哪开始，该用哪个技能
> 我的用法：Skill 路由器；不知道下一步干什么
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/ask-matt.md

### setup-matt-pocock-skills
> 干什么：给一个代码仓库做一次性配置：问清 issue（工单）放在哪个工单系统、`triage` 的标签叫什么、`GLOSSARY.md`（术语表）和 ADR（架构决策记录）这类领域文档放在哪，把答案记成 `docs/agents/` 下的几个 Markdown 文件。其他工程技能运行时读这些文件照着做，所以整套不绑定 GitHub。它先给方案，等你确认才写。
> 什么时候用：每个仓库第一次用其他工程技能之前跑一次。如果 `triage`、`to-spec`、`to-tickets`、`wayfinder` 开始猜工单该放哪，或者贴了你的工单系统里没有的标签，说明这个仓库还没配置。项目做到一半再跑也行，它会读已有的东西，不会丢。
> 例句：setup-matt-pocock-skills 把这些技能接到我自己的 issue tracker 上
> 我的用法：项目初始化；每个 repo 第一次使用
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/setup-matt-pocock-skills.md

### wayfinder
> 干什么：给一次会话装不下的大活画一张「地图」：在工单系统上建一批决策票（decision ticket），一张一张解决，直到通往目的地的路线清楚为止。它只规划、不写代码；每张票问的是一个待定的问题，答案是「一个决定」，不是「一块要做的活」。
> 什么时候用：终点说得清、但路线还看不见，而且活大到一次 AI 会话装不下的时候；老项目和半成品项目上也常用。这是整套里最重的流程，能用的场合很窄：一次会话能聊完的用 `grill-with-docs`，已经聊明白的对话直接 `to-spec`。现有会话聊得太大，也可以说一句「hand off to wayfinder」（交接给它）。
> 例句：wayfinder 这个项目太大一次聊不完，帮我画张地图
> 我的用法：超大型项目决策地图；一个上下文装不下的项目
> 和 grill-with-docs 的区别：按会话数分，不是按项目大小分。`grill-with-docs` 管一次会话能聊完的规划；`wayfinder` 管要跨多次会话的规划，更慢更重。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/wayfinder.md

### triage
> 干什么：把别人提交的 issue（工单）一个个过一遍：分类、标状态、先核实再追问，最后每个 issue 落成三种结局之一，要么是 AI 能直接开工的简报，要么是要报告人回答的一个具体问题，要么关闭并记下原因。它先给建议和理由，等你点头才改标签。
> 什么时候用：你维护开源项目、或者团队会给你提 bug，工单系统里堆着别人提的原始报告和功能请求的时候。只用于别人提的，不用于你自己建的 issue。也不用于只想要根因的场景：它的核实是故意做浅的，只回答「是不是真的、大概在哪」。
> 例句：triage 看看有什么需要我处理的
> 我的用法：整理别人提交的 Issue/PR；GitHub Issue 很多时
> 和 to-tickets 的区别：`to-tickets` 拆出来的票天生就是 AI 能直接开工的，别再拿 `triage` 过一遍；`triage` 只给从别人那里来的工作用。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/triage.md

### improve-codebase-architecture
> 干什么：扫描代码库，找出「可以变深」的模块，也就是接口几乎和它藏起来的东西一样复杂的浅模块，本可以变成接口很小、后面藏很多东西的深模块。结果写成一份可视化 HTML（网页）报告，再就你挑中的那一项追问你。全程不改代码，重构要你之后另开会话去做。
> 什么时候用：隔几天跑一次做日常保养；大改动开工前，指着 spec（规格说明）问「怎么让这个改动变容易」，作者说这是最有效的问法；接手一个又大又乱的项目想摸清状况；给没法测试的老代码写测试之前，先找出该在哪儿切接缝（seam）。它只体检不抢救：很老的项目它能找到候选，但不会替你解开乱摊子。「某个具体的东西坏了」不归它管，那是 `diagnosing-bugs` 的活。
> 例句：improve-codebase-architecture 看看这份 spec，怎么让这个改动变容易
> 我的用法：扫描架构问题；项目越来越乱
> 和 codebase-design 的区别：这个技能负责找出该动哪个模块；模块已经选定、要设计它的形状，用 `codebase-design`。
> 和 retro 的区别：`improve-codebase-architecture` 只需要代码，找的是代码结构上的改进；`retro` 要有会话记录，改的是 AI 的工作环境，不碰代码。两个都用，谁也替代不了谁。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/improve-codebase-architecture.md

### domain-modeling
> 干什么：在你做设计的同时，建立并磨尖项目里「大家共用的语言」。你用的词和术语表冲突时它会指出，你用了一个含糊的词时它会要一个准确的，它还会拿具体场景去检验词和词之间的关系。它是主动的那一套：定下一个词的那一刻就写进 `GLOSSARY.md`（术语表），而不是等最后再整理一份。
> 什么时候用：问题出在「词」上的时候：两个人说的「取消」不是一回事；一个「账户」在三个文件里干着三件事；你刚做了一个难以逆转的架构选择，够格的话它会建议记成 ADR（架构决策记录）。作者提醒：AI 经常会漏掉它，如果一场 `grill-with-docs` 访谈结束后 `GLOSSARY.md` 没有变化，多半就是漏了，这时要点名调用它。只是想查一个词、不想改它，不用它，直接读 `GLOSSARY.md`。
> 例句：大家说的「取消」好像不是一回事，帮我把这个词定清楚
> 我的用法：维护 Ubiquitous Language，统一领域语言
> 和 codebase-design 的区别：`domain-modeling` 管业务领域里的词；`codebase-design` 管模块的形状，比如接缝放在哪、接口有多小。两个是并列的一对，常常要一起用。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/domain-modeling.md

### codebase-design
> 干什么：一套设计模块时用的词：模块（module）、接口（interface）、深度（depth）、接缝（seam）、适配器（adapter）、杠杆（leverage）、局部性（locality）。它把每个词定义清楚，禁掉那些松散的替代说法（「组件」「服务」「API」「边界」），并给出由它们推出的几条原则。它是一份参考，不是一个流程：不跑循环、不产出文件、也不会停下来问你。
> 什么时候用：已经知道要重新设计哪段代码、需要想它的形状的时候：接缝放在哪、接口能缩到多小、抽出一个模块能不能让调用方更简单。也可以用它来裁定一个设计用词到底是什么意思。作者提醒：对它说「开始」是没用的，它没有流程，你得带着具体问题来。
> 例句：这个解析模块的接口能再小一点吗，接缝该划在哪
> 我的用法：框架语言设计
> 和 domain-modeling 的区别：`codebase-design` 管模块的形状；`domain-modeling` 管业务领域里的词。
> 和 improve-codebase-architecture 的区别：还不知道该重新设计哪个模块时，先用 `improve-codebase-architecture` 找候选；找到了再到这里设计。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/codebase-design.md

### prototype
> 干什么：写一段一次性的代码来回答一个设计问题：这个状态模型对不对，这个界面该长什么样。问题在先，由问题决定做什么。状态和逻辑问题产出一个能双击打开的 HTML 文件，界面问题产出几个差别很大的版本让你切换着比。不写测试、不做错误处理、不做抽象，因为这些都帮不上你想弄明白的那一件事。答案进正式代码，原型留在主干之外的分支上作证据。
> 什么时候用：碰到一个靠聊说不清的问题时就用它：一个边界情况多到脑子里装不下的状态机，一个要看到三个版本并排才说得出口的界面。作者的建议是：访谈在这种问题上会越聊越长，先停下来，做个一次性的版本，看一眼，一句话回答。已经做好的东西出了毛病、想知道为什么，不归它管，那是 `diagnosing-bugs`。
> 例句：这个界面的样子聊不清了，先做三个版本并排给我看
> 我的用法：语言无法确定讨论方案时，生成实际可验证的原型
> 和 diagnosing-bugs 的区别：`prototype` 探索的是该做什么，`diagnosing-bugs` 查的是已经做好的东西为什么不正常。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/prototype.md

### research
> 干什么：回答一个问题的办法是去读「答案的所有者」，也就是一手资料：官方文档、源代码、规范、第一方的 API（程序接口），然后在仓库里留下一份带引用的 Markdown 文件。每条结论都追到它的出处。它不在对话里回答你，产出是文件，每条结论带一个链接。
> 什么时候用：下一步是去工作目录之外「查清楚一件事」的时候：某个第三方 API 怎么工作、某份规范怎么写的、某个版本说法对不对，而你不想让自己的对话停下来读这些。任务变成大量阅读时，AI 会自己用它。如果你要产出的是一个要留下来的决定，而不是一个事实，那是在做访谈，不是做调研。
> 例句：查一下这个库现在的登录机制是怎么工作的，给我一份带出处的笔记
> 我的用法：查询相关文档
> 和 grill-with-docs 的区别：两者的分界是产出的保质期。`research` 产出短命的事实，比如这个库本周的登录机制是什么样的；`grill-with-docs` 记的是你要留下来的决定。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/research.md

### wizard
> 干什么：生成一个交互式的 bash 脚本，带着人一步一步走完只有人能做的操作：接入第三方服务、做一次性的迁移、把项目从状态 A 挪到状态 B。脚本会依次打开每个网址、告诉你点什么和复制什么、收下你粘贴回来的内容，写进 `.env` 文件和 GitHub Actions 的 secrets。AI 只写脚本、不运行，运行的是你。
> 什么时候用：卡住你的下一步是「去某个后台页面里点一圈」的时候：新同事要配好六个服务应用才能启动、一次迁移要按特定顺序拨几个开关、你正要把这些步骤写进 README。不用于决定要做什么，那是 `grill-with-docs` 和 `to-spec` 的事；AI 自己能做的步骤也不要用它。AI 碰到自己做不了的步骤时，会自己用它。
> 例句：帮我做一个配置向导，带我把这六个服务的密钥逐个填好
> 我的用法：有些步骤必须人类点网页、填 secret 时，生成交互式 Bash Wizard
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/wizard.md

## 工作流 · 通用

### grill-me
> 干什么：你给一个还模糊的想法，它一轮一轮地追问，直到你能下决心做它。不写任何文件，不留工作区，结果就是你脑子里一个更清楚的想法。
> 什么时候用：刚有一个值得认真对待的想法（一个功能、一个产品方向、一个业务决定、一篇文章），还没想清楚它涉及什么，就该用。已经能把这件事说得很精确，就不需要它。作者建议在一个新的对话里开始，不要接在一份 AI 刚写好的计划后面。
> 例句：grill-me 我想给团队做一个周报工具，先帮我把这个想法问清楚
> 我的用法：没有 repo 时进行纯访谈
> 和 grilling 的区别：`grilling` 是底层那套访谈方法；`grill-me` 是建在它上面的入口，由你点名启动，不留任何状态。
> 和 grill-with-docs 的区别：手上有代码仓库要对齐时用 `grill-with-docs`，那是同一场访谈，但它会读你的代码，并把学到的东西记进 `GLOSSARY.md`（术语表）和 ADR（架构决策记录）。
> 和 wayfinder 的区别：一件事大到一个会话装不下时用 `wayfinder`，它先把这件事画成一张地图，再在地图里做访谈。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md

### grilling
> 干什么：一套追问方法：动手之前，把一个计划、决定或想法里没说出口的假设一个个问出来。它每轮只问「前提都已定下」的问题。`grill-me`、`grill-with-docs`、`triage`、`wayfinder`、`improve-codebase-architecture` 用的都是它。
> 什么时候用：你想把自己的想法拿去压力测试，或者话里带了「grill」之类的说法时，AI 会按需自己用它，你很少需要直接喊。直接用它只得到纯粹的访谈；想要别的，看下面几行区别。
> 例句：这个方案先别动手，替我把没说出口的假设都问出来
> 我的用法：grill 的底层 interview engine
> 和 grill-me 的区别：不在任何项目目录里时用 `grill-me`：同一场访谈，换成一个 AI 绝不会自己触发的名字。
> 和 grill-with-docs 的区别：在项目目录里时用 `grill-with-docs`：同一场访谈，并且边聊边把术语记进 `GLOSSARY.md`（术语表）和 ADR（架构决策记录）。
> 和 wayfinder 的区别：事情大到一个会话装不下时用 `wayfinder`：它画一张地图，在里头的一张张决策票（decision ticket）里做访谈。
> 和 prototype 的区别：有一个靠聊说不清的问题（东西该长什么样、用起来什么感觉）时用 `prototype`：先做个一次性的原型，再回来接着聊。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/grilling.md

### handoff
> 干什么：把当前对话整理成一份交接文档：一个 Markdown 文件，写在系统的临时目录里而不是工作区，一个全新的 AI 读完就能接着干。作者强调它给你的是「可带走」，不是「压缩」。
> 什么时候用：只在活儿要换地方时用，共四种情况：换一个 AI 工具、换一个目录或仓库（最常见的是原型目录）、把活交给同事、中途分出一个支线让别人做。同一个工具、同一个目录里接着干，不需要它。
> 例句：handoff 下一步要把这个原型搬进主仓库，帮我写一份给下一个会话的交接文档
> 我的用法：把当前 Context 压成可交给另一个 Agent/Session 的 Markdown
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/handoff.md

### to-questionnaire
> 干什么：把一个你自己定不了的决定变成一份问卷：一个 Markdown 文档，交给掌握答案的那个人，让他有空时填，或者你们开会时一起过。它追问的是「这份问卷怎么发」，也就是发给谁、要拿回什么，而不追问话题本身。
> 什么时候用：一个决定卡在另一个人的脑子里时：客户、领域专家、定业务规则的负责人、不在一起办公的同事。常见情况是访谈进行到一半，有些问题不该由你来答，就在同一个对话里用它，把这些问题先拿出去问别人。
> 例句：to-questionnaire 结算规则只有财务负责人清楚，帮我出一份给他的问卷
> 我的用法：关键答案掌握在别人手里时，生成调查问卷
> 和 grill-me 的区别：答案在你自己脑子里时用 `grill-me`；在别人脑子里时用 `to-questionnaire`。
> 和 grill-with-docs 的区别：答案在代码里时，用 `grill-with-docs`。
> 和 prototype 的区别：谁的脑子里都还没有答案、需要先做个东西让人有东西可反应时，用 `prototype`。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/to-questionnaire.md

### wait-what
> 干什么：你没看懂 AI 刚才那段话时用它，AI 会把刚才说的重新讲一遍：补上你缺的上下文，用大白话，并用你项目 `GLOSSARY.md`（术语表）里的词。这个技能本身只有三行，作者说这是有意的设计。
> 什么时候用：一发现自己开始跳着看就用。比如 AI 开始用自己发明的术语、一句话里塞了五个缩写、或者讲了一个决定却没交代它的前提。只有你知道自己什么时候跟不上了，所以 AI 不会自己用它。
> 例句：wait-what 上一段没看懂，换个说法再讲一遍
> 我的用法：AI 刚才说了一堆没看懂的东西，让它重新解释
> 和 grill-with-docs 的区别：`wait-what` 是事后补救一条没看懂的消息；想从一开始就不出现听不懂的术语，用 `grill-with-docs`，它会先把双方共用的语言定下来。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/wait-what.md

### teach
> 干什么：把你运行它的那个目录变成一个长期的教学工作区，用一节节短小、自成一体的 HTML 课，跨多次会话教你一个主题。它不凭模型自己已知的东西讲：先找可靠的资料记进 `RESOURCES.md`，每节课里都标出处；任务、资料、课程和你学到哪了，都存成目录里的文件。
> 什么时候用：学习本身就是那个项目的时候：一门语言、一个框架、刚接手的代码库、瑜伽、着色器、一项认证。只想顺口问一句解释，不是用它的时候。
> 例句：teach 我想用这个目录系统学一下 React 的服务器组件，每次学一点
> 我的用法：用 repo 做长期课程环境
> 和 grill-me 的区别：想把自己已经有的想法磨得更锐利，用 `grill-me`；要学全新的东西，用 `teach`。
> 和 handoff 的区别：被追问时碰到不懂的东西，别停下访谈去学。先用 `handoff` 把活转到一个教学目录，在那里用 `teach` 学，学完再回去接着聊。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/teach.md

### writing-for-agents
> 干什么：一份「写给 AI 看的文档」的写作参考：技能、`AGENTS.md` 或 `CLAUDE.md`、spec（规格说明）、运行时提示词、README，凡是 AI 要读的文档都算。它的默认改法是删，不是解释：AI 本来就知道的句子白占上下文（context），不改变任何行为。
> 什么时候用：创建或修改技能、改 `AGENTS.md` 或 `CLAUDE.md` 时，AI 会按需自己用它；其他凡是 AI 要读的文档（你的文档、spec、任务票、系统提示词），需要时自己喊它。判断标准只有一句：这份东西是不是 AI 要读的。它管文档读起来怎么样，不管文档里装什么知识。
> 例句：帮我看看这份 AGENTS.md，哪些句子是 AI 本来就知道、可以删掉的
> 我的用法：专门教写 AGENTS.md、CLAUDE.md、Skills
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/writing-for-agents.md

## 界面设计

### frontend-design
> 干什么：做新界面或改造已有界面时用的设计指导。它先出一份设计方案（配色、字体、版式、原则），对照需求查有没有落入套路，再照着改好的方案写代码，让界面有自己的视觉身份，不像模板默认值。
> 什么时候用：新建界面，或者要给已有界面换个视觉形象的时候；要定美学方向和字体排版，又不想让人一眼看成模板的时候。
> 例句：给这个产品官网先出设计方案，别做成模板脸
> 我的用法：最好的前端设计工具
> 和 `design-taste-frontend` 的区别：按两位作者各自的介绍，`frontend-design` 是设计指导，建新界面或改造已有界面时先出设计方案再写代码；`design-taste-frontend` 是直接建出或重做公司网站，建完由检查器在真实浏览器里把关。
> 上游：https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md

### design-taste-frontend
> 干什么：让 AI 建出 figma.com、x.ai 那个水准的公司网站，而不是拼一个通用的落地页。每次建站用一套设计系统、真实照片和真实产品界面，建完由检查器在真实浏览器里把关。前提是 Node 22 以上，以及 Chrome、Edge 或 Chromium；空目录会出一个静态页，已有的 React、Vue、Svelte、Astro、Tailwind 项目按原技术栈做。
> 什么时候用：要建、设计、重做、换风格、打磨或审查落地页、公司官网、产品页、店铺、咖啡店、酒店、工作室、SaaS（软件即服务）、AI、开发者工具或游戏网站的时候；有人说页面「像模板、像 AI 做的」也用它。
> 例句：帮这家设计工作室做一个官网，别做成通用落地页
> 我的用法：设计创意与艺术指导，让 AI 生成有独特视觉风格的网站
> 和 `hallmark` 的区别：按两位作者各自的介绍，`design-taste-frontend` 让 AI 建或重做公司网站；`hallmark` 不会主动碰已有的设计，要点名才动。
> 进货单名：taste
> 上游：https://github.com/Leonxlnx/taste-skill

### hallmark
> 干什么：给网站和新页面做设计，目标是看着像人做的、不像 AI 生成的。它先定一条底线，再从五十套主题里发三套让你挑，围绕访客要办的事搭页面，建完在真实浏览器里检查那些一眼像机器做的痕迹。
> 什么时候用：你让 AI 建或设计新东西的时候。已有的设计它不会主动碰，必须你点名：`hallmark audit <path>` 只出报告，`hallmark redesign <path>` 重做并保留内容和接线。
> 例句：hallmark audit ./src 先只出报告，我看完再决定要不要 redesign
> 我的用法：最终审查、优化、迭代现有界面，设计质量控制工具链
> 和 `frontend-design` 的区别：按两位作者各自的介绍，`hallmark` 不会主动碰已有的设计，必须点名才动；`frontend-design` 新建界面和改造已有界面都管。
> 进货单名：impeccable
> 上游：https://github.com/Nutlope/hallmark

### frontend-slides
> 干什么：帮不会设计的人做出好看的网页演示。可以从零新建，也可以把 PowerPoint 文件转成网页版，产出是一个单文件网页（HTML），在浏览器里就能放。
> 什么时候用：要做一套演示、给演讲或路演做幻灯片，或者想把 PPT、PPTX 转成网页的时候；不懂设计、说不出喜欢什么风格也没关系，它会先生成 3 个视觉预览让你挑。
> 例句：frontend-slides 给我的 AI 创业项目做一份路演幻灯片
> 我的用法：幻灯片制作
> 上游：https://github.com/zarazhangrui/frontend-slides

## 办公文档

### docx
> 干什么：替你新建、读取、编辑 Word 文档（`.docx`）和 Word 模板（`.dotx`），产出排好版的 Word 文件。
> 什么时候用：要新建、读取或编辑 `.docx`、`.dotx` 文件的时候：做带目录、标题、页码的专业文档，写报告、备忘录、信件，抽取或重新整理内容，插入或替换图片，处理修订和批注。不用于 PDF、电子表格、Google Docs 和跟文档生成无关的编程任务。
> 例句：帮我把这份季度总结做成 Word 文档，要带目录和页码
> 我的用法：办公四件套
> 上游：https://github.com/anthropics/skills/blob/main/skills/docx/SKILL.md

### pdf
> 干什么：跟 PDF 文件有关的操作都归它。能读出文字和表格、合并、拆分、旋转页面、加水印、新建 PDF、填表单、加密解密、提取图片，也能给扫描件做 OCR（光学字符识别，把图片上的字变成能搜的文字）。
> 什么时候用：你提到某个 `.pdf` 文件，或者要生成一份 PDF 的时候。
> 例句：用 pdf 把 report.pdf 里的表单字段提取出来
> 我的用法：办公四件套
> 上游：https://github.com/anthropics/skills/blob/main/skills/pdf/SKILL.md

### pptx
> 干什么：替你新建、读取、编辑 PowerPoint 文件（`.pptx`）和 PowerPoint 模板（`.potx`），产出一套幻灯片文件。
> 什么时候用：只要碰到 `.pptx` 或 `.potx` 文件，不管它是输入还是输出：新建一套幻灯片或路演稿，读出里面的文字，修改已有的演示，合并拆分，处理模板、版式和演讲者备注。你提到「幻灯片」「演示」或这类文件名时也算。
> 例句：把这份产品介绍做成 10 页的幻灯片，再写上演讲者备注
> 我的用法：办公四件套
> 上游：https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md

### xlsx
> 干什么：替你新建、读取、编辑、修复电子表格文件（比如 `.xlsx`、`.csv`），产出一份表格文件。
> 什么时候用：电子表格文件是主要输入或输出的时候：读取、编辑、修复表格，加列、算公式、做格式和图表、清洗脏数据，从零或从别的数据源建一张新表，或者把乱表格整理成规范的表。不用于主要交付物是 Word 文档、HTML（网页）报告、独立脚本、数据库管道或 Google Sheets 的 API（程序接口）集成的时候，哪怕中间会用到表格数据。
> 例句：帮我在销售表里加一列同比增长，再把脏数据清一下
> 我的用法：办公四件套
> 上游：https://github.com/anthropics/skills/blob/main/skills/xlsx/SKILL.md

## 收尾与审计

### neat-freak
> 干什么：干完活之后的知识收尾。它把你这次改的东西，和项目里的文档、`CLAUDE.md` / `AGENTS.md` 这类规则文件、Agent 记忆对齐一遍，还会检查项目规则有没有被真的执行，最后给你一份变更摘要。
> 什么时候用：每次在 Agent 里干完一件事、要关窗口之前。典型情形是代码改了七八轮，文档还是最初那一版，或者记忆、规则文件里写的东西早就不对了。纯写代码、整理数据或周报这类事不会用到它，它只管项目知识的收尾。
> 例句：跑一下洁癖，把这个项目的文档和记忆整理一下
> 我的用法：每次干活后收尾，保持文件结构整洁
> 上游：https://github.com/KKKKhazix/khazix-skills#-neat-freak洁癖

### less-is-more
> 干什么：给一个代码项目、人工流程或打算做的自动化做一次深度审计：先从必须交付的结果倒推最短路径，再找出能整段省掉的需求、服务或流程，以及改完怎么验收。默认只看不动，以整条任务或主要成本项净减少 90% 为目标。
> 什么时候用：想给一个代码项目、人工流程或打算做的自动化做简化审计的时候。它默认只读，只出审计报告；如果决定实施，可以接着说「请只实施第一项，用同一份样例验证改动前后」。
> 例句：less-is-more 请从必要结果倒推，遍历这个项目的完整路径，逐项质疑需求、模块和流程，找可以整组试删的工作
> 上游：https://github.com/Childho/less-is-more
