#!/usr/bin/env python3
"""Qi 资产面板生成器 —— 扫描仓库，生成静态 dashboard.html。

设计决策见 docs/adr/0001-dashboard-static-snapshot.md：
  静态快照 / 仅 Qi 仓库数据源 / 健康度=时间视角无红绿灯 / 生成物不入库。
界面：KARLO 纸墨色系、仓库资产分布、快捷目录、可折叠清单，技能清单点一行原地展开使用详情
      （情况多、子技能多时详情里再折一层），工作六步法一步一行、行上复制、点开看全文，离线可用。

数据来源与解析规则（进货单是给人读的自由格式 markdown，格式大改时同步改这里）：
  1. skills/            目录即收录清单。面板不展示它，只拿目录名核对速查条目齐不齐
  2. third-party.md     进货单，按 `## 节` 分组（跳过"收录规则"）；表格行第一列是名称，可能是
                        `a` / `b` 反引号多列、可能带「（别名）」。面板不展示进货单原文，只拿这些
                        名称核对速查条目：条目的「进货单名」（没写就用条目名）要和它一一对上
  3. plugins/           目录即清单（排除 third-party.md）；有 package.json 的 DSH 插件
                        取版本与 dsh.compatibility，简介取 locale/zh.json meta.description；
                        无 package.json 的独立插件包取 README 的 H1 名称与标题后首段，
                        母本链接取脚本内 INDEPENDENT_PLUGIN_SOURCES（与 SETUP.md 同源）
  4. plugins/third-party.md  固定 5 列：插件|版本|来源|已验证 DSH 版本|用途
  5. prompts/           一条一文件（排除 README.md）；头部 H1=标题，> 用途：，> 来源：
  6. mcp/mcp.template.json   mcp.servers；env 值中 "<本地填写" 计为待填密钥
  7. tasks/todo.md      `## 当前阶段` 文本 + `## 待办` 的 checklist
  8. global/AGENTS.md   用户级通用全局指令，换机恢复的唯一母版
  9. docs/skills-guide.md   技能速查：`## 分组` 下是 `### 技能`，技能下可再挂 `#### 子技能`，条目由若干
                        `> 键：值` 行组成。技能必填：干什么（不超过 30 字，清单行里的一句话）、
                        什么时候用（不超过 40 字）、上游；没有子技能时还要填「怎么说」。可选：进货单名、
                        常规顺序、遇到 某情况。子技能必填：干什么（不超过 25 字），可选：上游。
                        流程写成 `a → b`，技能名用反引号包起来，步骤前可加一句说明。格式不合约定、
                        字数超限、和进货单对不上时都报错、不出面板，不悄悄漏掉内容；不许出现本机路径
  10. docs/workflows.md 标题含「场景」的两列表：多个技能怎么串着用。每行至少串起两个技能，
                        会画进这些技能各自的使用详情；单个技能内部的顺序写在速查里它的「遇到」下。
                        流程里可以直接写子技能名，在别的技能的详情里它会带上所属的技能名
  11. docs/work-six-steps.html  工作六步法：原样收录的一页方法论，文字一字不动（只由仓库所有者亲手改）。
                        只取它的大标题、引言、段落、格言、提示词原文（textarea，换行和空行照留）和编号列表，
                        按原页顺序排进板块；按钮、目录、页脚这些界面文字不要。少了步骤或提示词、出现本机路径，
                        都报错、不出面板

用法：python tools/build-dashboard.py   （在 Qi 仓库根或任意目录均可，自动定位）
"""

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "dashboard.html"
PLACEHOLDER = "<本地填写"

# 独立仓库插件的母本地址（与 SETUP.md《插件同步流程》第 3 步一致）。
# 归档目录须与上游逐字节一致，不能往里加文件，故 Qi 侧在此记录。
INDEPENDENT_PLUGIN_SOURCES = {
    "zcode-tempo": "https://github.com/Childho/zcode-tempo",
}

# 独立仓库 skill 的母本地址（与 SETUP.md《插件同步流程》第 4 步一致），面板不读它。
# 同上，Qi 只归档上游仓库的 skills/<name>/ 子树，不放测试、任务等开发脚手架，母本在此记录。
OWN_SKILL_SOURCES = {
    "less-is-more": "https://github.com/Childho/less-is-more",
}


# ---------- 基础工具 ----------

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def git_last_commit(*paths: str) -> datetime | None:
    """某路径（文件/目录）最后一次提交时间；git 不可用或未提交返回 None。"""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cI", "--", *paths],
            cwd=REPO, capture_output=True, text=True, encoding="utf-8",
        )
        s = out.stdout.strip()
        return datetime.fromisoformat(s) if s else None
    except Exception:
        return None


def days_ago(dt: datetime | None) -> str:
    if dt is None:
        return "—"
    n = (datetime.now(timezone.utc) - dt).days
    return f"{n} 天前" if n > 0 else "今天"


def rel_days(dt: datetime | None) -> int | None:
    return None if dt is None else (datetime.now(timezone.utc) - dt).days


def fmt_date(dt: datetime | None) -> str:
    return dt.strftime("%Y-%m-%d") if dt else "未提交"


def short_day(dt: datetime | None) -> str:
    """窄屏直接显示的短日期（MM-DD），桌面端只留在悬停提示里。"""
    return dt.strftime("%m-%d") if dt else ""


def when_cell(dt: datetime | None) -> str:
    if dt is None:
        return '<td class="when" data-label="变更">—</td>'
    cls = "when fresh" if rel_days(dt) <= 0 else "when"
    day = f'<span class="d"> · {short_day(dt)}</span>'
    return f'<td class="{cls}" data-label="变更"><time title="{fmt_date(dt)}" datetime="{fmt_date(dt)}">{rel_html(dt)}{day}</time></td>'


def rel_html(dt: datetime | None) -> str:
    """「今天 / N 天前」。带上日期，页面打开时由脚本按当时的时间重算，生成时算的只给没脚本的浏览器兜底。"""
    if dt is None:
        return "—"
    fresh = rel_days(dt) <= 0
    return f'<span class="rel{" fresh" if fresh else ""}" data-date="{fmt_date(dt)}">{escape(days_ago(dt))}</span>'


def short_url(text: str) -> tuple[str | None, str, str]:
    """从 'https://github.com/x （注）' 取 (url, 去协议展示文本, 备注)。无 URL 返回 (None, 原文, '')。"""
    text = (text or "").strip()
    m = re.search(r"https?://[^\s（）()\"'「」]+", text)
    if not m:
        return None, text, ""
    url = m.group(0)
    rest = (text[:m.start()] + text[m.end():]).strip()
    disp = re.sub(r"^https?://", "", url).rstrip("/")
    return url, disp, rest


