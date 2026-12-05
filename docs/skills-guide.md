# 技能速查

> 介绍取自各技能作者的说法，每条附原文链接；「常规顺序」是常用的先后走法。

## 写代码

### mattpocock
> 进货单名：mattpocock 全集
> 干什么：一套 AI 写代码的流程技能，从想清楚管到验收
> 什么时候用：在项目里用 AI 做开发，不知道下一步该干嘛的时候
> 怎么说：ask-matt 我有个想法但不知道从哪开始，该用哪个技能
> 常规顺序：初始化 `setup-matt-pocock-skills` → 明确需求 `grill-me` / `grill-with-docs` → 写文档 `to-spec` → 拆任务 `to-tickets` → 写代码 `implement` → 验证 `tdd` → 验收 `code-review` → 查根因（出问题时）`diagnosing-bugs`
> 遇到 小功能：`grill-with-docs` → `implement`
> 遇到 中型功能：`grill-with-docs` → `to-spec` → `to-tickets` → `implement`
> 遇到 界面拿不准：`grill-with-docs` → `prototype` → `grill-with-docs` → `to-spec` → `implement`
> 遇到 大型项目：`wayfinder` → `to-spec` → `to-tickets` → `implement`
> 遇到 Bug：`diagnosing-bugs` → `code-review`
> 遇到 接口怎么用不确定：`research` → `grill-with-docs` → `to-spec`
> 遇到 老项目越来越乱：`improve-codebase-architecture` → `grill-with-docs` → `to-spec` → `implement`
> 遇到 别人提来的 Issue：`triage` → `implement`
> 上游：https://github.com/mattpocock/skills
#### setup-matt-pocock-skills
> 干什么：第一次用这套之前，先把当前项目配置好
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/setup-matt-pocock-skills.md
#### grill-with-docs
> 干什么：动手前让 AI 把需求一条条问清楚，并记进文档
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/grill-with-docs.md
#### to-spec
> 干什么：把聊清楚的方案整理成一份文档
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md
#### to-tickets
> 干什么：把方案拆成一张张能独立开工的任务
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-tickets.md
#### implement
> 干什么：照着文档把代码写出来
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/implement.md
#### implement-spec
> 干什么：把文档拆出的所有任务一口气并行做完
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/implement-spec.md
#### tdd
> 干什么：先写测试，再写代码
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/tdd.md
#### code-review
> 干什么：审一遍改动：合不合规范，有没有做对需求
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/code-review.md
#### diagnosing-bugs
> 干什么：疑难 bug 先查清根因，再动手改
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/diagnosing-bugs.md
#### pr
> 干什么：给改动写一段别人一眼看懂的 PR 说明
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/pr.md
#### retro
> 干什么：干完活回头看：AI 哪里费劲，环境怎么改
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/retro.md
#### ask-matt
> 干什么：不知道该用哪个技能时，问它
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/ask-matt.md
#### wayfinder
> 干什么：项目太大一次聊不完，先画地图再分批定
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/wayfinder.md
#### triage
> 干什么：把别人提的 bug 和需求一条条分拣清楚
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/triage.md
#### improve-codebase-architecture
> 干什么：扫一遍代码，找出哪些模块值得重新整理
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/improve-codebase-architecture.md
#### domain-modeling
> 干什么：把项目里大家共用的词定清楚
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/domain-modeling.md
#### codebase-design
> 干什么：想清楚一个模块怎么分：接口多小、边界在哪
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/codebase-design.md
#### prototype
> 干什么：聊不清就先做个简单版本，看一眼再定
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/prototype.md
#### research
> 干什么：读官方文档和源码，查清一件事并留出处
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/research.md
#### wizard
> 干什么：把只有人能点的步骤做成向导，带着一步步做
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/wizard.md
#### grill-me
> 干什么：有想法但没想清楚，让 AI 一轮轮追问你
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md
#### grilling
> 干什么：几个访谈技能共用的追问方法，很少直接用
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/grilling.md
#### handoff
> 干什么：把当前对话写成交接文档，换个地方接着干
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/handoff.md
#### to-questionnaire
> 干什么：答案在别人脑子里时，帮你出一份问卷
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/to-questionnaire.md
#### wait-what
> 干什么：没看懂 AI 刚才的话，让它换大白话重讲
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/wait-what.md
#### teach
> 干什么：把当前目录变成教室，一次次教你学会一个主题
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/teach.md
#### writing-for-agents
> 干什么：教你写 AI 读的文档：能删的句子就删
> 上游：https://github.com/mattpocock/skills/blob/main/docs/productivity/writing-for-agents.md

## 做网页和界面

### frontend-design
> 干什么：做新界面或改版前，先出设计方案再写代码
> 什么时候用：新建界面，或想给界面换个视觉风格的时候
> 怎么说：给这个产品官网先出设计方案，别做成模板脸
> 上游：https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md

### design-taste-frontend
> 进货单名：taste
> 干什么：让 AI 做出有设计感的公司官网，不像模板
> 什么时候用：要建或重做官网、产品页、落地页的时候
> 怎么说：帮这家设计工作室做一个官网，别做成通用落地页
> 上游：https://github.com/Leonxlnx/taste-skill

