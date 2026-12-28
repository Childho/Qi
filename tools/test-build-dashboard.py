#!/usr/bin/env python3
"""dashboard 生成器的自测，重点是「技能」板块（速查文件的解析、校验、和进货单的对账、渲染）
和「工作六步法」板块（那一页原样收录：指纹、逐字比对、结构坏了要报错）。

用法：python tools/test-build-dashboard.py   （退出码 0 = 全部通过）

只读仓库文件，不写任何东西，不生成 dashboard.html。
"""

import hashlib
import importlib.util
import re
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path

# 载入生成器时不要在 tools/ 下留字节码缓存
sys.dont_write_bytecode = True

REPO = Path(__file__).resolve().parent.parent


def load_generator():
    spec = importlib.util.spec_from_file_location("build_dashboard", REPO / "tools" / "build-dashboard.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GOOD = """# 技能速查

> 说明一行。

## 写代码
### suite
> 进货单名：suite 全集
> 干什么：一套流程技能
> 什么时候用：做项目的时候
> 怎么说：suite 从哪开始
> 常规顺序：先问清 `ask` → 再动手 `build` / `plan`
> 遇到 小活：`ask` → `build`
> 遇到 大活：`plan` → `build`
> 上游：https://example.com/suite
#### ask
> 干什么：把需求问清楚
> 上游：https://example.com/ask
#### build
> 干什么：把代码写出来
#### plan
> 干什么：画地图

## 办公
### single
> 干什么：处理文档
> 什么时候用：有文档的时候
> 怎么说：帮我把这份文档整理一下
> 上游：https://example.com/single
#### build
> 干什么：另一个技能里同名的子技能
"""

SCENES = """# 工作流手册

## 场景 × 推荐 Flow

| 场景 | 推荐 Flow |
|---|---|
| 做界面 | `suite` → `single` |
| 改一改 | `ask` → `single` |
"""


def expect_error(bd, text, *words, groups=None):
    try:
        if groups is None:
            bd.parse_skill_guide(text, "test.md")
        else:
            bd.parse_scenes(text, groups, "test.md")
    except bd.GuideError as exc:
        assert all(word in str(exc) for word in words), f"报错信息对不上：{exc!r} 里找不到 {words}"
        return
    raise AssertionError(f"应当报错却没有报：{words}")


def test_parse(bd):
    note, groups = bd.parse_skill_guide(GOOD, "test.md")
    assert note == ["说明一行。"], note
    assert [g["title"] for g in groups] == ["写代码", "办公"]
    suite, single = groups[0]["entries"][0], groups[1]["entries"][0]
    assert suite["name"] == "suite" and suite["line"] == 6
    assert suite["fields"] == {
        "进货单名": "suite 全集", "干什么": "一套流程技能", "什么时候用": "做项目的时候",
        "怎么说": "suite 从哪开始", "上游": "https://example.com/suite",
    }
    assert suite["normal"] == {"line": 11, "steps": [
        {"label": "先问清", "names": ["ask"]}, {"label": "再动手", "names": ["build", "plan"]}]}
    assert [(c["label"], c["line"], [s["names"] for s in c["steps"]]) for c in suite["cases"]] == [
        ("小活", 12, [["ask"], ["build"]]), ("大活", 13, [["plan"], ["build"]])]
    assert [(s["name"], s["line"], s["fields"]) for s in suite["subs"]] == [
        ("ask", 15, {"干什么": "把需求问清楚", "上游": "https://example.com/ask"}),
        ("build", 18, {"干什么": "把代码写出来"}),
        ("plan", 20, {"干什么": "画地图"}),
    ]
    assert single["normal"] is None and single["cases"] == []
    assert "进货单名" not in single["fields"]
    assert [s["name"] for s in single["subs"]] == ["build"], "子技能只在同一个技能内不许重名"
    # 有子技能的技能可以不写「怎么说」
    bd.parse_skill_guide(GOOD.replace("> 怎么说：suite 从哪开始\n", ""), "test.md")
    # 字数刚好卡在上限：通过
    bd.parse_skill_guide(
        GOOD.replace("处理文档", "字" * 30).replace("有文档的时候", "字" * 40)
        .replace("把需求问清楚", "字" * 25).replace("一套流程技能", "字 字" * 15),
        "test.md",
    )


def test_parse_errors(bd):
    expect_error(bd, GOOD.replace("> 上游：https://example.com/suite\n", ""), "第 6 行", "suite", "缺少「上游」")
    expect_error(bd, GOOD.replace("> 什么时候用：有文档的时候\n", ""), "第 24 行", "single", "缺少「什么时候用」")
    # single 有子技能，删掉子技能后「怎么说」就成了必填
    expect_error(bd, GOOD.replace("> 怎么说：帮我把这份文档整理一下\n", "")
                  + "### bare\n> 干什么：a\n> 什么时候用：b\n> 上游：https://e.com\n", "bare", "「怎么说」")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么：处理文档\n> 我的用法：随手用"), "不认识的键「我的用法」")
    expect_error(bd, GOOD.replace("> 干什么：画地图", "> 干什么：画地图\n> 什么时候用：画的时候"), "子技能 plan", "不认识的键「什么时候用」")
    expect_error(bd, GOOD.replace("#### plan\n> 干什么：画地图\n", "#### plan\n"), "第 20 行", "子技能 plan", "缺少「干什么」")
    expect_error(bd, GOOD.replace("#### plan\n", "#### plan\n> 干什么：a\n> 干什么：b\n"), "写了两遍")
    expect_error(bd, GOOD.replace("## 写代码\n### suite", "## 写代码\n#### 孤儿\n### suite"), "子技能要写在某个技能条目之下")
    expect_error(bd, GOOD.replace("#### plan\n", "#### single\n> 干什么：和技能重名\n#### plan\n"), "子技能 single", "重名")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么：审计 /Users/x/y"), "本机路径", "/Users/")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么：审计 ~/.zcode"), "本机路径")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么：审计 C:\\Users\\x"), "本机路径")
    expect_error(bd, GOOD + "\n### single\n> 干什么：a\n> 什么时候用：b\n> 怎么说：c\n> 上游：https://e.com\n", "重复")
    expect_error(bd, GOOD.replace("#### build", "#### Build Skills"), "只能用字母")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么:处理文档"), "全角冒号")
    expect_error(bd, "### orphan\n> 干什么：a\n", "## 分组")
    expect_error(bd, GOOD.replace("https://example.com/single", "http://example.com/single"), "https")
    expect_error(bd, GOOD.replace("https://example.com/ask", "http://example.com/ask"), "子技能 ask", "https")
    expect_error(bd, GOOD + "\n## 空分组\n", "空分组", "下面没有技能")
    expect_error(bd, GOOD + "\n这是一行散落的文字\n", "无法识别")
    expect_error(bd, GOOD.replace("> 干什么：处理文档", "> 干什么：处理文档\n> 干什么：再来一遍"), "写了两遍")
    expect_error(bd, GOOD.replace("## 办公\n", "## 办公\n> 放错位置的说明\n"), "只放文件开头")
    expect_error(bd, GOOD.replace("## 办公\n", "## 办公\n##### 五级标题\n"), "只用到")
    expect_error(bd, GOOD.replace("## 办公\n", "## 办公\n# 又一个一级标题\n"), "一级标题只能有一个")
    # 字数上限
    expect_error(bd, GOOD.replace("处理文档", "字" * 31), "「干什么」31 字，超过 30 字")
    expect_error(bd, GOOD.replace("有文档的时候", "字" * 41), "「什么时候用」41 字，超过 40 字")
    expect_error(bd, GOOD.replace("把需求问清楚", "字" * 26), "子技能 ask", "「干什么」26 字，超过 25 字")
    # 流程
    expect_error(bd, GOOD.replace("先问清 `ask`", "先问清 `nope`"), "第 11 行", "「常规顺序」", "nope 不是")
    expect_error(bd, GOOD.replace("`ask` → `build`", "`ask` → `nope`"), "「遇到 小活」", "nope 不是")
    expect_error(bd, GOOD.replace("> 上游：https://example.com/single", "> 遇到 试试：`plan`\n> 上游：https://example.com/single"),
                 "plan 不是", "子技能")
    expect_error(bd, GOOD.replace("先问清 `ask`", "先问清 `ask` 再问一遍"), "说明放在技能名前面")
    expect_error(bd, GOOD.replace("`build` / `plan`", "`build` 和 `plan`"), "用 / 隔开")
    expect_error(bd, GOOD.replace("先问清 `ask`", "先问清 `ask"), "反引号要成对")
    expect_error(bd, GOOD.replace("先问清 `ask`", "先问清 `   `"), "反引号里要写技能名")
    expect_error(bd, GOOD.replace("先问清 `ask` → 再动手", "先问清 `ask` → → 再动手"), "空步骤")
    expect_error(bd, GOOD.replace("> 遇到 小活：", "> 遇到："), "「遇到」后面要写情况")
    expect_error(bd, GOOD.replace("> 遇到 大活：", "> 遇到 小活："), "「遇到 小活」写了两遍")
    expect_error(bd, GOOD.replace("> 上游：https://example.com/suite", "> 常规顺序：`ask`"), "「常规顺序」写了两遍")


def test_scenes(bd, groups):
    scenes = bd.parse_scenes(SCENES, groups, "test.md")
    assert [(s["scene"], s["entries"], [x["names"] for x in s["steps"]]) for s in scenes] == [
        ("做界面", ["single", "suite"], [["suite"], ["single"]]),
        ("改一改", ["single", "suite"], [["ask"], ["single"]]),
    ]
    expect_error(bd, SCENES.replace("`suite` → `single`", "`ask` → `plan`"), "只记跨技能", groups=groups)
    expect_error(bd, SCENES.replace("`suite` → `single`", "`build` → `single`"), "重名", groups=groups)
    expect_error(bd, SCENES.replace("`suite` → `single`", "`nope` → `single`"), "不是速查里的技能", groups=groups)
    expect_error(bd, SCENES.replace("| 做界面 | `suite` → `single` |", "| 做界面 |"), "两列", groups=groups)


def expect_coverage_error(bd, groups, own, listed, *words):
    try:
        bd.check_skill_coverage(groups, own, listed, "test.md")
    except bd.GuideError as exc:
        assert all(word in str(exc) for word in words), f"报错信息对不上：{exc!r} 里找不到 {words}"
        return
    raise AssertionError(f"应当报错却没有报：{words}")


def test_coverage(bd, groups):
    """进货单和 skills/ 里的每个技能都要有一条速查，每条速查也要对应收录的某个技能。"""
    bd.check_skill_coverage(groups, set(), {"single", "suite 全集"}, "test.md")
    expect_coverage_error(bd, groups, set(), {"single", "suite 全集", "pdf"}, "「pdf」没有对应条目")
    expect_coverage_error(bd, groups, {"extra"}, {"single", "suite 全集"}, "「extra」没有对应条目")
    expect_coverage_error(bd, groups, set(), {"suite 全集"}, "single", "找不到")


def test_render(bd, note, groups, scenes):
    html = bd.skills_html(note, groups, scenes)
    assert html.count('<details class="skill-item"') == 2
    assert '<details class="skill-item" id="skill-suite" name="skill">' in html
    assert ('<span class="skill-name">suite</span><span class="skill-alias">进货单里叫 suite 全集</span>'
            '<span class="skill-one">一套流程技能</span><span class="skill-n">3 个子技能</span>') in html
    assert '<span class="skill-name">single</span><span class="skill-one">处理文档</span><span class="skill-n">1 个子技能</span>' in html
    assert html.count('class="skill-alias"') == 1, "条目名和进货单名一样时不显示别名"
    # 「怎么说」是详情里最该被直接拿去用的一句：单独标出来，好给它一个舞台
    assert ('<dl class="skill-facts"><dt>什么时候用</dt><dd>做项目的时候</dd>'
            '<dt class="say">怎么说</dt><dd class="say">suite 从哪开始</dd></dl>') in html
    assert ('<dt>什么时候用</dt><dd>有文档的时候</dd>'
            '<dt class="say">怎么说</dt><dd class="say">帮我把这份文档整理一下</dd>') in html
    # 常规顺序：步骤说明 + 可点的技能名，多个候选用 / 隔开
    assert ('<p class="label">常规顺序</p><span class="flow">'
            '<span class="step"><span class="step-label">先问清</span><a class="skill-link" href="#skill-suite--ask">ask</a></span>'
            '<span class="arrow" aria-hidden="true">→</span>'
            '<span class="step"><span class="step-label">再动手</span>'
            '<a class="skill-link" href="#skill-suite--build">build</a> / '
            '<a class="skill-link" href="#skill-suite--plan">plan</a></span></span>') in html
    # 遇到什么情况
    assert '<p class="label">遇到什么情况</p><ul class="cases"><li><span class="case-name">小活</span><span class="flow">' in html
    assert '<span class="case-name">大活</span>' in html
    # 跨技能的场景：画进它涉及的每一个技能；同一个名字指向各自的子技能
    assert html.count('<p class="label">和其他技能搭配</p>') == 2
    assert html.count('<span class="case-name">做界面</span>') == 2
    assert html.count('<span class="case-name">改一改</span>') == 2
    assert '<a class="skill-link" href="#skill-suite--ask">ask</a>' in html
    assert '<a class="skill-link" href="#skill-suite--build">build</a>' in html
    assert '<a class="skill-link" href="#skill-single--build">build</a>' not in html, "重名的子技能不能被场景表引用"

    # 跨技能场景里写了别人的子技能：先报它所属的技能；在谁的详情里，就不报谁自己的
    def owned(sub: str) -> str:
        return ('<a class="skill-link" href="#skill-suite">suite</a>'
                '<span class="step-label" aria-hidden="true">·</span><span class="sr-only">的</span>'
                f'<a class="skill-link" href="#skill-suite--{sub}">{sub}</a>')

    assert html.count(owned("ask")) == 1, "「改一改」里的 ask 属于 suite：只在 single 的详情里报所属技能"
    # 一步里混着技能本身和别人的子技能：技能本身没有上级，它后面的子技能要重新报
    mixed = bd.parse_scenes("## 场景 × 推荐 Flow\n| 做东西 | 一起 `ask` / `single` / `plan` |\n", groups, "test.md")
    mixed_html = bd.skills_html([], groups, mixed)
    alone = ('<a class="skill-link" href="#skill-suite--ask">ask</a> / '
             '<a class="skill-link" href="#skill-single">single</a> / '
             '<a class="skill-link" href="#skill-suite--plan">plan</a>')
    reported = owned("ask") + " / " + '<a class="skill-link" href="#skill-single">single</a>' + " / " + owned("plan")
    assert mixed_html.count(alone) == 1 and mixed_html.count(reported) == 1
    # 子技能：一句话；有上游的名称是链接，没有的是普通文字
    assert ('<p class="label">3 个子技能</p><ul class="subs">'
            '<li id="skill-suite--ask"><a class="sub-name" href="https://example.com/ask" target="_blank" rel="noopener">ask</a>'
            '<span class="sub-one">把需求问清楚</span></li>'
            '<li id="skill-suite--build"><span class="sub-name">build</span><span class="sub-one">把代码写出来</span></li>') in html
    assert '<li id="skill-single--build"><span class="sub-name">build</span><span class="sub-one">另一个技能里同名的子技能</span></li>' in html
    assert html.count('>作者介绍 ↗</a>') == 2
    assert '<p class="skills-note">说明一行。</p>' in html
    # 没有说明、没有跨技能场景时照样成立
    bare = bd.skills_html([], groups, [])
    assert "skills-note" not in bare and "和其他技能搭配" not in bare
    assert bare.count('<details class="skill-item"') == 2
    # 详情内部再折一层：情况超过 5 组、子技能超过 6 个才折，摘要行写明数量；
    # 折层不带 name，不进技能行的互斥组
    more = GOOD.replace("> 遇到 大活：`plan` → `build`",
                        "> 遇到 大活：`plan` → `build`\n" + "\n".join(
                            f"> 遇到 情况{i}：`ask` → `plan`" for i in range(3, 8)))
    more = more.replace("#### plan\n> 干什么：画地图",
                        "#### plan\n> 干什么：画地图\n" + "\n".join(
                            f"#### n{i}\n> 干什么：第 {i} 个" for i in range(4, 8)))
    _, more_groups = bd.parse_skill_guide(more, "test.md")
    more_html = bd.skills_html([], more_groups, [])
    assert ('<details class="skill-block sub-fold"><summary><span class="chev" aria-hidden="true"></span>'
            '<span>遇到什么情况 · 7 种情况</span></summary><div class="sub-fold-body"><ul class="cases">'
            ) in more_html
    assert ('<details class="skill-block sub-fold"><summary><span class="chev" aria-hidden="true"></span>'
            '<span>7 个子技能</span></summary><div class="sub-fold-body"><ul class="subs">') in more_html
    assert '<p class="label">7 个子技能</p>' not in more_html
    assert 'sub-fold" name=' not in more_html
    # 转义：值里的尖括号不能变成标签（注进「什么时候用」，它的上限够放这段）
    evil = GOOD.replace("> 什么时候用：有文档的时候", "> 什么时候用：有文档的时候 <script>alert(1)</script> <b>x</b>")
    _, evil_groups = bd.parse_skill_guide(evil, "test.md")
    evil_html = bd.skills_html([], evil_groups, [])
    assert "<script>alert(1)</script>" not in evil_html and "&lt;script&gt;" in evil_html
    # 技能名是真正的链接，脚本禁用时也能跳；可点样式不靠脚本启用
    assert "is-interactive" not in html and "tabindex" not in html


def test_inventory(bd):
    """进货单里的技能名：一格多个、带括号别名的都要取对。"""
    own, listed = bd.collect_inventory_skill_names()
    assert own == {"less-is-more"}, own
    assert listed == {"docx", "pdf", "pptx", "xlsx", "frontend-design", "frontend-slides", "taste",
                      "impeccable", "mattpocock 全集", "neat-freak"}, listed


# 收录时那一页的指纹（换行按 LF 算，不受各机器 git 设置影响）。它变了，说明有人动过 docs/work-six-steps.html：
# 那一页约定原样收录、一字不动——确认是仓库所有者亲手改的，再把这里换成报错里给的新值。
SIX_SHA256 = "e2e27f486c36dedebd3489b26de7462ae8a244926d983368f9cd18f93f564cf7"


class _PageTexts(HTMLParser):
    """测试用，故意和生成器的读法分开写：页面里 h1/h2/h3/p/blockquote/li/textarea 的文字原样收下，不跳过任何区域。"""

    TAGS = {"h1", "h2", "h3", "p", "blockquote", "li", "textarea"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.buf, self.items = None, []

    def handle_starttag(self, tag, attrs):
        if self.buf is None and tag in self.TAGS:
            self.buf = [tag, []]

    def handle_endtag(self, tag):
        if self.buf and self.buf[0] == tag:
            self.items.append((tag, "".join(self.buf[1])))
            self.buf = None

    def handle_data(self, data):
        if self.buf:
            self.buf[1].append(data)


def test_six_steps(bd):
    """工作六步法：那一页没被动过；读出来的结构对；原页每段文字在面板里逐字都在、提示词能整段复制；结构坏了要报错。"""
    raw = (REPO / bd.SIX_FILE).read_bytes()
    digest = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
    assert digest == SIX_SHA256, (
        f"{bd.SIX_FILE} 和收录时不一样了。它约定原样收录、一字不动："
        f"确认是仓库所有者亲手改的，再把 SIX_SHA256 换成 {digest}")
    text = raw.decode("utf-8")
    page = bd.parse_six_page(text)
    assert [b["kind"] for b in page["blocks"]] == ["part", "part", "part", "steps", "part"], "原页五个部分的顺序"
    assert [b["id"] for b in page["blocks"] if b["kind"] == "part"] == ["start", "write", "example", "case"]
    steps = next(b for b in page["blocks"] if b["kind"] == "steps")["steps"]
    part_prompts = sum(k == "prompt" for b in page["blocks"] if b["kind"] == "part" for k, _ in b["items"])
    assert len(steps) == 6 and part_prompts == 4, "六步，加上快速开始、通用写作和写作示范里的两段"
    assert [s["quote"] for s in steps].count("") == 5, "只有第一步带格言"

    html = bd.render()
    board = html[html.index('<section id="six-steps"'):html.index('<section id="mcp"')]
    texts = _PageTexts()
    texts.feed(text)
    # 测试这边的读法先自证：收到的段数 = 页面里这些标签出现的次数，一段都没漏
    tags = ("h1", "h2", "h3", "p", "blockquote", "li")
    assert len(texts.items) == text.count("<textarea") + sum(text.count(f"<{t}>") for t in tags)
    for tag, value in texts.items:
        if tag == "textarea":
            assert board.count(f'<pre class="six-prompt-text">{escape(value)}</pre>') == 1, f"提示词原文变了：{value[:16]}…"
            assert board.count(f'<template class="p-body">{escape(value)}</template>') == 1, f"这段要能整段复制：{value[:16]}…"
        else:
            flat = re.sub(r"\s+", " ", value).strip()
            assert escape(flat) in board, f"原页这段文字在面板里找不到：{flat[:24]}…"
    assert board.count('<details class="six-step"') == 6 == board.count(' name="six-step"'), "六步一步一行，同时只开一行"
    assert '<span class="sec-count">6 步</span>' in board
    anchors = [board.index(f'id="{a}"') for a in ("six-start", "six-write", "six-example", "six-list", "six-case")]
    assert anchors == sorted(anchors), "板块里的顺序要和原页一致"

    def expect_page_error(broken, *words):
        try:
            bd.parse_six_page(broken, "page.html")
        except bd.PageError as exc:
            assert all(w in str(exc) for w in words), f"报错信息对不上：{exc!r} 里找不到 {words}"
            return
        raise AssertionError(f"应当报错却没有报：{words}")

    expect_page_error(" \n", "空的")

    def prompts_of(parsed):
        return ([v for b in parsed["blocks"] if b["kind"] == "part" for k, v in b["items"] if k == "prompt"]
                + [s["prompt"] for b in parsed["blocks"] if b["kind"] == "steps" for s in b["steps"]])

    # 漏写一个收尾标签：那段提示词在外层关掉时收尾，文字一个不少，也不串进别的段
    assert prompts_of(bd.parse_six_page(text.replace("</textarea>", "", 1))) == prompts_of(page)
    # 某一步的提示词整个没了：报错并指明是第几步
    expect_page_error(re.sub(r'<textarea id="text6"[^>]*>.*?</textarea>', "", text, count=1, flags=re.S), "第 2 步")
    expect_page_error(text.replace('class="six"', 'class="sx"'), "没找到六步法")
    expect_page_error(text.replace("一、探索", "一、探索 /Users/x/y"), "本机路径")
    print(f"  工作六步法：指纹一致，{len(steps)} 步、{len(steps) + part_prompts} 段提示词，原页 {len(texts.items)} 段文字逐字都在")


def test_real_files(bd):
    """仓库里的真实文件：速查和进货单对得上，整页能生成，清单行、可点的名字都对得上。"""
    note, groups, _ = bd.collect_skill_guide()
    if not groups:
        print("  （仓库里还没有 docs/skills-guide.md，跳过）")
        return
    scenes = bd.parse_scenes((REPO / bd.FLOW_FILE).read_text(encoding="utf-8"), groups)
    html = bd.render()
    entries = [e for g in groups for e in g["entries"]]
    total, subs = len(entries), sum(len(e["subs"]) for e in entries)
    assert html.count('<details class="skill-item"') == total
    assert html.count('<li id="skill-') == subs
    assert f'<span class="sec-count">{total} 项</span>' in html
    ids = re.findall(r'id="(skill-[^"]+)"', html)
    assert len(ids) == len(set(ids)) == total + subs, "技能或子技能的 id 重复"
    links = set(re.findall(r'class="skill-link" href="#([^"]+)"', html))
    assert links <= set(ids), sorted(links - set(ids))
    # 情况超过 5 组、子技能超过 6 个的技能，详情里要折起来；折层数量和数据对得上
    folds = sum(len(e["cases"]) > 5 for e in entries) + sum(len(e["subs"]) > 6 for e in entries)
    assert folds and html.count('<details class="skill-block sub-fold">') == folds, "折叠层的数量对不上"
    for section in ("tp-skills", "guide"):  # 旧的三个技能板块已经合成一个
        assert f'<section id="{section}"' not in html

    def section_count(sid):
        return int(re.search(rf'<section id="{sid}"[^>]*>.*?<span class="sec-count">(\d+)', html, re.S).group(1))

    # 首屏资产条：五段按类别排、数量真实、每段指向存在的章节，合计等于副标题里的总数
    segs = re.findall(r'<a class="seg( empty)?" data-category="([\w-]+)" href="#([\w-]+)" style="flex-grow:(\d+);--w:(\d+)%"', html)
    assert [s[1] for s in segs] == ["skills", "plugins", "prompts", "six-steps", "mcp"], "资产条的类别或顺序不对"
    assert not any(s[0] for s in segs)
    counts = {s[1]: int(s[3]) for s in segs}
    assert sum(counts.values()) == int(re.search(r"<b>共 (\d+) 项</b>", html).group(1))
    assert counts["skills"] == section_count("skills") == total, "首屏的技能数应该等于技能条目数"
    assert counts["six-steps"] == section_count("six-steps") == 6, "首屏的六步法数应该等于页面里的步骤数"
    order = re.findall(r'<section id="([\w-]+)"', html)
    assert order == ["skills", "plugins", "tp-plugins", "prompts", "core-prompt", "six-steps", "mcp", "plan"], order
    toc = re.search(r'<nav class="toc"[^>]*>(.*?)</nav>', html, re.S).group(1)
    assert re.findall(r'href="#([\w-]+)"', toc) == order, "目录要和章节同一顺序"
    section_ids = set(re.findall(r'<section id="([^"]+)"', html))
    assert all(s[2] in section_ids for s in segs), "资产条的每一段都要指向存在的章节"
    per_category: dict[str, int] = {}
    for category, count in re.findall(r'<section id="[\w-]+" data-category="([\w-]+)"[^>]*>.*?<span class="sec-count">(\d+)', html, re.S):
        per_category[category] = per_category.get(category, 0) + int(count)
    assert counts == {c: per_category[c] for c in counts}, "某一类的数量应该等于它各章节数量之和"
    top = max(counts.values())
    assert [int(s[4]) for s in segs] == [round(int(s[3]) / top * 100) for s in segs], "窄屏横条的长度不对"
    shown = re.findall(r'aria-label="[^"]+"><span class="seg-n">(\d+)<small>', html)
    assert [int(n) for n in shown] == [int(s[3]) for s in segs], "段里显示的数量要和分宽用的数量一致"
    assert html.count('<dt class="say">怎么说</dt>') == html.count('<dd class="say">') >= 1
    # 每个相对时间都带着日期，页面打开时脚本才能按当时的时间重算
    rels = re.findall(r'<span class="rel( fresh)?" data-date="(\d{4}-\d\d-\d\d)">', html)
    assert rels and html.count('<span class="rel') == len(rels), "有不带日期的相对时间"
    print(f"  真实文件：{total} 个技能、{subs} 个子技能、{len(scenes)} 个跨技能场景，"
          f"首屏资产 {sum(counts.values())} 项（{' / '.join(str(c) for c in counts.values())}），相对时间 {len(rels)} 处")


def test_hero(bd):
    """首屏：资产条按真实数量分宽、每段指向这一类的第一个章节，某一类是 0 项也不消失；相对时间带上日期。"""
    from datetime import datetime, timezone

    categories = {"skills": "技能", "plugins": "插件", "prompts": "提示词", "mcp": "MCP 模板"}
    # 插件、提示词各有两个章节：资产条该指向排在最前的那个
    first = {"skills": "skills", "plugins": "plugins", "prompts": "prompts", "mcp": "mcp", "plan": "plan"}
    snap = datetime(2026, 12, 7, 21, 30, tzinfo=timezone.utc)
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    day = today.strftime("%Y-%m-%d")

    html = bd.hero_html(snap, today, {"skills": 11, "plugins": 3, "prompts": 10, "mcp": 3}, categories, first)
    assert "<h1>资产面板</h1>" in html and "可视化资产面板" not in html
    assert "<b>共 27 项</b>" in html and "技能、插件、提示词和 MCP 模板" in html
    segs = re.findall(
        r'<a class="seg( empty)?" data-category="(\w+)" href="#([\w-]+)" style="flex-grow:(\d+);--w:(\d+)%" aria-label="([^"]+)">',
        html)
    assert [(s[1], int(s[3]), s[2], s[5]) for s in segs] == [
        ("skills", 11, "skills", "技能 11 项"), ("plugins", 3, "plugins", "插件 3 项"),
        ("prompts", 10, "prompts", "提示词 10 项"), ("mcp", 3, "mcp", "MCP 模板 3 项")]
    assert [int(s[4]) for s in segs] == [100, 27, 91, 27], "窄屏横条的长度：最多的那一类算 100%"
    assert re.findall(r'aria-label="[^"]+"><span class="seg-n">(\d+)<small>', html) == ["11", "3", "10", "3"], \
        "段里显示的数量要和分宽、读屏用的数量一致"
    # 日期章只记生成的时刻；下面那行留给没脚本的浏览器，有脚本时换成「多久以前」
    assert (f'<time class="stamp" datetime="2026-12-07T21:30+00:00" title="快照生成于 2026-12-07 21:30" '
            'aria-label="快照生成于 2026-12-07 21:30"><span class="stamp-y">2026</span>'
            '<span class="stamp-d">12.07</span></time>') in html
    assert '<p class="snap-rel">快照 · 2026-12-07 21:30</p>' in html
    assert (f'<p class="commit"><span>仓库最近提交</span><time datetime="{day}">{day}</time> '
            f'<span class="rel fresh" data-date="{day}">今天</span></p>') in html

    # 某一类一项都没有：占个固定宽度，照样指向它的章节；全部为 0 也不能除零
    zero = bd.hero_html(snap, None, {"skills": 4, "plugins": 0, "prompts": 2, "mcp": 0}, categories, first)
    assert ('<a class="seg empty" data-category="plugins" href="#plugins" style="flex-grow:0;--w:0%" '
            'aria-label="插件 0 项">') in zero
    assert '<a class="seg" data-category="skills"' in zero and zero.count('class="seg empty"') == 2
    assert "<b>共 6 项</b>" in zero and "<p class=\"commit\"><span>仓库最近提交</span>未提交 —</p>" in zero
    assert bd.hero_html(snap, None, dict.fromkeys(categories, 0), categories, first).count("--w:0%") == 4

    # 相对时间：生成时算一遍当兜底，同时带上日期
    old = datetime(2026, 11, 21, tzinfo=timezone.utc)
    assert re.fullmatch(r'<span class="rel" data-date="2026-11-21">\d+ 天前</span>', bd.rel_html(old))
    assert bd.rel_html(None) == "—"
    assert (f'<td class="when fresh" data-label="变更"><time title="{day}" datetime="{day}">'
            f'<span class="rel fresh" data-date="{day}">今天</span><span class="d"> · {today:%m-%d}</span></time></td>') == bd.when_cell(today)
    assert '<td class="when" data-label="变更"><time title="2026-11-21"' in bd.when_cell(old)
    assert 'class="when fresh"' not in bd.when_cell(old)


def main():
    checks = [
        ("说明文件解析", None),
        ("格式校验", None),
        ("跨技能场景", None),
        ("和进货单对账", None),
        ("技能板块渲染", None),
        ("首屏与相对时间", None),
        ("工作六步法", None),
        ("进货单技能名", None),
        ("仓库真实文件", None),
    ]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    bd = load_generator()
    test_parse(bd)
    test_parse_errors(bd)
    _, groups = bd.parse_skill_guide(GOOD, "test.md")
    test_scenes(bd, groups)
    test_coverage(bd, groups)
    scenes = bd.parse_scenes(SCENES, groups, "test.md")
    test_render(bd, ["说明一行。"], groups, scenes)
    test_hero(bd)
    test_six_steps(bd)
    test_inventory(bd)
    test_real_files(bd)
    print(f"全部通过：{len(checks)} 组检查")
    return 0


if __name__ == "__main__":
    sys.exit(main())