def split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_table_row(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") and s.count("|") >= 2


def is_separator_row(line: str) -> bool:
    return bool(re.match(r"^\|[\s:|-]+\|$", line.strip()))


# ---------- 数据采集 ----------

def collect_inventory_skill_names() -> tuple[set[str], set[str]]:
    """(skills/ 下的目录名, 进货单里的技能名)。面板用它们核对速查条目齐不齐。"""
    own = set()
    base = REPO / "skills"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        if d.is_dir() and not d.name.startswith("."):
            own.add(d.name)
    listed, section = set(), None
    for line in read_text(REPO / "third-party.md").splitlines():
        if line.startswith("## "):
            section = None if line[3:].strip() == "收录规则" else line[3:].strip()
            continue
        s = line.strip()
        if section is None or not is_table_row(s) or is_separator_row(s):
            continue
        first = split_table_row(s)[0].strip(" `")
        if first in ("skill", "插件", "名称"):
            continue
        for part in first.split("/"):
            # `docx` / `pdf` 一格多个；`taste`（taste-skill）取括号前的名字
            name = re.split(r"[（(]", part.replace("`", ""))[0].strip()
            if name:
                listed.add(name)
    return own, listed


def read_readme_summary(d: Path) -> tuple[str, str]:
    """无 package.json 的独立插件包：README 的 H1 作名称、标题后首段作简介。"""
    lines = read_text(d / "README.md").splitlines()
    name = next((l[2:].strip() for l in lines if l.startswith("# ")), d.name)
    desc, seen_title = "", False
    for l in lines:
        s = l.strip()
        if not seen_title:
            seen_title = s.startswith("# ")
        elif s and not s.startswith(("#", ">", "|", "```")):
            desc = s
            break
    return name, desc


def collect_own_plugins() -> tuple[list[dict], datetime | None]:
    items, latest = [], None
    base = REPO / "plugins"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        if not d.is_dir():
            continue
        pkg_text = read_text(d / "package.json")
        if pkg_text:  # DSH 插件包：package.json + locale 提供版本与简介
            pkg = json.loads(pkg_text)
            dsh = pkg.get("dsh", {})
            verified = ", ".join(dsh.get("compatibility", {}).get("dshReleases", {}).keys())
            desc = ""
            for loc in ("zh", "en"):
                meta = json.loads(read_text(d / "locale" / f"{loc}.json") or "{}").get("meta", {})
                desc = desc or meta.get("description", "")
            name, meta_str = (pkg.get("name", d.name),
                              f"v{pkg.get('version', '?')}" + (f" · 已验证 DSH {verified}" if verified else ""))
        else:  # 独立插件包（如 ZCode 桌面插件，无 package.json）：README 取名称与首段简介
            name, desc = read_readme_summary(d)
            meta_str = "独立插件包"
        t = git_last_commit(f"plugins/{d.name}")
        items.append({"name": name, "desc": desc, "meta": meta_str,
                      "src": INDEPENDENT_PLUGIN_SOURCES.get(d.name, ""), "when": t})
        latest = max(latest, t) if latest and t else (t or latest)
    return items, latest


def collect_third_party_plugins() -> tuple[list[dict], datetime | None]:
    items = []
    for line in read_text(REPO / "plugins" / "third-party.md").splitlines():
        s = line.strip()
        if is_table_row(s) and not is_separator_row(s):
            c = [x.strip(" `") for x in split_table_row(s)]
            if len(c) >= 5 and c[0] != "插件":
                items.append({"name": c[0], "ver": c[1], "source": c[2], "dsh": c[3], "desc": c[4]})
    return items, git_last_commit("plugins/third-party.md")


def prompt_body(text: str) -> str:
    """README 约定：第一条 --- 分隔线以下 = 复制区。无分隔线则取全文。"""
    parts = re.split(r"^---\s*$", text, maxsplit=1, flags=re.M)
    body = parts[1] if len(parts) > 1 else text
    return body.strip()


def collect_prompts() -> tuple[list[dict], datetime | None]:
    items, latest = [], None
    base = REPO / "prompts"
    for f in sorted(base.glob("*.md")) if base.is_dir() else []:
        if f.name == "README.md":
            continue
        text = read_text(f)
        head = text.splitlines()
        title = next((l.lstrip("# ").strip() for l in head if l.startswith("# ")), f.stem)
        use = next((re.sub(r"^>\s*用途：?\s*", "", l).strip() for l in head if "用途" in l), "")
        src = next((re.sub(r"^>\s*来源：?\s*", "", l).strip() for l in head if l.startswith("> 来源")), "")
        t = git_last_commit(f"prompts/{f.name}")
        items.append({"name": title, "desc": use, "source": src, "file": f.name,
                      "body": prompt_body(text), "when": t})
        latest = max(latest, t) if latest and t else (t or latest)
    return items, latest


def collect_mcp() -> tuple[list[dict], datetime | None]:
    data = json.loads(read_text(REPO / "mcp" / "mcp.template.json"))
    items = []
    for name, cfg in data.get("mcp", {}).get("servers", {}).items():
        cmd = cfg.get("command", "?") + " " + " ".join(cfg.get("args", []))
        placeholders = sum(1 for v in _iter_strings(cfg) if PLACEHOLDER in v)
        flags = []
        if not cfg.get("enabled", True):
            flags.append("默认停用")
        if placeholders:
            flags.append(f"{placeholders} 项待填密钥")
        items.append({
            "name": name,
            "desc": cfg.get("_note", ""),
            "meta": cmd + (" · " + "、".join(flags) if flags else ""),
        })
    return items, git_last_commit("mcp/mcp.template.json")


def _iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _iter_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _iter_strings(v)


def collect_plan() -> tuple[dict, datetime | None]:
    text = read_text(REPO / "tasks" / "todo.md")
    stage, todos, bucket = "", [], "stage"
    for line in text.splitlines():
        if line.startswith("## "):
            bucket = "todo" if "待办" in line else ("stage" if "当前阶段" in line else "")
        elif bucket == "stage" and line.strip():
            stage = line.strip()
        elif bucket == "todo" and line.strip().startswith("- ["):
            done = "[x]" in line
            body = re.sub(r"^- \[[ xX]\]\s*", "", line).strip()
            todos.append({"done": done, "text": body})
    return {"stage": stage, "todos": todos}, git_last_commit("tasks/todo.md")


# ---------- 技能速查 ----------

GUIDE_FILE = "docs/skills-guide.md"
FLOW_FILE = "docs/workflows.md"
ENTRY_KEYS = ("进货单名", "干什么", "什么时候用", "怎么说", "上游")
SUB_KEYS = ("干什么", "上游")
ENTRY_REQUIRED = ("干什么", "什么时候用", "上游")
LIMITS = {"干什么": 30, "什么时候用": 40}  # 技能条目的字数上限（不计空白）
SUB_LIMIT = 25  # 子技能「干什么」的字数上限
CASE_KEY = re.compile(r"^遇到\s*(.*?)\s*$")
QUOTED = re.compile(r"`([^`]+)`")
NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
LOCAL_PATH = re.compile(r"/Users/|/Volumes/|[A-Za-z]:\\Users|~/\.", re.I)


class GuideError(ValueError):
    """速查文件不合约定。宁可不出面板，也不悄悄漏掉内容。"""


def text_len(text: str) -> int:
    """字数：不计空白。"""
    return len(re.sub(r"\s+", "", text))


def parse_flow(flow: str, where: str) -> list[dict]:
    """'再动手 `build` / `plan`' → [{label: 再动手, names: [build, plan]}]。
    步骤用 → 分隔；一步写成「说明 `技能名`」，说明在前可省略，几个技能名用 / 隔开。"""
    steps = []
    for part in flow.split("→"):
        found = list(QUOTED.finditer(part))
        names = [m.group(1).strip() for m in found]
        label = part[:found[0].start()] if found else part
        after = part[found[-1].end():] if found else ""
        between = "".join(part[a.end():b.start()] for a, b in zip(found, found[1:]))
        if "`" in label + between + after:
            raise GuideError(f"{where}：反引号要成对，技能名写成 `名字`")
        if "" in names:
            raise GuideError(f"{where}：反引号里要写技能名")
        if after.strip(" /") or between.strip(" /"):
            raise GuideError(
                f"{where}：一步写成「说明 `技能名`」，说明放在技能名前面；几个技能名用 / 隔开"
                f"（现在是「{part.strip()}」）"
            )
        label = re.sub(r"\s+", " ", label).strip(" /")
        if not names and not label:
            raise GuideError(f"{where}：有空步骤")
        steps.append({"label": label, "names": names})
    return steps


def check_name(name: str, source: str, no: int) -> None:
    if not NAME_OK.fullmatch(name):
        raise GuideError(f"{source} 第 {no} 行：名称「{name}」只能用字母、数字和 . _ -")


def parse_skill_guide(text: str, source: str = GUIDE_FILE) -> tuple[list[str], list[dict]]:
    """返回 (开头的说明行, 分组列表)。分组 = {title, entries}；
    技能 = {name, line, fields, normal, cases, subs}：normal = {line, steps} 或 None，
    cases = [{label, line, steps}]，子技能 subs = [{name, line, fields}]。"""
    leak = LOCAL_PATH.search(text)
    if leak:
        raise GuideError(
            f"{source} 第 {text.count(chr(10), 0, leak.start()) + 1} 行出现本机路径"
            f"（{leak.group(0)}），这份文件是公开的"
        )
    note: list[str] = []
    groups: list[dict] = []
    group = entry = sub = None
    seen: set[str] = set()
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#### "):
            if entry is None:
                raise GuideError(f"{source} 第 {no} 行：子技能要写在某个技能条目之下")
            name = line[5:].strip()
            check_name(name, source, no)
            if any(s["name"] == name for s in entry["subs"]):
                raise GuideError(f"{source} 第 {no} 行：{entry['name']} 的子技能 {name} 重复")
            sub = {"name": name, "line": no, "fields": {}}
            entry["subs"].append(sub)
        elif line.startswith("### "):
            if group is None:
                raise GuideError(f"{source} 第 {no} 行：技能条目要放在 `## 分组` 之下")
            name = line[4:].strip()
            check_name(name, source, no)
            if name in seen:
                raise GuideError(f"{source} 第 {no} 行：技能 {name} 重复")
            seen.add(name)
            entry = {"name": name, "line": no, "fields": {}, "normal": None, "cases": [], "subs": []}
            sub = None
            group["entries"].append(entry)
        elif line.startswith("## "):
            entry = sub = None
            group = {"title": line[3:].strip(), "entries": []}
            groups.append(group)
        elif line.startswith("#"):
            if group is None:
                continue  # 文件开头的一级标题
            kind = (
                "一级标题只能有一个，放在文件开头"
                if line.startswith("# ")
                else "标题只用到 `#### 子技能` 这一级"
            )
            raise GuideError(f"{source} 第 {no} 行：{kind}")
        elif line.startswith(">"):
            body = line[1:].strip()
            if entry is None:
                if group is not None:
                    raise GuideError(f"{source} 第 {no} 行：说明文字只放文件开头，分组里只放技能条目")
                if body:
                    note.append(body)
                continue
            key, sep, value = body.partition("：")
            key, value = key.strip(), value.strip()
            if not sep or not value:
                raise GuideError(f"{source} 第 {no} 行：要写成「> 键：内容」，用全角冒号")
            target = sub if sub is not None else entry
            who = f"子技能 {target['name']}" if sub is not None else target["name"]
            case = None if sub is not None else CASE_KEY.match(key)
            if key in (SUB_KEYS if sub is not None else ENTRY_KEYS):
                if key in target["fields"]:
                    raise GuideError(f"{source} 第 {no} 行：{who} 的「{key}」写了两遍")
                target["fields"][key] = value
            elif case:
                label = case.group(1)
                if not label:
                    raise GuideError(f"{source} 第 {no} 行：「遇到」后面要写情况，如「遇到 Bug：…」")
                if any(c["label"] == label for c in entry["cases"]):
                    raise GuideError(f"{source} 第 {no} 行：{who} 的「遇到 {label}」写了两遍")
                entry["cases"].append({"label": label, "line": no, "flow": value})
            elif key == "常规顺序" and sub is None:
                if entry["normal"]:
                    raise GuideError(f"{source} 第 {no} 行：{who} 的「常规顺序」写了两遍")
                entry["normal"] = {"line": no, "flow": value}
            else:
                known = "、".join(SUB_KEYS if sub is not None else ENTRY_KEYS)
                hint = "" if sub is not None else "、常规顺序、遇到 某情况"
                raise GuideError(f"{source} 第 {no} 行：{who} 不认识的键「{key}」，可用：{known}{hint}")
        else:
            raise GuideError(f"{source} 第 {no} 行：无法识别，只接受标题和「> 键：内容」")
    validate_skill_guide(groups, source)
    return note, groups


def validate_skill_guide(groups: list[dict], source: str) -> None:
    """格式之外的约定：必填项、字数、流程里的名字要真的存在。流程在这里从原文解析成步骤。"""
    names = {e["name"] for g in groups for e in g["entries"]}
    for group in groups:
        if not group["entries"]:
            raise GuideError(f"{source}：分组「{group['title']}」下面没有技能")
        for entry in group["entries"]:
            f, name, no = entry["fields"], entry["name"], entry["line"]
            for key in ENTRY_REQUIRED:
                if key not in f:
                    raise GuideError(f"{source} 第 {no} 行：{name} 缺少「{key}」")
            if not entry["subs"] and "怎么说" not in f:
                raise GuideError(f"{source} 第 {no} 行：{name} 没有子技能，要写「怎么说」给一句例句")
            if not f["上游"].startswith("https://"):
                raise GuideError(f"{source} 第 {no} 行：{name} 的「上游」要填 https 链接")
            for key, limit in LIMITS.items():
                if text_len(f[key]) > limit:
                    raise GuideError(
                        f"{source} 第 {no} 行：{name} 的「{key}」{text_len(f[key])} 字，超过 {limit} 字，写短些"
                    )
            known = {s["name"] for s in entry["subs"]} | names
            for what, flow in [("常规顺序", entry["normal"])] + [(f"遇到 {c['label']}", c) for c in entry["cases"]]:
                if not flow:
                    continue
                where = f"{source} 第 {flow['line']} 行：{name} 的「{what}」"
                flow["steps"] = parse_flow(flow.pop("flow"), where)
                missing = [n for step in flow["steps"] for n in step["names"] if n not in known]
                if missing:
                    raise GuideError(f"{where}：{missing[0]} 不是它的子技能，也不是速查里的技能")
            for sub in entry["subs"]:
                s, sno = sub["fields"], sub["line"]
                if sub["name"] in names:
                    raise GuideError(f"{source} 第 {sno} 行：子技能 {sub['name']} 和技能重名，改一个")
                if "干什么" not in s:
                    raise GuideError(f"{source} 第 {sno} 行：子技能 {sub['name']} 缺少「干什么」")
                if text_len(s["干什么"]) > SUB_LIMIT:
                    raise GuideError(
                        f"{source} 第 {sno} 行：子技能 {sub['name']} 的「干什么」"
                        f"{text_len(s['干什么'])} 字，超过 {SUB_LIMIT} 字，写短些"
                    )
                if "上游" in s and not s["上游"].startswith("https://"):
                    raise GuideError(f"{source} 第 {sno} 行：子技能 {sub['name']} 的「上游」要填 https 链接")


def collect_skill_guide() -> tuple[list[str], list[dict], datetime | None]:
    """速查文件不在时返回空，板块显示提示；文件在但格式不对、或和进货单对不上则抛错。"""
    if not (REPO / GUIDE_FILE).is_file():
        return [], [], None
    note, groups = parse_skill_guide(read_text(REPO / GUIDE_FILE))
    check_skill_coverage(groups, *collect_inventory_skill_names())
    return note, groups, git_last_commit(GUIDE_FILE, FLOW_FILE, "skills", "third-party.md")


def check_skill_coverage(groups: list[dict], own: set[str], listed: set[str], source: str = GUIDE_FILE) -> None:
    """进货单和 skills/ 里的每个技能都要有一条速查，每条速查也要对应收录的某个技能。"""
    entries = {e["fields"].get("进货单名") or e["name"]: e["name"]
               for g in groups for e in g["entries"]}
    for name in sorted(own | listed):
        if name not in entries:
            raise GuideError(f"{source}：收录的技能「{name}」没有对应条目，补一条；名字对不上时用「进货单名」")
    for key, name in entries.items():
        if key not in own and key not in listed:
            raise GuideError(f"{source}：{name} 这一条（进货单名 {key}）在 skills/ 和进货单里找不到，删掉或改名")


def parse_scenes(text: str, groups: list[dict], source: str = FLOW_FILE) -> list[dict]:
    """workflows.md 里标题含「场景」的两列表：{scene, steps, entries}。
    每行要串起两个以上的技能，才画进这些技能各自的使用详情。"""
    entries = {e["name"] for g in groups for e in g["entries"]}
    subs: dict[str, set[str]] = {}
    for g in groups:
        for e in g["entries"]:
            for s in e["subs"]:
                subs.setdefault(s["name"], set()).add(e["name"])
    owners = {name: name for name in entries}
    # 多个技能都有的子技能指代不清，场景表里只能写它所属的技能名
    owners.update({s: next(iter(es)) for s, es in subs.items() if len(es) == 1})
    scenes, in_table = [], False
    for no, raw in enumerate(text.splitlines(), 1):
        if raw.startswith("## "):
            in_table = "场景" in raw[3:]
        elif in_table and is_table_row(raw.strip()) and not is_separator_row(raw.strip()):
            cells = split_table_row(raw.strip())
            if cells[0] == "场景":
                continue
            if len(cells) < 2:
                raise GuideError(f"{source} 第 {no} 行：场景表要写「场景 | 推荐 Flow」两列")
            where = f"{source} 第 {no} 行：「{cells[0]}」"
            steps = parse_flow(cells[1], where)
            names = [n for step in steps for n in step["names"]]
            unknown = [n for n in names if n not in owners]
            if unknown:
                how = "重名，请写它所属的技能名" if unknown[0] in subs else "不是速查里的技能"
                raise GuideError(f"{where}：{unknown[0]} {how}")
            involved = sorted({owners[n] for n in names})
            if len(involved) < 2:
                raise GuideError(
                    f"{where}：这里只记跨技能的串法，技能名用反引号包起来、至少两个；"
                    "单个技能内部的顺序写到 docs/skills-guide.md 里它的「遇到」下"
                )
            scenes.append({"scene": cells[0], "steps": steps, "entries": involved})
    return scenes


# ---------- 界面 ----------

# ---------- 工作六步法 ----------

SIX_FILE = "docs/work-six-steps.html"
COUNT_UNIT = {"plan": "项待办", "six-steps": "步"}  # 板块标题旁的数量单位，其余板块按「项」


class PageError(ValueError):
    """收录进来的页面读不出约定的结构。宁可不出面板，也不悄悄漏掉内容。"""


class _PageParser(HTMLParser):
    """把 work-six-steps.html 读成按原页顺序排好的内容块，只取文字、不改一个字：
    大标题、引言、段落、格言、提示词原文（textarea，换行和空行照留）、编号列表。
    按钮、侧边目录、打印用的副本、页脚这些界面文字不要。"""

    SKIP_TAGS = {"aside", "nav", "footer", "script", "style", "svg", "button", "label"}
    SKIP_CLASSES = {"banner", "actions", "paper"}
    TEXT_TAGS = {"h1", "h2", "h3", "p", "blockquote", "li", "textarea"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
            "param", "source", "track", "wbr"}
    ITEM_TAG = {"h3": "h3", "p": "p", "blockquote": "quote", "textarea": "prompt"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, set[str]]] = []
        self.skip_from: int | None = None  # 栈里从这一层起是界面文字，不要
        self.buf: list[str] | None = None  # 正在收的一段文字
        self.buf_tag, self.buf_depth = "", 0  # 它的标签，和它的主人在栈里的层数
        self.list: list[str] | None = None  # 正在收的编号列表
        self.part_id = ""
        self.step: dict | None = None  # 六步法里正在读的那一步
        self.title = self.lead = ""
        self.blocks: list[dict] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        attr = dict(attrs)
        classes = set((attr.get("class") or "").split())
        self.stack.append((tag, classes))
        if self.skip_from is None and (tag in self.SKIP_TAGS or classes & self.SKIP_CLASSES):
            self.skip_from = len(self.stack) - 1  # 记下这一层在栈里的位置
        if self.skip_from is not None:
            return
        in_six = any("six" in c for _, c in self.stack[:-1])
        if tag == "div" and "six" in classes:
            self.blocks.append({"kind": "steps", "head": "", "steps": []})
        elif tag == "section" and in_six:
            self.step = {"id": attr.get("id") or "", "head": "", "quote": "", "prompt": "", "notes": []}
        elif tag == "section":
            self.part_id = attr.get("id") or ""
        elif tag == "ol":
            self.list = []
        if self.buf is None and tag in self.TEXT_TAGS:
            self.buf, self.buf_tag, self.buf_depth = [], tag, len(self.stack)

    def handle_startendtag(self, tag, attrs):
        pass  # <path … /> 这类自闭合标签不进栈

    def handle_endtag(self, tag):
        idx = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if idx is None:
            return
        del self.stack[idx:]
        if self.skip_from is not None:
            inside = idx >= self.skip_from  # 关掉的是不要的那一层，或者它里面的东西
            if idx <= self.skip_from:
                self.skip_from = None  # 它自己或者它的外层关上了
            if inside:
                return
        if self.buf is not None and idx < self.buf_depth:
            self._flush()  # 它的主人自己关上了，或者被外层带着关上了（漏写收尾标签也不丢字）
        if tag == "ol" and self.list is not None:
            self._item("ol", self.list)
            self.list = None
        if tag == "section" and self.step is not None:
            self.blocks[-1]["steps"].append(self.step)
            self.step = None

    def handle_data(self, data):
        if self.buf is not None and self.skip_from is None:
            self.buf.append(data)

    def _item(self, kind: str, value) -> None:
        if self.blocks and self.blocks[-1]["kind"] == "part":
            self.blocks[-1]["items"].append((kind, value))

    def _flush(self):
        raw, tag, self.buf = "".join(self.buf), self.buf_tag, None
        text = raw if tag == "textarea" else re.sub(r"\s+", " ", raw).strip()
        if not text:
            return
        if "header" in (t for t, _ in self.stack):  # 页头：大标题和它下面那段引言
            if tag == "h1":
                self.title = text
            elif tag == "p" and not self.lead:
                self.lead = text
        elif self.step is not None:
            if tag == "h2":
                self.step["head"] = text
            elif tag == "blockquote":
                self.step["quote"] = text
            elif tag == "textarea":
                self.step["prompt"] = text
            elif tag == "p":
                self.step["notes"].append(text)
        elif any("six" in c for _, c in self.stack):
            if tag == "h2":  # 「六步法 · 用到哪一步，就复制哪一段」
                self.blocks[-1]["head"] = text
        elif tag == "li":
            if self.list is not None:
                self.list.append(text)
        elif tag == "h2":
            self.blocks.append({"kind": "part", "id": self.part_id, "head": text, "items": []})
        else:
            self._item(self.ITEM_TAG.get(tag, ""), text)