### impeccable
> 干什么：把界面做得更好：调风格、做评审、上线前收尾
> 什么时候用：界面已经有了、想改得更好的时候；新建页面也能用，网页和手机 App 界面都行
> 怎么说：/impeccable init（先点 impeccable，空一格写命令名，每个命令都这样）
> 常规顺序：每个项目先来一次 `init` → 已有界面再记下设计规范 `document` → 先评一轮 `critique` → 挑子技能照着改，如 `polish`
> 遇到 太素、没性格：`bolder`
> 遇到 太花、太吵：`quieter`
> 遇到 要一份评审打分：`critique`
> 遇到 查无障碍和性能：`audit`
> 遇到 上线前最后一遍：`polish`
> 遇到 手机上显示不对：`adapt`
> 上游：https://github.com/pbakaus/impeccable
#### init
> 干什么：项目开始时用一次，记下产品是给谁用的
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/init.md
#### document
> 干什么：读现有代码，总结出一份设计规范
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/document.md
#### shape
> 干什么：写代码前先问一轮，定下设计方案
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/shape.md
#### extract
> 干什么：把重复出现的样式和组件抽出来统一复用
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/extract.md
#### critique
> 干什么：设计评审：按可用性标准打分，排出先改哪
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/critique.md
#### audit
> 干什么：技术质量检查：无障碍、性能、各屏宽度，出报告
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/audit.md
#### bolder
> 干什么：把太保守、太平淡的设计做得更有劲
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/bolder.md
#### quieter
> 干什么：把太花、太吵的设计降下来
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/quieter.md
#### distill
> 干什么：删掉页面上不需要的东西，只留本质
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/distill.md
#### colorize
> 干什么：给一片灰的界面加上颜色
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/colorize.md
#### typeset
> 干什么：修字体、字号和层级，让文字读着舒服
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/typeset.md
#### layout
> 干什么：修间距、节奏和主次关系
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/layout.md
#### animate
> 干什么：加有用的动画和交互反馈
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/animate.md
#### delight
> 干什么：加个性和让人记得住的小细节
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/delight.md
#### overdrive
> 干什么：做超出常规的硬核效果：着色器、弹簧动效
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/overdrive.md
#### polish
> 干什么：上线前最后一轮：对齐、间距、细节
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/polish.md
#### harden
> 干什么：补齐上线要用的：报错、多语言、文字溢出
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/harden.md
#### clarify
> 干什么：改界面上的文案和提示，让人一看就懂
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/clarify.md
#### adapt
> 干什么：适配不同设备和屏幕大小
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/adapt.md
#### optimize
> 干什么：找出并修好界面卡顿、加载慢
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/optimize.md
#### onboard
> 干什么：设计新手引导、空页面状态
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/onboard.md
#### live
> 干什么：在浏览器里点选元素，现场换着方案看
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/live.md
#### generate
> 干什么：说清要哪个元素，一次生成好几个版本挑
> 上游：https://github.com/pbakaus/impeccable/blob/main/.agents/skills/impeccable/reference/generate.md

## 办公文档和演示

### docx
> 干什么：新建、读取、编辑 Word 文档
> 什么时候用：要处理 .docx 文件的时候：写报告、改内容、加目录页码
> 怎么说：帮我把这份季度总结做成 Word 文档，要带目录和页码
> 上游：https://github.com/anthropics/skills/blob/main/skills/docx/SKILL.md

### pdf
> 干什么：读、合并、拆分、加水印、填表，PDF 的活都归它
> 什么时候用：你提到某个 .pdf 文件，或要生成 PDF 的时候
> 怎么说：用 pdf 把 report.pdf 里的表单字段提取出来
> 上游：https://github.com/anthropics/skills/blob/main/skills/pdf/SKILL.md

### pptx
> 干什么：新建、读取、编辑 PowerPoint 幻灯片
> 什么时候用：碰到 .pptx 或 .potx 文件的时候，不管是读还是写
> 怎么说：把这份产品介绍做成 10 页的幻灯片，再写上演讲者备注
> 上游：https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md

### xlsx
> 干什么：新建、读取、编辑、修复 Excel 表格
> 什么时候用：电子表格是主要输入或输出的时候：清洗数据、加公式、做图表
> 怎么说：帮我在销售表里加一列同比增长，再把脏数据清一下
> 上游：https://github.com/anthropics/skills/blob/main/skills/xlsx/SKILL.md

### frontend-slides
> 干什么：帮不会设计的人做出好看的网页幻灯片
> 什么时候用：要做演讲或路演的幻灯片，或把 PPT 转成网页
> 怎么说：frontend-slides 给我的 AI 创业项目做一份路演幻灯片
> 上游：https://github.com/zarazhangrui/frontend-slides

## 收尾整理

### neat-freak
> 干什么：干完活后做收尾：对齐文档、规则和 AI 记忆
> 什么时候用：每次在 AI 里干完一件事、准备关窗口之前
> 怎么说：跑一下洁癖，把这个项目的文档和记忆整理一下
> 上游：https://github.com/KKKKhazix/khazix-skills#-neat-freak洁癖

### less-is-more
> 干什么：审计一件事哪里能整段省掉，越简越好
> 什么时候用：想给一个项目、流程或自动化做简化的时候
> 怎么说：less-is-more 从必要结果倒推，逐项质疑这个项目的需求和流程
> 上游：https://github.com/Childho/less-is-more
