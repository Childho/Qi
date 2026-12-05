#!/usr/bin/env python3
"""dashboard 生成器的自测，重点是「技能速查」的解析、校验和渲染。

用法：python tools/test-build-dashboard.py   （退出码 0 = 全部通过）

只读仓库文件，不写任何东西，不生成 dashboard.html。
"""

import importlib.util
import re
import sys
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
> 说明两行。

## 工作流
### to-spec
> 干什么：把对话整理成 **spec**（规格说明）。
> 什么时候用：需求定了以后。
> 例句：to-spec 把刚才聊的写成 spec
> 我的用法：需求明确之后
> 和 implement 的区别：只写文档。
> 和 `to-tickets` 的区别：它拆任务。
> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md

### implement
> 干什么：照着 spec 写代码
> 什么时候用：开始写代码
> 例句：implement 把这张票做完
> 进货单名：impl
> 上游：https://example.com/implement

## 自研
### less-is-more
> 干什么：审计
> 什么时候用：任何时候
> 例句：less-is-more 审计当前项目
> 上游：https://example.com/lim
"""

TO_SPEC_UPSTREAM = "> 上游：https://github.com/mattpocock/skills/blob/main/docs/engineering/to-spec.md\n"


def expect_error(bd, text, *words):
    try:
        bd.parse_skill_guide(text, "test.md")
    except bd.GuideError as exc:
        assert all(word in str(exc) for word in words), f"报错信息对不上：{exc!r} 里找不到 {words}"
        return
    raise AssertionError(f"应当报错却没有报：{words}")


def scenes_of(flows, name):
    """某个技能出现在哪些场景里（按场景表顺序）。"""
    return [s["scene"] for s in flows["scenes"] if name in [p.strip() for p in s["flow"].split("→")]]


def test_parse(bd):
    note, groups = bd.parse_skill_guide(GOOD, "test.md")
    assert note == ["说明一行。", "说明两行。"], note
    assert [g["title"] for g in groups] == ["工作流", "自研"]
    assert [e["name"] for e in groups[0]["entries"]] == ["to-spec", "implement"]
    first = groups[0]["entries"][0]
    assert first["line"] == 7, first
    assert first["diff"] == [("implement", "只写文档。"), ("to-tickets", "它拆任务。")], first["diff"]
    assert first["fields"]["干什么"] == "把对话整理成 **spec**（规格说明）。"
    assert "进货单名" in groups[0]["entries"][1]["fields"] and "进货单名" not in first["fields"]


def test_parse_errors(bd):
    expect_error(bd, GOOD.replace(TO_SPEC_UPSTREAM, ""), "第 7 行", "to-spec", "缺少「上游」")
    expect_error(bd, GOOD.replace("> 干什么：审计\n", ""), "缺少「干什么」")
    expect_error(bd, GOOD + "> 颜色：红\n", "不认识的键「颜色」")
    expect_error(bd, GOOD.replace("> 干什么：审计", "> 干什么：审计 /Users/x/y"), "本机路径", "/Users/")
    expect_error(bd, GOOD.replace("> 干什么：审计", "> 干什么：审计 ~/.zcode"), "本机路径")
    expect_error(bd, GOOD.replace("> 干什么：审计", "> 干什么：审计 C:\\Users\\x"), "本机路径")
    expect_error(bd, GOOD + "\n### to-spec\n> 干什么：a\n> 什么时候用：b\n> 例句：c\n> 上游：https://e.com\n", "重复")
    expect_error(bd, GOOD + "\n### To Spec\n> 干什么：a\n> 什么时候用：b\n> 例句：c\n> 上游：https://e.com\n", "只能用字母")
    expect_error(bd, GOOD.replace("> 干什么：审计", "> 干什么:审计"), "全角冒号")
    expect_error(bd, "### orphan\n> 干什么：a\n> 什么时候用：b\n> 例句：c\n> 上游：https://e.com\n", "## 分组")
    expect_error(bd, GOOD.replace("https://example.com/lim", "http://example.com/lim"), "https")
    expect_error(bd, GOOD + "\n## 空分组\n", "空分组", "下面没有技能")
    expect_error(bd, GOOD + "\n这是一行散落的文字\n", "无法识别")
    expect_error(bd, GOOD.replace("> 干什么：审计", "> 干什么：审计\n> 干什么：再来一遍"), "写了两遍")
    expect_error(bd, GOOD.replace("## 自研\n### less-is-more", "## 自研\n> 放错位置的说明\n### less-is-more"), "只放文件开头")
    expect_error(bd, GOOD.replace("## 自研\n", "## 自研\n#### 四级标题\n"), "两级")
    expect_error(bd, GOOD.replace("## 自研\n", "## 自研\n# 又一个一级标题\n"), "一级标题只能有一个")


def test_flows(bd, flows):
    assert [s["n"] for s in flows["steps"]] == list(range(1, len(flows["steps"]) + 1)), flows["steps"]
    assert all(s["title"] and s["body"] for s in flows["steps"])
    assert flows["scenes"] and all(s["scene"] and "→" in s["flow"] for s in flows["scenes"]), flows["scenes"]
    assert len({s["scene"] for s in flows["scenes"]}) == len(flows["scenes"]), "场景名重复"
    for s in flows["scenes"]:
        assert [p.strip() for p in s["flow"].split("→")] == [p for p in (x.strip() for x in s["flow"].split("→")) if p], s


def test_render(bd, note, groups, flows):
    names = {e["name"] for g in groups for e in g["entries"]}
    html = bd.skill_guide_html(note, groups, flows)
    # 卡片：条数、id、标签带全角冒号、进货单名、作者介绍链接
    assert html.count('<li class="card"') == sum(len(g["entries"]) for g in groups)
    for n in sorted(names):
        assert f'<li class="card" id="skill-{n}"' in html, n
    assert '<p><span class="label">干什么：</span>把对话整理成 <strong>spec</strong>（规格说明）。</p>' in html
    assert '<span class="label">我的用法：</span>需求明确之后</p>' in html
    assert '<span class="label">和 to-tickets 的区别：</span>它拆任务。</p>' in html
    assert '<span class="alias">进货单名 impl</span>' in html
    assert 'href="https://example.com/lim" target="_blank" rel="noopener">作者介绍</a>' in html
    # 每个技能所属的场景 = 按场景表算出来的
    for g in groups:
        for e in g["entries"]:
            got = re.search(rf'id="skill-{re.escape(e["name"])}" tabindex="-1" data-scenes="([^"]*)"', html)
            assert got, e["name"]
            assert (got.group(1).split("|") if got.group(1) else []) == scenes_of(flows, e["name"]), e["name"]
    # 流程里和场景里的技能名：有条目的画成按钮，没有的照原样显示
    links = set(re.findall(r'class="skill-link" tabindex="-1" data-skill="([^"]+)"', html))
    in_flows = {p.strip() for s in flows["scenes"] for p in s["flow"].split("→")}
    in_flows |= set(re.findall(r"`([^`]+)`", " ".join(s["body"] for s in flows["steps"])))
    in_flows |= {other for g in groups for e in g["entries"] for other, _ in e["diff"]}
    assert links == in_flows & names, (links, in_flows & names)
    for plain in sorted(in_flows - names):
        # 场景流程里是 <span>，步骤说明里是 <code>，区别行里是纯文字
        assert any(t in html for t in (f"<span>{plain}</span>", f"和 {plain} 的区别", f"<code>{plain}</code>")), plain
    assert 'data-skill="to-tickets"' not in html  # 不在条目里，不可点
    # 技能名按钮在静态页面里不可用 Tab 选中；可点样式由脚本启用
    assert html.count('<button type="button" class="skill-link" tabindex="-1"') == html.count('class="skill-link"')
    assert "is-interactive" not in html
    # 控件默认隐藏，由脚本启用
    assert 'aria-label="搜索技能" hidden>' in html
    assert 'id="guide-scenes" hidden>' in html and 'id="guide-reset" hidden>' in html
    assert html.count('class="scene-flow"') == len(flows["scenes"])
    assert html.count('class="chip"') == len(flows["scenes"])
    assert html.count('<a href="docs/workflows.md"><code>docs/workflows.md</code></a>') == 1
    # 转义：值里的尖括号不能变成标签
    evil = GOOD.replace("> 干什么：审计", "> 干什么：审计 <script>alert(1)</script> <b>x</b>")
    _, evil_groups = bd.parse_skill_guide(evil, "test.md")
    evil_html = bd.skill_guide_html([], evil_groups, flows)
    assert "<script>alert(1)</script>" not in evil_html and "&lt;script&gt;" in evil_html
    # 没有流程文件时只剩说明和卡片
    bare = bd.skill_guide_html(note, groups, {"steps": [], "router": "", "scenes": []})
    assert 'class="steps"' not in bare and 'class="chip"' not in bare and "docs/workflows.md" not in bare
    assert bare.count('<li class="card"') == 3


def test_real_files(bd):
    """仓库里的真实文件：说明能解析，整页能生成，面板里的卡片和可点的技能名都对得上。"""
    note, groups, _ = bd.collect_skill_guide()
    if not groups:
        print("  （仓库里还没有 docs/skills-guide.md，跳过）")
        return
    assert all(len(g["entries"]) for g in groups)
    html = bd.render()
    total = sum(len(g["entries"]) for g in groups)
    assert html.count('<li class="card"') == total, (html.count('<li class="card"'), total)
    card_ids = {m.group(1) for m in re.finditer(r'<li class="card" id="skill-([^"]+)"', html)}
    assert len(card_ids) == total
    link_names = set(re.findall(r'data-skill="([^"]+)"', html))
    assert link_names <= card_ids, sorted(link_names - card_ids)
    assert f'<span class="sec-count">{total} 项</span>' in html
    # 速查不计入首屏资产总数：首屏「技能」数 = 两个旧技能板块的条数之和
    legend = [int(x) for x in re.findall(r'<li data-category="\w+"><span>[^<]*</span><b>(\d+)</b>', html)]
    assert legend and sum(legend) == int(re.search(r'<strong>(\d+)</strong><span>项</span>', html).group(1))

    def section_count(sid):
        return int(re.search(rf'<section id="{sid}"[^>]*>.*?<span class="sec-count">(\d+)', html, re.S).group(1))

    legend_skills = int(re.search(r'<li data-category="skills"><span>[^<]*</span><b>(\d+)</b>', html).group(1))
    assert legend_skills == section_count("skills") + section_count("tp-skills"), "速查被算进了首屏的技能数"
    print(f"  真实文件：{total} 条说明，{len(link_names)} 个可点技能名，首屏资产 {sum(legend)} 项")


def main():
    checks = [
        ("说明文件解析", None),
        ("格式校验（17 种出错情况）", None),
        ("流程手册解析", None),
        ("板块渲染", None),
        ("仓库真实文件", None),
    ]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    bd = load_generator()
    test_parse(bd)
    test_parse_errors(bd)
    flows = bd.parse_flows((REPO / bd.FLOW_FILE).read_text(encoding="utf-8"))
    test_flows(bd, flows)
    note, groups = bd.parse_skill_guide(GOOD, "test.md")
    test_render(bd, note, groups, flows)
    test_real_files(bd)
    print(f"全部通过：{len(checks)} 组检查")
    return 0


if __name__ == "__main__":
    sys.exit(main())