def parse_six_page(raw: str, where: str = SIX_FILE) -> dict:
    """读出来的结构不对就报错：少了步骤、少了提示词、出现本机路径，都不出面板。"""
    if not raw.strip():
        raise PageError(f"{where} 是空的")
    page = _PageParser()
    page.feed(raw)
    page.close()
    if not page.title or not page.lead:
        raise PageError(f"{where} 里没找到大标题或它下面的引言")
    steps = [b for b in page.blocks if b["kind"] == "steps"]
    if len(steps) != 1 or not steps[0]["head"] or not steps[0]["steps"]:
        raise PageError(f"{where} 里没找到六步法（class=\"six\" 下面的步骤）")
    for n, s in enumerate(steps[0]["steps"], 1):
        if not s["head"] or not s["prompt"]:
            raise PageError(f"{where} 的第 {n} 步缺标题或缺提示词")
    texts, prompts = [page.title, page.lead], []
    for b in page.blocks:
        texts.append(b["head"])
        if b["kind"] == "steps":
            for s in b["steps"]:
                texts += [s["head"], s["quote"], s["prompt"], *s["notes"]]
                prompts.append(s["prompt"])
        else:
            if not b["head"]:
                raise PageError(f"{where} 里有一段内容排在所有标题前面")
            for kind, value in b["items"]:
                texts += value if kind == "ol" else [value]
                if kind == "prompt":
                    prompts.append(value)
    if len(prompts) != raw.count("<textarea"):
        raise PageError(f"{where} 里有 {raw.count('<textarea')} 段提示词，只认出 {len(prompts)} 段")
    hit = next((t for t in texts if LOCAL_PATH.search(t)), None)
    if hit:
        raise PageError(f"{where} 里出现了本机路径：{hit}")
    return {"title": page.title, "lead": page.lead, "blocks": page.blocks}


def collect_six_steps() -> tuple[dict | None, datetime | None]:
    raw = read_text(REPO / SIX_FILE)
    if not raw.strip():
        return None, None
    return parse_six_page(raw), git_last_commit(SIX_FILE)


CSS = """
:root {
  color-scheme: light dark;
  --paper: #f4f2eb; --surface: #fffcf6; --ink: #20362d; --muted: #535f55;
  --line: #d8dbce; --hover: #f0f2e8; --accent: #8d442f; --focus: #a15038;
  --forest: #152e26; --hero-ink: #fbf4e5; --hero-muted: #c1ccbc;
  --sel: rgba(21, 46, 38, .12); --hero-accent: #f3a98c;  /* 深绿底上的朱砂：原色太暗，看不清 */
  --skills: #b7cc99; --plugins: #e3ad8b; --prompts: #ebcd80; --six-steps: #c0b0d4; --mcp: #a9c9cd;
  --serif: Georgia, "Noto Serif SC", "Songti SC", SimSun, serif;
  --sans: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  --mono: "Cascadia Mono", Consolas, ui-monospace, monospace;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #181f1c; --surface: #202923; --ink: #eef0e5; --muted: #b6c2b7;
    --line: #3d4a40; --hover: #2c382f; --accent: #efb198; --focus: #f0ad8c;
    --forest: #142d24; --sel: rgba(239, 177, 152, .25);
  }
}
* { box-sizing: border-box }
/* 字号阶梯：12 说明文字 / 13 清单 / 14 详情正文和分组标题 / 16 章节标题 / 20、24 页面标题 */
body { margin: 0; background: var(--paper); color: var(--ink); font: 14px/1.65 var(--sans) }
a { color: var(--accent); text-underline-offset: .2em }
button { color: inherit; font: inherit }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 3px }
::selection { background: var(--sel) }
[hidden] { display: none !important }
code, .mono { font-family: var(--mono) }
code, td, li { overflow-wrap: anywhere }
time, .sec-count, .sec-meta, .skill-n, .skill-group h4 span, td.when,
.seg-n { font-variant-numeric: tabular-nums }
.skip { position: fixed; z-index: 5; top: 12px; left: 12px; padding: 8px 12px;
  background: var(--surface); transform: translateY(calc(-100% - 20px)) }
.skip:focus { transform: none }
.shell { width: min(100% - 80px, 1280px); margin-inline: auto }
.topbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 72px }
.brand { display: flex; align-items: center; gap: 12px; font-weight: 650 }
.seal { display: grid; place-items: center; width: 35px; height: 35px; flex: none; border-radius: 10px;
  background: var(--forest); color: var(--hero-ink); font: 700 20px/1 var(--serif) }

/* ── 首屏：一张摊开的进货单。标题退后，资产条当家 ── */
.hero { padding: clamp(26px, 4.2vw, 52px) clamp(26px, 4.2vw, 52px) clamp(22px, 3.4vw, 42px);
  background: var(--forest); color: var(--hero-ink); border-radius: 20px;
  background-image: radial-gradient(ellipse at 90% 0%, #254334 0%, transparent 64%) }
.hero-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 28px }
.hero h1 { margin: 0 0 10px; font-size: clamp(30px, 3.4vw, 44px); font-weight: 750;
  line-height: 1.18; letter-spacing: 0 }
/* 副标题窄屏折行时只在顿号、空格处断，不把一个词拆到两行 */
.hero p { margin: 0; color: var(--hero-muted); font-size: 14px; text-wrap: balance; word-break: keep-all }
.hero p b { color: var(--hero-ink); font-weight: 600 }
.hero .commit { display: flex; flex-wrap: wrap; gap: 4px 10px; margin-top: 12px; font-size: 12px }
.commit time, .commit .rel { color: var(--hero-ink) }
/* 日期章：只记这份快照是什么时候生成的。下面一行由脚本按打开面板的时间算它有多旧，超过 7 天变朱砂；
   没脚本时那一行留着生成时的绝对时刻 */
.stamp-wrap { flex: none; display: flex; flex-direction: column; align-items: flex-end; gap: 8px }
.stamp { display: flex; flex-direction: column; align-items: center; padding: 10px 14px 9px;
  border: 1px solid rgba(251, 244, 229, .55); border-radius: 7px; color: var(--hero-ink) }
.stamp-y { padding-left: .14em; color: var(--hero-muted); font-size: 11px; line-height: 1.5; letter-spacing: .14em }
.stamp-d { font: 400 26px/1.15 var(--serif) }
.stamp-wrap .snap-rel { margin: 0; color: var(--hero-muted); font-size: 12px; line-height: 1.5; text-align: right }
.stamp-wrap .snap-rel.warn { color: var(--hero-accent) }
.stamp-wrap:has(.warn) .stamp { opacity: .5 }
/* 五类资产的颜色：目录、章节行、资产条共用 */
[data-category="skills"] { --category: var(--skills) }
[data-category="plugins"] { --category: var(--plugins) }
[data-category="prompts"] { --category: var(--prompts) }
[data-category="six-steps"] { --category: var(--six-steps) }
[data-category="mcp"] { --category: var(--mcp) }
/* 资产条：各段按真实数量分宽，每一段都能点，点了跳到这一类资产的第一个章节 */
.band { display: flex; gap: 4px; margin-top: clamp(24px, 3vw, 36px) }
.seg { position: relative; flex: 1 1 0; min-width: 0; display: flex; flex-direction: column;
  align-items: flex-start; gap: 4px; padding: 14px 14px 12px; background: var(--category); color: var(--forest);
  text-decoration: none; cursor: pointer }
/* 右上角的箭头说明这一段能点；悬停时往右挪一点 */
.seg::after { content: "→"; position: absolute; top: 12px; right: 12px; color: rgba(21, 46, 38, .62);
  font-size: 14px; line-height: 1.4 }
.seg:first-child { border-radius: 10px 0 0 10px }
.seg:last-child { border-radius: 0 10px 10px 0 }
.seg-n { font: 400 28px/1.1 var(--serif) }
.seg-n small { margin-left: 4px; color: rgba(21, 46, 38, .75); font: 400 12px/1.2 var(--sans) }
.seg-t { font-size: 13px; font-weight: 650; line-height: 1.45 }
.seg:hover { box-shadow: inset 0 0 0 2px rgba(21, 46, 38, .42) }
.seg:hover .seg-t { text-decoration: underline; text-underline-offset: .25em }
.seg:hover::after { transform: translateX(3px) }
.seg:active { filter: brightness(.93) }
.seg:focus-visible { outline: 2px solid var(--forest); outline-offset: -3px }
/* 这一类一项都没有：不成比例，占个固定宽度，照样能点过去看空章节 */
.seg.empty { flex-grow: 0; min-width: 6em; background: transparent; color: var(--hero-ink);
  box-shadow: inset 0 0 0 1px rgba(251, 244, 229, .4) }
.seg.empty .seg-n small { color: var(--hero-muted) }
.seg.empty::after { display: none }
.seg.empty:hover { box-shadow: inset 0 0 0 2px rgba(251, 244, 229, .75) }
.seg.empty:focus-visible { outline-color: var(--hero-ink) }
@media (max-width: 920px) {
  .seg { padding: 12px 11px 11px }
  .seg-n { font-size: 24px }
  .seg-t { font-size: 12px }
  .seg::after { top: 10px; right: 9px; font-size: 13px }
}
/* 再窄，段里就放不下箭头了：会和数字叠在一起 */
@media (max-width: 740px) {
  .seg::after { display: none }
}

.workspace { --jump-offset: 16px; display: grid; grid-template-columns: minmax(170px, .22fr) minmax(0, 1fr);
  align-items: start; gap: clamp(28px, 4.5vw, 64px); margin-top: 44px }
.directory { position: sticky; top: 22px; border-right: 1px solid var(--line); padding-right: 18px }
.directory h2 { margin: 2px 0 10px 10px; color: var(--muted); font-size: 12px; font-weight: 650 }
.toc { display: grid; gap: 3px }
.toc a { display: flex; align-items: center; position: relative; min-height: 38px; padding: 6px 10px;
  border-radius: 7px; font-size: 13px; color: var(--muted); text-decoration: none }
.toc a:hover, .toc a[aria-current="location"] { background: var(--hover); color: var(--ink) }
.toc a:active { background: var(--line) }
.toc a[aria-current="location"] { font-weight: 700 }
.toc a[aria-current="location"]::before { content: ""; position: absolute; left: 0; height: 16px;
  width: 2px; border-radius: 2px; background: var(--accent) }
.toc .maintenance { margin-top: 6px }

.catalog { min-width: 0; scroll-margin-top: var(--jump-offset) }
.inventory section:focus { outline: none }
.catalog-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 8px 14px; margin: 0 0 12px }
.catalog-head h2 { margin: 0; font-size: 24px; line-height: 1.25; letter-spacing: 0 }
.control, .copy { display: inline-flex; align-items: center; justify-content: center; min-height: 36px;
  color: var(--ink); background: var(--surface); border: 1px solid var(--line); border-radius: 7px;
  padding: 4px 12px; cursor: pointer; font-size: 12px; font-weight: 650; white-space: nowrap }
.control:hover, .copy:hover { background: var(--hover); border-color: var(--muted) }
.control:active, .copy:active { background: var(--line); border-color: var(--muted) }
.inventory { background: var(--surface); border: 1px solid var(--line); border-radius: 13px }
.inventory section + section { border-top: 1px solid var(--line) }
.inventory section { scroll-margin-top: var(--jump-offset) }
.sec-h { margin: 0 }
.sec-head { display: grid; grid-template-columns: 7px minmax(0, 1fr) auto auto 30px;
  gap: 6px 14px; align-items: center; width: 100%; min-height: 63px; padding: 10px 17px 10px 21px;
  border: 0; background: transparent; text-align: left; cursor: pointer }
.sec-head:focus-visible { outline-offset: -3px; border-radius: 7px }
.sec-head:hover:not(:disabled), .sec-head[aria-expanded="true"]:not(:disabled) { background: var(--hover) }
.sec-head:active:not(:disabled) { background: var(--line) }
.inventory section:first-child .sec-head { border-radius: 12px 12px 0 0 }
.inventory section:last-child .sec-head[aria-expanded="false"] { border-radius: 0 0 12px 12px }
.sec-head:disabled { cursor: default; opacity: 1 }
.category-mark { width: 7px; height: 20px; border-radius: 3px; background: var(--category, var(--line)) }
.sec-title { font-size: 16px; line-height: 1.4; font-weight: 700 }
.sec-count { padding: 2px 7px; border-radius: 5px; background: var(--paper);
  font: 600 12px/1.5 var(--sans); white-space: nowrap }
.sec-meta { min-width: 83px; color: var(--muted); font-size: 12px; font-weight: 400; text-align: right; white-space: nowrap }
.fresh { color: var(--accent) }
/* 短日期默认只在悬停提示里（title），窄屏由媒体查询放开显示 */
.when .d, .sec-meta .d { display: none }
.chev { justify-self: end; display: grid; place-items: center; width: 26px; height: 26px;
  border: 1px solid var(--line); border-radius: 7px; color: var(--muted) }
.chev::before { content: ""; width: 6px; height: 6px; border: solid currentColor;
  border-width: 0 1.5px 1.5px 0; transform: translateY(-1px) rotate(45deg) }
.sec-head[aria-expanded="true"] .chev::before { transform: translateY(2px) rotate(225deg) }
.sec-head:disabled .chev { visibility: hidden }
.fold { padding: 4px 21px 16px }

table { width: 100%; border-collapse: collapse }
th { padding: 12px 14px 7px 0; color: var(--muted); font-size: 12px; font-weight: 600;
  border-bottom: 1px solid var(--line); text-align: left; white-space: nowrap }
td { padding: 9px 14px 9px 0; border-bottom: 1px solid var(--line); vertical-align: top; font-size: 13px }
tbody tr:last-child td { border-bottom: 0 }
td:last-child, th:last-child { padding-right: 0 }
td.name { min-width: 100px; font-weight: 650 }
td.name.mono { font-size: 12px }
td.desc, td.meta, td.when { color: var(--muted) }
td.meta { font-size: 12px }
td.unset { color: var(--muted) }
td.when { white-space: nowrap; font-size: 12px }
td.act { text-align: right }
td .src-line { display: block; margin-top: 2px; color: var(--muted); font: 400 12px/1.65 var(--mono) }
.warn, .copy.err { color: var(--accent) }
.copy.ok { color: var(--ink); background: var(--hover); border-color: var(--muted) }
.cmd { display: block }
.flags { display: block; margin-top: 3px; font-size: 12px }
.stage, .empty { margin: 10px 0 3px; color: var(--muted) }
.stage { padding-left: 12px; border-left: 2px solid var(--accent) }
.plan { list-style: none; margin: 12px 0 0; padding: 0 }
.plan li { display: flex; gap: 10px; margin-bottom: 6px }
.plan li::before { content: "—"; color: var(--muted) }
.plan li.done { color: var(--muted) }
.plan li.done::before { content: "✓"; color: var(--accent) }
.core-tools { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 8px 12px; margin: 10px 0 8px }
.core-tools p { margin: 0; color: var(--muted) }
.core-preview summary { display: flex; align-items: center; gap: 10px; min-height: 36px; margin: 0 -8px;
  padding: 4px 8px; cursor: pointer; list-style: none; border-radius: 7px; font-weight: 650 }
.core-preview summary:hover, .core-preview summary:active { background: var(--hover) }
.core-preview summary::-webkit-details-marker { display: none }
.core-preview summary .chev { flex: none; width: 20px; height: 20px; border: 0 }
.core-preview[open] summary .chev::before { transform: translateY(2px) rotate(225deg) }
.core-text { margin: 8px 0 0; max-width: 75ch; padding: 14px; background: var(--paper);
  border-radius: 7px; white-space: pre-wrap; overflow-wrap: anywhere; font: 13px/1.75 var(--mono) }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap }
footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 16px;
  margin: 34px 0 26px; padding-top: 15px; border-top: 1px solid var(--line); color: var(--muted); font-size: 12px }

/* 技能：分组的清单，点一行原地展开使用详情（原生 details，脚本禁用时照样能点） */
.skills-note { margin: 10px 0 14px; color: var(--muted) }
.skill-group { margin: 0 0 18px }
.skill-group:last-child { margin-bottom: 0 }
.skill-group h4 { display: flex; align-items: baseline; gap: 8px; margin: 0 0 6px; font-size: 14px; font-weight: 700 }
.skill-group h4 span { color: var(--muted); font: 400 12px/1.5 var(--sans) }
.skill-list { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line) }
.skill-item { border-bottom: 1px solid var(--line); scroll-margin-top: var(--jump-offset) }
.skill-row { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 10px; padding: 11px 10px;
  cursor: pointer; list-style: none }
.skill-row::-webkit-details-marker { display: none }
.skill-row:hover, .skill-item[open] > .skill-row { background: var(--hover) }
.skill-row:active { background: var(--line) }
.skill-row .chev { flex: none; align-self: center; width: 20px; height: 20px; border: 0 }
.skill-item[open] > .skill-row .chev::before { transform: translateY(2px) rotate(225deg) }
.skill-name { font: 650 13px/1.55 var(--mono); overflow-wrap: anywhere }
.skill-alias, .skill-n { color: var(--muted); font-size: 12px }
.skill-one { flex: 1 1 240px; min-width: 0; font-size: 13px; line-height: 1.6 }
.skill-detail { margin: 0 10px 12px 40px; padding: 12px 16px 11px; border-radius: 9px; background: var(--paper) }
.skill-facts { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 2px 16px; margin: 0 }
.skill-facts dt { color: var(--muted); font-size: 12px; font-weight: 650; line-height: 1.9 }
.skill-facts dd { margin: 0; font-size: 14px; line-height: 1.8 }
/* 「怎么说」是详情里最该被直接拿去用的一句：单独给一个舞台，字放大，左侧一道朱砂 */
.skill-facts dt.say { grid-column: 1 / -1; margin-top: 12px; line-height: 1.5 }
.skill-facts dd.say { grid-column: 1 / -1 }
/* 工作六步法里的格言沿用同一个舞台 */
.skill-facts dd.say, .six-quote { padding: 2px 0 3px 15px; border-left: 3px solid var(--accent);
  font-size: 17px; font-weight: 600; line-height: 1.7 }
.skill-facts dd.say::before, .six-quote::before { content: "「"; color: var(--muted); margin-left: -.42em }
.skill-facts dd.say::after, .six-quote::after { content: "」"; color: var(--muted) }
.skill-block { margin-top: 12px }
.skill-block > .label { margin: 0 0 6px; color: var(--muted); font-size: 12px; font-weight: 650 }
/* 详情内部再折一层：情况、子技能太多时收起，摘要行写明数量。
   做成分隔行而不是盒子套盒子：和清单里的行同一套语言 */
.sub-fold { border-top: 1px solid var(--line) }
.sub-fold > summary { display: flex; align-items: center; gap: 10px; min-height: 40px; margin: 0 -8px;
  padding: 6px 8px; cursor: pointer; list-style: none; border-radius: 7px; font-size: 13px; font-weight: 650 }
.sub-fold > summary::-webkit-details-marker { display: none }
.sub-fold > summary:hover { background: var(--hover) }
.sub-fold > summary:active { background: var(--line) }
.sub-fold > summary .chev { flex: none; width: 20px; height: 20px; border: 0 }
.sub-fold[open] > summary .chev::before { transform: translateY(2px) rotate(225deg) }
.sub-fold-body { padding: 4px 0 8px }
.flow { display: flex; flex-wrap: wrap; align-items: center; gap: 6px }
.flow .step { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 6px; max-width: 100%;
  padding: 3px 9px; border: 1px solid var(--line); border-radius: 7px; background: var(--surface);
  font-size: 12px; line-height: 1.6 }
/* 后面还跟着箭头的步骤框给箭头留位：窄屏上占满一行时，箭头跟在框的右侧，不会被挤到下一行单独成行 */
.flow .step:not(:last-child) { max-width: calc(100% - 2em) }
.step-label { color: var(--muted) }
.arrow { color: var(--muted) }
.skill-link { color: var(--accent); font: 650 12px/1.6 var(--mono); text-decoration: none;
  text-underline-offset: .2em }
.skill-link:hover { color: var(--focus); text-decoration: underline }
.cases { list-style: none; margin: 0; padding: 0; font-size: 14px }
.cases li { display: grid; grid-template-columns: minmax(96px, max-content) minmax(0, 1fr); gap: 2px 16px;
  padding: 6px 0; border-top: 1px solid var(--line); line-height: 1.7 }
.cases li:first-child { border-top: 0; padding-top: 0 }
.case-name { font-weight: 650 }
.subs { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(320px, 100%), 1fr)); gap: 0 20px;
  list-style: none; margin: 0; padding: 0 }
.subs li { padding: 6px 0; scroll-margin-top: var(--jump-offset) }
.sub-name { font: 650 12px/1.7 var(--mono); overflow-wrap: anywhere }
a.sub-name { color: inherit; text-decoration: underline dotted; text-decoration-color: var(--line);
  text-underline-offset: .3em }
a.sub-name:hover { color: var(--accent); text-decoration-color: currentColor }
.sub-one { display: block; color: var(--muted); font-size: 13px; line-height: 1.6 }
.skill-src { margin: 12px 0 0; font-size: 12px }
.flash { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 6px }

/* 工作六步法：原样收录的一页，文字一字不动，只换成面板的排版。
   提示词装在框里、一键复制；六步一步一行，行上就能复制，点开看格言、提示词全文和说明 */
.six-lead-title { margin: 0; font: 700 20px/1.35 var(--serif); letter-spacing: 0 }
.six-lead { margin: 6px 0 0; font-size: 16px; line-height: 1.7 }
.six-h { margin: 24px 0 8px; font-size: 16px; font-weight: 700; line-height: 1.45; scroll-margin-top: var(--jump-offset) }
.six-h5 { margin: 14px 0 2px; font-size: 14px; font-weight: 650; line-height: 1.5 }
.six-p { margin: 6px 0; line-height: 1.75 }
.six-ol { margin: 6px 0; padding-left: 1.5em; line-height: 1.8 }
.six-quote { margin: 12px 0 6px }
.six-prompt { margin: 10px 0 12px; padding: 10px 14px 12px; background: var(--paper); border-radius: 9px }
.six-prompt-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 2px }
.six-prompt-label { color: var(--muted); font-size: 12px; font-weight: 650 }
.six-prompt-text { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; font: 13px/1.75 var(--mono) }
.six-list { border-top: 1px solid var(--line) }
.six-step { border-bottom: 1px solid var(--line); scroll-margin-top: var(--jump-offset) }
.six-row { display: flex; align-items: center; gap: 10px; min-height: 46px; padding: 8px 10px; cursor: pointer; list-style: none }
.six-row::-webkit-details-marker { display: none }
.six-row:hover, .six-step[open] > .six-row { background: var(--hover) }
.six-row:active { background: var(--line) }
.six-row-title { flex: 1 1 12em; min-width: 0; font-size: 14px; font-weight: 650; line-height: 1.55 }
.six-row .chev { flex: none; width: 20px; height: 20px; border: 0 }
.six-step[open] > .six-row .chev::before { transform: translateY(2px) rotate(225deg) }
.six-detail { margin: 0 10px 12px; padding: 12px 16px 6px; border-radius: 9px; background: var(--paper) }
/* 详情里不再套盒子：提示词原文直接排在格言下面，只用一行小字标明 */
.six-prompt-plain { margin: 10px 0 4px; padding: 0; background: transparent }

@media (max-width: 920px) {
  .shell { width: calc(100% - 48px) }
  .workspace { grid-template-columns: 140px minmax(0, 1fr); gap: 22px }
  .directory { padding-right: 12px }
}
@media (max-width: 740px) {
  .workspace { --jump-offset: 144px; display: block; margin-top: 14px }
  .directory { top: 0; z-index: 2; border: 0; padding: 6px 0 10px; margin-bottom: 18px;
    background: var(--paper); border-bottom: 1px solid var(--line) }
  .directory h2 { margin-left: 0 }
  .toc { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px }
  .toc a { justify-content: center; min-height: 44px; padding: 4px; text-align: center;
    line-height: 1.35; background: var(--surface) }
  .toc .maintenance { margin-top: 0 }
}
@media (max-width: 580px) {
  .shell { width: calc(100% - 28px) }
  .topbar { min-height: 60px }
  .brand { font-size: 12px }
  .hero { padding: 22px 20px 20px; border-radius: 15px }
  .hero h1 { margin-bottom: 8px }
  /* 窄屏：标题、副标题、提交时间竖排，日期章缩成一行放在后面 */
  .hero-top { display: grid; grid-template-columns: minmax(0, 1fr); gap: 0 }
  .hero-text { display: contents }
  .hero .commit { margin-top: 12px }
  .stamp-wrap { flex-direction: row; align-items: center; gap: 9px; margin-top: 10px }
  .stamp { flex-direction: row; align-items: baseline; padding: 3px 9px; border-radius: 5px }
  .stamp-y, .stamp-d { padding: 0; color: var(--hero-ink); font: 500 12px/1.6 var(--sans); letter-spacing: .02em }
  .stamp-y::after { content: "." }
  .stamp-wrap .snap-rel { text-align: left }
  /* 资产条改成一类一根横条：窄屏里按比例分段太窄，写不下字；长度仍按真实数量 */
  .band { display: grid; gap: 2px; margin-top: 18px }
  .band .seg { display: grid; grid-template-columns: minmax(4.9em, auto) minmax(0, 1fr) auto; align-items: center;
    gap: 10px; min-height: 44px; padding: 0 6px; border-radius: 7px; background: transparent; color: var(--hero-ink) }
  .band .seg::before { content: ""; grid-column: 2; grid-row: 1; height: 14px; border-radius: 4px;
    background: linear-gradient(to right, var(--category) var(--w), rgba(251, 244, 229, .16) var(--w)) }
  .seg-t { grid-column: 1; grid-row: 1 }
  .band .seg-n { grid-column: 3; grid-row: 1; font: 600 14px/1.4 var(--sans) }
  .band .seg-n small { margin-left: 3px; color: var(--hero-muted); font-weight: 400 }
  .band .seg::after { display: none }
  .band .seg.empty { min-width: 0; box-shadow: none }
  .band .seg:hover { box-shadow: none }
  .band .seg:hover .seg-t { text-decoration: none }
  .band .seg:hover, .band .seg:active { background: rgba(251, 244, 229, .08); filter: none }
  .band .seg:focus-visible { outline-color: var(--hero-ink); outline-offset: -2px }
  .catalog-head h2 { font-size: 20px }
  .sec-head { grid-template-columns: 6px minmax(0, 1fr) auto 26px; gap: 3px 9px; padding: 9px 11px; min-height: 62px }
  .category-mark { grid-row: span 2; width: 6px }
  .sec-title { grid-column: 2; font-size: 14px }
  .sec-count { grid-column: 3; grid-row: 1 / span 2 }
  .sec-meta { grid-column: 2; min-width: 0; text-align: left }
  .chev { grid-column: 4; grid-row: 1 / span 2 }
  .fold { padding: 0 12px 11px }
  /* 触屏没有悬停提示：短日期直接显示出来 */
  .when .d, .sec-meta .d { display: inline }
  thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%) }
  table, tbody { display: block }
  tbody tr { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: start;
    gap: 3px 8px; padding: 9px 0; border-bottom: 1px solid var(--line) }
  tbody tr:last-child { border-bottom: 0 }
  td { grid-column: 1 / -1; padding: 0; border: 0 }
  td.name { min-width: 0; grid-column: 1; grid-row: 1 }
  td.act { grid-column: 2; grid-row: 1 }
  td[data-label]::before { content: attr(data-label); color: var(--muted);
    font: 12px/1.5 var(--sans); margin-right: 8px }
  td.unset { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%) }
  td.desc { line-height: 1.55 }
  .toc a { font-size: 12px }
  .control, .copy { min-height: 44px }
  .skill-row { min-height: 44px }
  .skill-detail { margin: 0 6px 10px; padding: 12px }
  .skill-facts { grid-template-columns: minmax(0, 1fr); gap: 0 }
  .skill-facts dt { line-height: 1.6 }
  .six-row { min-height: 44px }
  .six-detail { margin: 0 6px 10px; padding: 12px }
  .cases li { grid-template-columns: minmax(0, 1fr); gap: 0 }
}
/* 窄屏或触屏没有悬停提示，裸箭头容易被当成纯文本：给行内箭头加和章节头一致的细边框盒子 */
@media (max-width: 580px), (hover: none) {
  .skill-row .chev, .sub-fold > summary .chev, .core-preview summary .chev, .six-row .chev {
    width: 26px; height: 26px; border: 1px solid var(--line); border-radius: 7px }
}
/* 状态过渡只为表达状态变化，不加装饰动效 */
@media (prefers-reduced-motion: no-preference) {
  .seg { transition: box-shadow .15s ease, filter .15s ease }
  .seg::after { transition: transform .15s ease }
  .control, .copy, .toc a, .sec-head, .skill-row, .core-preview summary, .sub-fold > summary, .six-row {
    transition: background-color .15s ease, border-color .15s ease, color .15s ease }
}
"""

# 折叠、目录、复制、资产条跳转和相对时间。脚本禁用时，正文保持可读、绝对时刻照常显示。
# 折叠记忆存 qi-dash-fold-v2：{sections: 章节开关, skills: 技能详情开关}；换键避免读到旧结构。
JS = """
(() => {
  const key = 'qi-dash-fold-v2';
  const sections = [...document.querySelectorAll('.inventory section')];
  const links = [...document.querySelectorAll('.toc a, .band a')];  // 资产条的每一段和目录是同一套跳转
  const directory = document.querySelector('.directory');
  const toggleAll = document.querySelector('#toggle-all');
  let saved = {};
  try {
    const stored = JSON.parse(localStorage.getItem(key));
    if (stored && typeof stored === 'object' && !Array.isArray(stored)) saved = stored;
  } catch {}
  saved.sections = saved.sections && typeof saved.sections === 'object' && !Array.isArray(saved.sections)
    ? saved.sections : {};
  saved.skills = saved.skills && typeof saved.skills === 'object' && !Array.isArray(saved.skills)
    ? saved.skills : {};
  function save() {
    try { localStorage.setItem(key, JSON.stringify(saved)); } catch {}
  }
  function setOpen(section, open) {
    const button = section.querySelector('.sec-head');
    const panel = section.querySelector('.fold');
    if (!open && panel.contains(document.activeElement)) button.focus();
    button.setAttribute('aria-expanded', String(open));
    panel.hidden = !open;
    saved.sections[section.id] = open;
  }
  function syncToggle() {
    toggleAll.textContent = sections.every(section => saved.sections[section.id]) ? '全部收起' : '全部展开';
  }
  function markCurrent(id) {
    for (const link of links) {
      if (link.hash.slice(1) === id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }
  function openHash() {
    const target = document.getElementById(location.hash.slice(1));
    const section = target && target.closest('.inventory section');
    if (!section) return;
    const item = target.closest('details.skill-item, details.six-step');  // 深链接指向技能、它的子技能或六步法的某一步时，顺带展开
    if (item) item.open = true;
    setOpen(section, true);
    save();
    syncToggle();
    target.scrollIntoView();
    // 键盘跳转后焦点跟着走，读屏知道「已经到了」。章节容器自己收焦点；
    // <details> 本身收不到焦点，指向技能或它的子技能时，聚焦技能行那一行
    const landing = target.matches('.inventory section') ? target
      : target.closest('details.skill-item, details.six-step')?.querySelector('summary');
    if (landing) landing.focus({ preventScroll: true });
    markCurrent(section.id);
  }
  // 技能详情的展开状态也记下来，刷新后恢复（原生互斥组会把多开的关上，toggle 事件里如实记录）
  document.addEventListener('toggle', event => {
    const item = event.target;
    if (item.matches('details.skill-item')) {
      saved.skills[item.id] = item.open;
      save();
    }
  }, true);
  for (const item of document.querySelectorAll('details.skill-item')) {
    if (saved.skills[item.id]) item.open = true;
  }
  for (const section of sections) {
    const button = section.querySelector('.sec-head');
    button.disabled = false;
    setOpen(section, saved.sections[section.id] === true);
    button.addEventListener('click', () => {
      setOpen(section, !saved.sections[section.id]);
      save();
      syncToggle();
      markCurrent(section.id);
    });
  }
  toggleAll.hidden = false;
  syncToggle();
  toggleAll.addEventListener('click', () => {
    const open = !sections.every(section => saved.sections[section.id]);
    for (const section of sections) setOpen(section, open);
    save();
    syncToggle();
  });
  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      if (location.hash === link.hash) {
        event.preventDefault();
        openHash();
      }
    });
  }
  // 日期章有多旧，按打开面板时的时间算：静态快照里的相对表述不能在构建时写死
  const snapTime = document.querySelector('.stamp');
  const snapRel = document.querySelector('.snap-rel');
  if (snapTime && snapRel) {
    const mins = Math.round((Date.now() - new Date(snapTime.dateTime).getTime()) / 60000);
    if (Number.isFinite(mins)) {
      let text;
      if (mins < 60) text = '刚刚生成';
      else if (mins < 60 * 24) text = `${Math.floor(mins / 60)} 小时前生成`;
      else if (mins < 60 * 24 * 7) text = `${Math.floor(mins / 1440)} 天前生成`;
      else text = `${Math.floor(mins / 1440)} 天前生成，重新生成即可刷新`;
      snapRel.textContent = text;
      if (mins >= 60 * 24 * 7) snapRel.classList.add('warn');
    }
  }
  // 「今天 / N 天前」同理：生成时算的那遍只给没脚本的浏览器兜底，这里按打开面板的时间重算。
  // 写法和生成器一致：相隔 0 天记「今天」，其余记「N 天前」；日期比今天还新（时钟不准）就不动
  (() => {
    const now = new Date();
    const today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    for (const el of document.querySelectorAll('.rel[data-date]')) {
      const t = new Date(el.dataset.date);
      if (Number.isNaN(t)) continue;
      const n = Math.round((today - Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), t.getUTCDate())) / 86400000);
      if (n < 0) continue;
      el.textContent = n === 0 ? '今天' : `${n} 天前`;
      el.classList.toggle('fresh', n === 0);
      const cell = el.closest('td.when');
      if (cell) cell.classList.toggle('fresh', n === 0);
    }
  })();
  let scrollFrame = 0;
  function syncCurrent() {
    scrollFrame = 0;
    const top = section => section.getBoundingClientRect().top;
    const current = sections.find(section => '#' + section.id === location.hash);
    const atBottom = window.scrollY > 0 &&
      window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;
    const offset = directory.getBoundingClientRect().top === 0 ? directory.offsetHeight + 22 : 40;
    let active = sections[0];
    for (const section of sections) {
      if (top(section) > offset) break;
      active = section;
    }
    if (atBottom && current && top(current) >= 0 && top(current) < innerHeight) active = current;
    markCurrent(active.id);
  }
  window.addEventListener('scroll', () => {
    if (!scrollFrame) scrollFrame = requestAnimationFrame(syncCurrent);
  }, { passive: true });
  window.addEventListener('hashchange', openHash);
  syncCurrent();
  openHash();
})();
"""

# 技能：点流程里的名字跳到对应那一行；刚点开的技能不在屏幕上半截时滚上来。
# 展开收起本身是原生 details（同名的互斥），不依赖这段脚本。
SKILLJS = """
(() => {
  for (const link of document.querySelectorAll('a.skill-link')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const target = document.getElementById(link.hash.slice(1));
      if (!target) return;
      event.preventDefault();
      const item = target.closest('details.skill-item');
      if (item) item.open = true;
      target.scrollIntoView({ block: 'start' });
      target.classList.add('flash');
      setTimeout(() => target.classList.remove('flash'), 1800);
    });
  }
  for (const summary of document.querySelectorAll('summary.skill-row')) {
    summary.addEventListener('click', () => {
      const item = summary.parentElement;
      setTimeout(() => {
        // 刚点开的技能不在屏幕上半截就滚上来：它上面那个长详情会同时收起，把它顶出屏幕
        const top = item.getBoundingClientRect().top;
        if (item.open && (top < 0 || top > innerHeight * .4)) item.scrollIntoView({ block: 'start' });
      }, 0);
    });
  }
})();
"""

COPYJS = """
(() => {
  const resetTimers = new WeakMap();
  const activeCopies = new WeakSet();
  const status = document.querySelector('#copy-status');
  function fallback(text) {
    const focused = document.activeElement;
    const input = document.createElement('textarea');
    input.value = text;
    input.readOnly = true;
    input.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.append(input);
    try {
      input.focus();
      input.select();
      input.setSelectionRange(0, text.length);
      return document.execCommand('copy');
    } catch {
      return false;
    } finally {
      input.remove();
      if (document.activeElement === document.body) focused?.focus({ preventScroll: true });
    }
  }
  for (const button of document.querySelectorAll('.copy')) {
    button.hidden = false;
    button.addEventListener('click', async event => {
      // 六步法的行上，复制按钮排在 summary 里：不拦下默认动作，点一下复制会顺带把这一步折上或展开
      event.preventDefault();
      if (activeCopies.has(button)) return;
      activeCopies.add(button);
      clearTimeout(resetTimers.get(button));
      // template 的正文在 DocumentFragment 里，直接读取节点会得到空字符串。
      const text = button.nextElementSibling.content.textContent;
      let copied = false;
      if (text) {
        try {
          await navigator.clipboard.writeText(text);
          copied = true;
        } catch {
          copied = fallback(text);
        }
      }
      button.textContent = copied ? '已复制 ✓' : '复制失败，重试';
      button.classList.toggle('ok', copied);
      button.classList.toggle('err', !copied);
      status.textContent = copied ? button.getAttribute('aria-label') + '成功' : '复制失败，请重试';
      activeCopies.delete(button);
      resetTimers.set(button, setTimeout(() => {
        button.textContent = '复制';
        button.classList.remove('ok', 'err');
        status.textContent = '';
      }, 1800));
    });
  }
})();
"""


def table_html(headers: list[str], rows: list[str]) -> str:
    if not rows:
        return '<p class="empty">清单暂时为空。</p>'
    cells = "".join(
        f'<th scope="col">{escape(h)}</th>' if h else '<th scope="col"><span class="sr-only">操作</span></th>'
        for h in headers
    )
    return f'<table role="table"><thead><tr>{cells}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def desc_cell(text: str) -> str:
    return f'<td class="desc">{escape(text) if text else "—"}</td>'


def meta_cell(text: str, label: str) -> str:
    return f'<td class="meta mono" data-label="{label}">{escape(text) if text else "—"}</td>'


def copy_button(label: str, body: str) -> str:
    return (
        f'<button type="button" class="copy" aria-label="{escape(label)}" hidden>复制</button>'
        f'<template class="p-body">{escape(body)}</template>'
    )


def plan_text(text: str) -> str:
    """规划的行内加粗和代码标记，其他字符按纯文本显示。"""
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escape(text))
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)


def ext_link(url: str, text: str) -> str:
    """外部链接一律新标签打开：file:// 同标签跳转可能被浏览器策略拦截，且会丢失面板状态。"""
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(text)}</a>'


def src_line(source: str) -> str:
    """插件/skill 行的来源小字（与 skills 进货单同款式）。"""
    url, disp, note = short_url(source)
    if not url:
        return ""
    tail = f" {escape(note)}" if note else ""
    return f'<span class="src-line">{ext_link(url, disp)}{tail}</span>'


def src_cell(text: str) -> str:
    url, disp, note = short_url(text)
    if url:
        tail = f" {escape(note)}" if note else ""
        return f'<td class="meta" data-label="来源">{ext_link(url, disp)}{tail}</td>'
    if text:
        return f'<td class="meta" data-label="来源">{escape(text)}</td>'
    return '<td class="meta unset">—</td>'


def hero_html(snapshot_time: datetime, repo_last: datetime | None, totals: dict[str, int],
              categories: dict[str, str], first_section: dict[str, str]) -> str:
    """首屏：标题、日期章、资产条。

    资产条按类别顺序排，每一段的宽度是真实数量，整段是链接，点了跳到这一类资产的第一个章节。
    某一类一项都没有时不成比例，占一个固定宽度，照样能点过去看空章节。
    """
    names = list(categories.values())
    listing = ("、".join(names[:-1]) + "和 " + names[-1]) if len(names) > 1 else names[0]
    total, top = sum(totals.values()), max(totals.values(), default=0)
    commit_date = fmt_date(repo_last)
    commit = f'<time datetime="{commit_date}">{commit_date}</time>' if repo_last else commit_date
    stamp_text = f"{snapshot_time:%Y-%m-%d %H:%M}"
    segs = []
    for category, label in categories.items():
        count = totals[category]
        width = round(count / top * 100) if top else 0  # 窄屏横条的长度：最多的那一类算 100%
        segs.append(
            f'      <a class="seg{"" if count else " empty"}" data-category="{category}" '
            f'href="#{first_section[category]}" style="flex-grow:{count};--w:{width}%" '
            f'aria-label="{label} {count} 项"><span class="seg-n">{count}<small>项</small></span>'
            f'<span class="seg-t">{label}</span></a>')
    return (
        '  <div class="hero">\n    <div class="hero-top">\n      <div class="hero-text">\n'
        '        <h1>资产面板</h1>\n'
        f'        <p>汇总 Qi 仓库收录的{listing}，<b>共 {total} 项</b>。</p>\n'
        f'        <p class="commit"><span>仓库最近提交</span>{commit} {rel_html(repo_last)}</p>\n'
        '      </div>\n      <div class="stamp-wrap">\n'
        f'        <time class="stamp" datetime="{snapshot_time.isoformat(timespec="minutes")}" '
        f'title="快照生成于 {stamp_text}" aria-label="快照生成于 {stamp_text}">'
        f'<span class="stamp-y">{snapshot_time:%Y}</span><span class="stamp-d">{snapshot_time:%m.%d}</span>'
        '</time>\n'
        f'        <p class="snap-rel">快照 · {stamp_text}</p>\n'
        '      </div>\n    </div>\n'
        f'    <nav class="band" aria-label="按类型统计">\n' + "\n".join(segs) + '\n    </nav>\n'
        '  </div>\n'
    )


def prompt_box(text: str, label: str = "") -> str:
    """一段提示词：框里是原文，一字不动；给了 label 就带一键复制。"""
    copy = copy_button(label, text) if label else ""
    return ('<div class="six-prompt"><div class="six-prompt-bar"><span class="six-prompt-label">提示词</span>'
            f'{copy}</div><pre class="six-prompt-text">{escape(text)}</pre></div>')


def six_steps_html(page: dict) -> str:
    """工作六步法板块：原页的文字按原顺序排，只换排版。

    大标题和引言打头；「快速开始」「通用写作」「写作示范」里单独成段的提示词装进框里；
    六步法一步一行，行上就能复制，点开看格言、提示词全文和说明；最后是编导案例。
    """
    out = [
        '<div class="core-tools"><p>原样收录，正文一字不动。母本 '
        f'<a href="{SIX_FILE}" target="_blank" rel="noopener"><code>{SIX_FILE}</code></a></p></div>',
        f'<p class="six-lead-title">{escape(page["title"])}</p>',
        f'<p class="six-lead">{escape(page["lead"])}</p>',
    ]
    for b in page["blocks"]:
        if b["kind"] == "steps":
            out.append(f'<h4 class="six-h" id="six-list">{escape(b["head"])}</h4><div class="six-list">')
            for n, s in enumerate(b["steps"], 1):
                detail = f'<blockquote class="six-quote">{escape(s["quote"])}</blockquote>' if s["quote"] else ""
                detail += ('<div class="six-prompt six-prompt-plain"><span class="six-prompt-label">提示词</span>'
                           f'<pre class="six-prompt-text">{escape(s["prompt"])}</pre></div>')
                detail += "".join(f'<p class="six-p">{escape(p)}</p>' for p in s["notes"])
                out.append(
                    f'<details class="six-step" id="six-step{n}" name="six-step"><summary class="six-row">'
                    f'<span class="six-row-title">{escape(s["head"])}</span>'
                    f'{copy_button("复制提示词 " + s["head"], s["prompt"])}'
                    '<span class="chev" aria-hidden="true"></span></summary>'
                    f'<div class="six-detail">{detail}</div></details>')
            out.append("</div>")
            continue
        out.append(f'<h4 class="six-h" id="six-{escape(b["id"])}">{escape(b["head"])}</h4>')
        last = b["head"]
        for kind, value in b["items"]:
            if kind == "h3":
                last = value
                out.append(f'<h5 class="six-h5">{escape(value)}</h5>')
            elif kind == "prompt":
                out.append(prompt_box(value, "复制提示词 " + last))
            elif kind == "ol":
                out.append('<ol class="six-ol">' + "".join(f"<li>{escape(v)}</li>" for v in value) + "</ol>")
            elif kind == "quote":
                out.append(f'<blockquote class="six-quote">{escape(value)}</blockquote>')
            else:
                out.append(f'<p class="six-p">{escape(value)}</p>')
    return "".join(out)


def skills_html(note: list[str], groups: list[dict], scenes: list[dict]) -> str:
    """技能板块正文：按用途分组的清单，点一行原地展开使用详情。"""
    entries = {e["name"] for g in groups for e in g["entries"]}
    owners = {s["name"]: e["name"] for g in groups for e in g["entries"] for s in e["subs"]}

    def anchor(name: str, owner_of) -> str:
        """技能指向它那一行；子技能指向它所属技能里的那一行。"""
        if name in entries:
            return f"#skill-{escape(name)}"
        return f"#skill-{escape(owner_of(name))}--{escape(name)}"

    def flow_html(steps: list[dict], owner_of, viewer: str) -> str:
        """owner_of(名字) 给出子技能所属的技能；名字存不存在，生成器已经校验过。
        viewer 是正在展示详情的技能：别人的子技能先报它所属的技能，自己的和别的技能本身不用报。"""
        out = []
        for i, step in enumerate(steps):
            if i:
                out.append('<span class="arrow" aria-hidden="true">→</span>')
            names, reported = [], None
            for n in step["names"]:
                owner = None if n in entries else owner_of(n)  # 技能本身没有上级
                if names:
                    names.append(" / ")
                if owner and owner != viewer and owner != reported:
                    names.append(
                        f'<a class="skill-link" href="{anchor(owner, owner_of)}">{escape(owner)}</a>'
                        '<span class="step-label" aria-hidden="true">·</span><span class="sr-only">的</span>'
                    )
                reported = owner
                names.append(f'<a class="skill-link" href="{anchor(n, owner_of)}">{escape(n)}</a>')
            label = f'<span class="step-label">{escape(step["label"])}</span>' if step["label"] else ""
            out.append(f'<span class="step">{label}{"".join(names)}</span>')
        return f'<span class="flow">{"".join(out)}</span>'

    def sub_name(sub: dict) -> str:
        if "上游" in sub["fields"]:
            return (f'<a class="sub-name" href="{escape(sub["fields"]["上游"])}" target="_blank" '
                    f'rel="noopener">{escape(sub["name"])}</a>')
        return f'<span class="sub-name">{escape(sub["name"])}</span>'

    def fold_block(label: str, inner: str, count: int, threshold: int, summary: str) -> str:
        """详情内部的块；超过阈值时用原生 details 再折一层（不带 name，不进技能行的互斥组）。"""
        if count <= threshold:
            return f'<div class="skill-block"><p class="label">{escape(label)}</p>{inner}</div>'
        return (
            f'<details class="skill-block sub-fold"><summary><span class="chev" aria-hidden="true"></span>'
            f'<span>{escape(summary)}</span></summary><div class="sub-fold-body">{inner}</div></details>'
        )

    def detail(entry: dict) -> str:
        f, name = entry["fields"], entry["name"]
        facts = [("什么时候用", f["什么时候用"])] + ([("怎么说", f["怎么说"])] if "怎么说" in f else [])
        rows = "".join(
            f'<dt class="say">{escape(k)}</dt><dd class="say">{escape(v)}</dd>' if k == "怎么说"
            else f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>"
            for k, v in facts)
        # 技能自己的流程里写子技能名，默认指它自己的
        def own(n: str) -> str:
            return name

        cases = "".join(
            f'<li><span class="case-name">{escape(c["label"])}</span>{flow_html(c["steps"], own, name)}</li>'
            for c in entry["cases"]
        )
        shared = "".join(
            f'<li><span class="case-name">{escape(s["scene"])}</span>'
            f'{flow_html(s["steps"], owners.__getitem__, name)}</li>'
            for s in scenes if name in s["entries"]
        )
        subs = "".join(
            f'<li id="skill-{escape(name)}--{escape(s["name"])}">{sub_name(s)}'
            f'<span class="sub-one">{escape(s["fields"]["干什么"])}</span></li>'
            for s in entry["subs"]
        )
        return (
            f'<dl class="skill-facts">{rows}</dl>'
            + (f'<div class="skill-block"><p class="label">常规顺序</p>'
               f'{flow_html(entry["normal"]["steps"], own, name)}</div>' if entry["normal"] else "")
            + (fold_block("遇到什么情况", f'<ul class="cases">{cases}</ul>', len(entry["cases"]), 5,
                          f'遇到什么情况 · {len(entry["cases"])} 种情况') if cases else "")
            + (f'<div class="skill-block"><p class="label">和其他技能搭配</p>'
               f'<ul class="cases">{shared}</ul></div>' if shared else "")
            + (fold_block(f'{len(entry["subs"])} 个子技能', f'<ul class="subs">{subs}</ul>',
                          len(entry["subs"]), 6, f'{len(entry["subs"])} 个子技能') if subs else "")
            + f'<p class="skill-src">{ext_link(f["上游"], "作者介绍 ↗")}</p>'
        )

    def item(entry: dict) -> str:
        f, name = entry["fields"], escape(entry["name"])
        alias = f.get("进货单名") or entry["name"]
        alias_html = f'<span class="skill-alias">进货单里叫 {escape(alias)}</span>' if alias != entry["name"] else ""
        count = f'<span class="skill-n">{len(entry["subs"])} 个子技能</span>' if entry["subs"] else ""
        return (
            f'<li><details class="skill-item" id="skill-{name}" name="skill">'
            f'<summary class="skill-row"><span class="chev" aria-hidden="true"></span>'
            f'<span class="skill-name">{name}</span>{alias_html}'
            f'<span class="skill-one">{escape(f["干什么"])}</span>{count}</summary>'
            f'<div class="skill-detail">{detail(entry)}</div></details></li>'
        )

    note_html = f'<p class="skills-note">{plan_text(" ".join(note))}</p>' if note else ""
    body = "".join(
        f'<div class="skill-group"><h4>{escape(g["title"])}<span>{len(g["entries"])} 个</span></h4>'
        f'<ul class="skill-list">{"".join(item(e) for e in g["entries"])}</ul></div>'
        for g in groups
    )
    return f'<div class="skills">{note_html}{body}</div>'


def render() -> str:
    now = datetime.now(timezone.utc)
    plugins, t_plugins = collect_own_plugins()
    tpp, t_tpp = collect_third_party_plugins()
    prompts, t_prompts = collect_prompts()
    core_path = REPO / "global" / "AGENTS.md"
    core_text = read_text(core_path)
    t_core = git_last_commit("global/AGENTS.md")
    mcp, t_mcp = collect_mcp()
    plan, t_plan = collect_plan()
    guide_note, guide_groups, t_guide = collect_skill_guide()
    six_page, t_six = collect_six_steps()
    repo_last = git_last_commit()

    if guide_groups:
        scenes = parse_scenes(read_text(REPO / FLOW_FILE), guide_groups)
        skills_body = skills_html(guide_note, guide_groups, scenes)
    else:
        skills_body = '<p class="empty">未找到 <code>docs/skills-guide.md</code>，补上后重新生成面板即可查看。</p>'
    plugins_body = table_html(
        ["名称", "简介", "版本", "最后变更"],
        [f'<tr><td class="name mono">{escape(i["name"])}{src_line(i["src"])}</td>{desc_cell(i["desc"])}'
         f'{meta_cell(i["meta"], "版本")}{when_cell(i["when"])}</tr>'
         for i in plugins],
    )
    tpp_body = table_html(
        ["名称", "用途", "版本", "已验证 DSH"],
        [f'<tr><td class="name mono">{escape(i["name"])}{src_line(i["source"])}</td>{desc_cell(i["desc"])}'
         f'{meta_cell(i["ver"], "版本")}{meta_cell(i["dsh"], "已验证 DSH")}</tr>' for i in tpp],
    )
    prompts_body = table_html(
        ["名称", "用途", "来源", "最后变更", ""],
        [f'<tr><td class="name">{escape(i["name"])}</td>{desc_cell(i["desc"])}'
         f'{src_cell(i["source"])}{when_cell(i["when"])}'
         f'<td class="act">{copy_button("复制提示词 " + i["name"], i["body"])}</td></tr>'
         for i in prompts],
    )
    core_body = (
        '<div class="core-tools"><p>各工具共用的用户级指令。母版 <a href="global/AGENTS.md">'
        '<code>global/AGENTS.md</code></a></p>'
        f'{copy_button("复制核心提示词", core_text)}</div>'
        f'<details class="core-preview"><summary><span class="chev" aria-hidden="true"></span>'
        f'查看完整内容</summary><pre class="core-text">{escape(core_text)}</pre></details>'
        if core_text else '<p class="empty">未找到或无法读取 global/AGENTS.md，请检查母版文件。</p>'
    )
    if six_page:
        six_body = six_steps_html(six_page)
        six_count = sum(len(b["steps"]) for b in six_page["blocks"] if b["kind"] == "steps")
    else:
        six_body = f'<p class="empty">未找到 <code>{SIX_FILE}</code>，补上后重新生成面板即可查看。</p>'
        six_count = 0
    mcp_rows = []
    for i in mcp:
        cmd, _, flagstr = i["meta"].partition(" · ")
        parts = [f'<span class="warn">{escape(f)}</span>' if "密钥" in f else escape(f)
                 for f in flagstr.split("、") if f]
        if any("密钥" in f for f in flagstr.split("、")):  # 报了数量，也要指下一步去哪填
            parts.append('<a href="SETUP.md">装机时见 SETUP.md</a>')
        state = f'<span class="flags">{" · ".join(parts)}</span>' if parts else ""
        mcp_rows.append(
            f'<tr><td class="name">{escape(i["name"])}</td>{desc_cell(i["desc"])}'
            f'<td class="meta"><code class="cmd">{escape(cmd.strip())}</code>{state}</td></tr>'
        )
    mcp_body = table_html(["服务器", "说明", "命令 / 状态"], mcp_rows)

    plan_open = [t for t in plan["todos"] if not t["done"]]
    plan_body = (
        f'<p class="stage">{plan_text(plan["stage"] or "—")}</p>'
        + '<ul class="plan">'
        + "".join(f'<li class="{"done" if t["done"] else ""}"><span>{plan_text(t["text"])}</span></li>'
                  for t in plan["todos"])
        + "</ul>"
    )

    def section(sid: str, category: str, title: str, count: int, when_dt: datetime | None, body: str) -> str:
        change = f"变更 {rel_html(when_dt)}" if when_dt else "未提交"
        day = f'<span class="d"> · {short_day(when_dt)}</span>' if when_dt else ""
        # tabindex=-1 让目录跳转后焦点能落到章节上（tab 键序不受影响）
        return (
            f'<section id="{sid}" data-category="{category}" tabindex="-1">'
            f'<h3 class="sec-h"><button type="button" class="sec-head" aria-expanded="true" aria-controls="fold-{sid}" disabled>'
            f'<span class="category-mark" aria-hidden="true"></span><span class="sec-title">{title}</span>'
            f'<span class="sec-count">{count} {COUNT_UNIT.get(sid, "项")}</span>'
            f'<span class="sec-meta" title="{fmt_date(when_dt)}">{change}{day}</span>'
            f'<span class="chev" aria-hidden="true"></span></button></h3>'
            f'<div class="fold" id="fold-{sid}">{body}</div></section>'
        )

    sections = [
        ("skills", "skills", "技能", sum(len(g["entries"]) for g in guide_groups), t_guide, skills_body),
        ("plugins", "plugins", "自研插件", len(plugins), t_plugins, plugins_body),
        ("tp-plugins", "plugins", "第三方插件", len(tpp), t_tpp, tpp_body),
        ("prompts", "prompts", "常用提示词", len(prompts), t_prompts, prompts_body),
        ("core-prompt", "prompts", "核心提示词", int(bool(core_text)), t_core, core_body),
        ("six-steps", "six-steps", "工作六步法", six_count, t_six, six_body),
        ("mcp", "mcp", "MCP 服务器模板", len(mcp), t_mcp, mcp_body),
        ("plan", "plan", "当前规划", len(plan_open), t_plan, plan_body),
    ]
    categories = {"skills": "技能", "plugins": "插件", "prompts": "提示词", "six-steps": "工作六步法", "mcp": "MCP 模板"}
    totals = {category: sum(row[3] for row in sections if row[1] == category) for category in categories}
    first_section = {row[1]: row[0] for row in reversed(sections)}  # 每一类资产排在最前的章节
    assert all(category in first_section for category in categories), "有的类别没有章节，资产条无处可跳"
    toc = "".join(
        f'<a href="#{sid}"{" class=maintenance" if sid == "plan" else ""}>'
        f'{"MCP 模板" if sid == "mcp" else title}</a>'
        for sid, _, title, *_ in sections
    )
    inventory = "".join(section(*item) for item in sections)
    snapshot_time = now.astimezone()
    hero = hero_html(snapshot_time, repo_last, totals, categories, first_section)

    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qi 资产面板</title>
<style>{CSS}</style>
<noscript><style>
  /* 脚本禁用时章节头是 disabled 的按钮：去掉可点的样子，当成普通标题看 */
  .sec-head {{ cursor: default }}
  .sec-head .chev {{ display: none }}
</style></noscript>
</head><body>
<a class="skip" href="#catalog">跳到资产清单</a>
<div class="shell">
<header class="topbar">
  <div class="brand"><span class="seal">Qi</span><span>个人 AI 工具配置中心</span></div>
</header>
<main>
{hero}  <div class="workspace">
    <aside class="directory">
      <h2 id="directory-title">快速跳转</h2>
      <nav class="toc" aria-labelledby="directory-title">{toc}</nav>
    </aside>
    <div class="catalog" id="catalog" tabindex="-1">
      <div class="catalog-head">
        <h2>资产清单</h2>
        <button type="button" class="control" id="toggle-all" hidden>全部展开</button>
      </div>
      <div class="inventory">{inventory}</div>
    </div>
  </div>
</main>
<footer><span>数据来自 Qi 仓库的本地快照</span><span>重新生成 <code>python tools/build-dashboard.py</code></span></footer>
</div>
<div id="copy-status" class="sr-only" role="status"></div>
<script>{JS}</script><script>{SKILLJS}</script><script>{COPYJS}</script>
</body></html>"""


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows 控制台默认 GBK，避免中文乱码
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        html = render()
    except GuideError as exc:
        print(f"技能速查有误，面板未生成：{exc}", file=sys.stderr)
        return 1
    except PageError as exc:
        print(f"工作六步法那一页有误，面板未生成：{exc}", file=sys.stderr)
        return 1
    OUT.write_text(html, encoding="utf-8")
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.1f} KB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
