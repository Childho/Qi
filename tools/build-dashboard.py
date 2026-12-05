#!/usr/bin/env python3
"""Qi 资产面板生成器 —— 扫描仓库，生成静态 dashboard.html。

设计决策见 docs/adr/0001-dashboard-static-snapshot.md：
  静态快照 / 仅 Qi 仓库数据源 / 健康度=时间视角无红绿灯 / 生成物不入库。
界面：KARLO 纸墨色系、仓库资产分布、快捷目录、可折叠清单和技能速查卡片，离线可用。

数据来源与解析规则（进货单是给人读的自由格式 markdown，格式大改时同步改这里）：
  1. skills/            目录即清单；SKILL.md frontmatter 的 description 作简介；
                        独立仓库 skill 的母本链接取脚本内 OWN_SKILL_SOURCES（与 SETUP.md 同源）
  2. third-party.md     按 `## 节` 分组（跳过"收录规则"）；表格行第一列是名称，
                        可能是 `a` / `b` 反引号多列（拆成多条）；节内独立
                        "来源：" 行作为节级来源；列数不固定，最后列视为用途
  3. plugins/           目录即清单（排除 third-party.md）；有 package.json 的 DSH 插件
                        取版本与 dsh.compatibility，简介取 locale/zh.json meta.description；
                        无 package.json 的独立插件包取 README 的 H1 名称与标题后首段，
                        母本链接取脚本内 INDEPENDENT_PLUGIN_SOURCES（与 SETUP.md 同源）
  4. plugins/third-party.md  固定 5 列：插件|版本|来源|已验证 DSH 版本|用途
  5. prompts/           一条一文件（排除 README.md）；头部 H1=标题，> 用途：，> 来源：
  6. mcp/mcp.template.json   mcp.servers；env 值中 "<本地填写" 计为待填密钥
  7. tasks/todo.md      `## 当前阶段` 文本 + `## 待办` 的 checklist
  8. global/AGENTS.md   用户级通用全局指令，换机恢复的唯一母版
  9. docs/skills-guide.md   技能速查：`## 分组` 下是 `### 技能名`，条目由若干 `> 键：值` 行组成
                        （干什么、什么时候用、例句、上游 必填）。格式不合约定时报错、不出面板，
                        不悄悄漏掉内容；文件里不许出现本机路径
  10. docs/workflows.md 标题含「主流程」的有序列表画成流程条，标题含「场景」的表画成场景按钮；
                        文中出现的技能名要和速查条目对得上才可点击

用法：python tools/build-dashboard.py   （在 Qi 仓库根或任意目录均可，自动定位）
"""

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "dashboard.html"
PLACEHOLDER = "<本地填写"

# 独立仓库插件的母本地址（与 SETUP.md《插件同步流程》第 3 步一致）。
# 归档目录须与上游逐字节一致，不能往里加文件，故 Qi 侧在此记录。
INDEPENDENT_PLUGIN_SOURCES = {
    "zcode-tempo": "https://github.com/Childho/zcode-tempo",
}

# 独立仓库 skill 的母本地址（与 SETUP.md《插件同步流程》一致）。同上，Qi 只归档
# 上游仓库的 skills/<name>/ 子树，不放测试、任务等开发脚手架，母本在此记录。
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


def when_cell(dt: datetime | None) -> str:
    if dt is None:
        return '<td class="when" data-label="变更">—</td>'
    cls = "when fresh" if rel_days(dt) <= 0 else "when"
    return f'<td class="{cls}" data-label="变更"><time title="{fmt_date(dt)}" datetime="{fmt_date(dt)}">{days_ago(dt)}</time></td>'


def rel_html(dt: datetime | None) -> str:
    if dt is None:
        return "—"
    label = escape(days_ago(dt))
    return f'<span class="fresh">{label}</span>' if rel_days(dt) <= 0 else label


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

def collect_own_skills() -> tuple[list[dict], datetime | None]:
    items, latest = [], None
    base = REPO / "skills"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        if not d.is_dir() or d.name.startswith("."):
            continue
        m = re.search(r"^description:\s*(.+)$", read_text(d / "SKILL.md"), re.M)
        t = git_last_commit(f"skills/{d.name}")
        items.append({"name": d.name, "desc": m.group(1).strip() if m else "",
                      "src": OWN_SKILL_SOURCES.get(d.name, ""), "when": t})
        latest = max(latest, t) if latest and t else (t or latest)
    return items, latest


def collect_third_party_skills() -> tuple[list[dict], datetime | None]:
    """返回 (节列表, 清单最后变更时间)。每节 = {title, source, rows:[{name,desc}]}"""
    text = read_text(REPO / "third-party.md")
    sections, cur = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            title = line[3:].strip()
            cur = {"title": title, "source": "", "rows": []} if title != "收录规则" else None
            if cur:
                sections.append(cur)
        elif cur is not None:
            s = line.strip()
            if s.startswith("来源：") or s.startswith("来源:"):
                cur["source"] = re.sub(r"^来源[：:]\s*", "", s)
            elif is_table_row(s):
                if is_separator_row(s):
                    # 分隔行的上一行是表头，丢弃（若缓冲为空则只是杂线）
                    if cur["rows"] and cur["rows"][-1].get("_header"):
                        cur["rows"].pop()
                else:
                    cells = split_table_row(s)
                    names, source, desc = cells[0].strip(" `"), "", cells[-1]
                    if len(cells) >= 3 and ("http" in cells[1] or "github" in cells[1]):
                        source = cells[1].strip(" `")
                    cur["rows"].append({"_header": names in ("skill", "插件", "名称"),
                                        "name": names, "desc": desc,
                                        "source": source or cur["source"]})
    for sec in sections:
        expanded = []
        for r in sec["rows"]:
            if r.pop("_header", None):
                continue
            # `a` / `b` / `c` 反引号多名称拆成多条，简介/来源共享；别名括号完整保留
            parts = [p.replace("`", "").strip() for p in r["name"].split("/")]
            for p in filter(None, parts):
                expanded.append({"name": p, "desc": r["desc"], "source": r["source"]})
        sec["rows"] = expanded
    return sections, git_last_commit("third-party.md")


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
GUIDE_KEYS = ("干什么", "什么时候用", "例句", "我的用法", "进货单名", "上游")
GUIDE_REQUIRED = ("干什么", "什么时候用", "例句", "上游")
DIFF_KEY = re.compile(r"^和\s+`?([^`]+?)`?\s+的区别$")
LOCAL_PATH = re.compile(r"/Users/|/Volumes/|[A-Za-z]:\\Users|~/\.", re.I)


class GuideError(ValueError):
    """速查文件不合约定。宁可不出面板，也不悄悄漏掉内容。"""


def parse_skill_guide(text: str, source: str = GUIDE_FILE) -> tuple[list[str], list[dict]]:
    """返回 (开头的说明行, 分组列表)。分组 = {title, entries}，条目 = {name, line, fields, diff}。"""
    leak = LOCAL_PATH.search(text)
    if leak:
        raise GuideError(
            f"{source} 第 {text.count(chr(10), 0, leak.start()) + 1} 行出现本机路径"
            f"（{leak.group(0)}），这份文件是公开的"
        )
    note: list[str] = []
    groups: list[dict] = []
    group = entry = None
    seen: dict[str, int] = {}
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("### "):
            if group is None:
                raise GuideError(f"{source} 第 {no} 行：技能条目要放在 `## 分组` 之下")
            name = line[4:].strip()
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
                raise GuideError(f"{source} 第 {no} 行：技能名「{name}」只能用字母、数字和 . _ -")
            if name in seen:
                raise GuideError(f"{source} 第 {no} 行：技能 {name} 重复，第 {seen[name]} 行已有")
            seen[name] = no
            entry = {"name": name, "line": no, "fields": {}, "diff": []}
            group["entries"].append(entry)
        elif line.startswith("## "):
            entry, group = None, {"title": line[3:].strip(), "entries": []}
            groups.append(group)
        elif line.startswith("#"):
            if group is not None:
                kind = (
                    "一级标题只能有一个，放在文件开头"
                    if line.startswith("# ")
                    else "标题只用 `## 分组` 和 `### 技能名` 两级"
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
            diff = DIFF_KEY.match(key)
            if diff:
                entry["diff"].append((diff.group(1).strip(), value))
            elif key in GUIDE_KEYS:
                if key in entry["fields"]:
                    raise GuideError(f"{source} 第 {no} 行：{entry['name']} 的「{key}」写了两遍")
                entry["fields"][key] = value
            else:
                known = "、".join(GUIDE_KEYS)
                raise GuideError(f"{source} 第 {no} 行：不认识的键「{key}」，可用：{known}、和 某技能 的区别")
        else:
            raise GuideError(f"{source} 第 {no} 行：无法识别，只接受标题和「> 键：内容」")
    for group in groups:
        if not group["entries"]:
            raise GuideError(f"{source}：分组「{group['title']}」下面没有技能")
        for entry in group["entries"]:
            for key in GUIDE_REQUIRED:
                if key not in entry["fields"]:
                    raise GuideError(f"{source} 第 {entry['line']} 行：{entry['name']} 缺少「{key}」")
            if not entry["fields"]["上游"].startswith("https://"):
                raise GuideError(
                    f"{source} 第 {entry['line']} 行：{entry['name']} 的「上游」要填 https 链接"
                )
    return note, groups


def collect_skill_guide() -> tuple[list[str], list[dict], datetime | None]:
    """速查文件不在时返回空，板块显示提示；文件在但格式不对则抛错。"""
    if not (REPO / GUIDE_FILE).is_file():
        return [], [], None
    note, groups = parse_skill_guide(read_text(REPO / GUIDE_FILE))
    return note, groups, git_last_commit(GUIDE_FILE)


def parse_flows(text: str) -> dict:
    """workflows.md 里标题含「主流程」的有序列表和含「场景」的两列表。"""
    flows = {"steps": [], "router": "", "scenes": []}
    bucket = ""
    for line in text.splitlines():
        if line.startswith("## "):
            title = line[3:]
            bucket = "steps" if "主流程" in title else ("scenes" if "场景" in title else "")
            continue
        if not bucket:
            continue
        s = line.strip()
        if bucket == "steps":
            m = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*[：:]\s*(.+)$", s)
            if m:
                flows["steps"].append(
                    {"n": int(m.group(1)), "title": m.group(2).strip(), "body": m.group(3).strip()}
                )
            elif s and flows["steps"] and not flows["router"]:
                flows["router"] = s  # 列表后的第一句旁白（ask-matt 路由提示）
        elif is_table_row(s) and not is_separator_row(s):
            cells = split_table_row(s)
            if len(cells) >= 2 and cells[0] != "场景":
                flows["scenes"].append({"scene": cells[0], "flow": cells[1]})
    return flows


# ---------- 界面 ----------

CSS = """
:root {
  color-scheme: light dark;
  --paper: #f4f2eb; --surface: #fffcf6; --ink: #20362d; --muted: #535f55;
  --line: #d8dbce; --hover: #f0f2e8; --accent: #8d442f; --focus: #a15038;
  --forest: #152e26; --hero-ink: #fbf4e5; --hero-muted: #c1ccbc;
  --skills: #b7cc99; --plugins: #e3ad8b; --prompts: #ebcd80; --mcp: #a9c9cd;
  --serif: Georgia, "Noto Serif SC", "Songti SC", SimSun, serif;
  --sans: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  --mono: "Cascadia Mono", Consolas, ui-monospace, monospace;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #181f1c; --surface: #202923; --ink: #eef0e5; --muted: #b6c2b7;
    --line: #3d4a40; --hover: #2c382f; --accent: #efb198; --focus: #f0ad8c;
    --forest: #142d24;
  }
}
* { box-sizing: border-box }
body { margin: 0; background: var(--paper); color: var(--ink); font: 14px/1.65 var(--sans) }
a { color: var(--accent); text-underline-offset: .2em }
button { color: inherit; font: inherit }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 3px }
[hidden] { display: none !important }
code, .mono, time { font-family: var(--mono) }
code, td, li { overflow-wrap: anywhere }
.skip { position: fixed; z-index: 5; top: 12px; left: 12px; padding: 8px 12px;
  background: var(--surface); transform: translateY(calc(-100% - 20px)) }
.skip:focus { transform: none }
.shell { width: min(100% - 80px, 1280px); margin-inline: auto }
.topbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 72px }
.brand { display: flex; align-items: center; gap: 12px; font-weight: 650 }
.seal { display: grid; place-items: center; width: 35px; height: 35px; flex: none; border-radius: 10px;
  background: var(--forest); color: var(--hero-ink); font: 700 20px/1 var(--serif) }
.snapshot { display: flex; gap: 8px 12px; align-items: baseline; margin: 0; color: var(--muted); font-size: 12px }
.snapshot time { color: var(--ink) }

.hero { display: grid; grid-template-columns: minmax(0, 1.12fr) minmax(0, .88fr); align-items: stretch;
  gap: clamp(28px, 6vw, 90px); padding: clamp(28px, 5vw, 72px);
  background: var(--forest); color: var(--hero-ink); border-radius: 20px;
  background-image: radial-gradient(ellipse at 90% 0%, #254334 0%, transparent 64%) }
.hero-main { align-self: center }
.hero h1 { margin: 0 0 14px; font-size: clamp(30px, 4.4vw, 58px); font-weight: 750;
  line-height: 1.18; letter-spacing: -.045em }
.hero p { margin: 0; color: var(--hero-muted); font-size: 14px }
.hero .commit { display: flex; flex-wrap: wrap; gap: 4px 10px; margin-top: 34px; font-size: 12px }
.commit time { color: var(--hero-ink) }
.distribution { min-width: 0; border-left: 1px solid #567060; padding-left: clamp(20px, 4vw, 54px); align-self: center }
.distribution-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 14px }
.distribution h2 { margin: 0; color: var(--hero-muted); font-size: 14px; font-weight: 600 }
.asset-total { display: flex; gap: 8px; align-items: baseline }
.asset-total strong { font: 400 clamp(42px, 5vw, 64px)/.9 var(--serif); font-variant-numeric: lining-nums }
.asset-total span { color: var(--hero-muted); font-size: 12px }
.mix { display: flex; gap: 3px; height: 11px; overflow: hidden; border-radius: 3px; background: #456353 }
.mix span { flex-basis: 0; background: var(--category) }
[data-category="skills"] { --category: var(--skills) }
[data-category="plugins"] { --category: var(--plugins) }
[data-category="prompts"] { --category: var(--prompts) }
[data-category="mcp"] { --category: var(--mcp) }
[data-category="guide"] { --category: var(--skills) }
.legend { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 24px;
  list-style: none; margin: 10px 0 0; padding: 0 }
.legend li { display: flex; align-items: center; gap: 8px; padding: 7px 0 2px; font-size: 13px }
.legend li::before { content: ""; width: 8px; height: 8px; border-radius: 2px;
  background: var(--category); flex: none }
.legend b { margin-left: auto; font: 600 13px/1 var(--mono) }

.workspace { --jump-offset: 16px; display: grid; grid-template-columns: minmax(170px, .22fr) minmax(0, 1fr);
  align-items: start; gap: clamp(28px, 4.5vw, 64px); margin-top: 44px }
.directory { position: sticky; top: 22px; border-right: 1px solid var(--line); padding-right: 18px }
.directory h2 { margin: 2px 0 10px 10px; color: var(--muted); font-size: 12px; font-weight: 650 }
.toc { display: grid; gap: 3px }
.toc a { display: flex; align-items: center; position: relative; min-height: 38px; padding: 6px 10px;
  border-radius: 7px; font-size: 13px; color: var(--muted); text-decoration: none }
.toc a:hover, .toc a[aria-current="location"] { background: var(--hover); color: var(--ink) }
.toc a[aria-current="location"] { font-weight: 700 }
.toc a[aria-current="location"]::before { content: ""; position: absolute; left: 0; height: 16px;
  width: 2px; border-radius: 2px; background: var(--accent) }
.toc .maintenance { margin-top: 6px }

.catalog { min-width: 0; scroll-margin-top: var(--jump-offset) }
.catalog-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 8px 14px; margin: 0 0 12px }
.catalog-head h2 { margin: 0; font-size: 24px; line-height: 1.25; letter-spacing: -.035em }
.control, .copy { display: inline-flex; align-items: center; justify-content: center; min-height: 36px;
  color: var(--ink); background: var(--surface); border: 1px solid var(--line); border-radius: 7px;
  padding: 4px 12px; cursor: pointer; font-size: 12px; font-weight: 650; white-space: nowrap }
.control:hover, .copy:hover { background: var(--hover); border-color: var(--muted) }
.inventory { background: var(--surface); border: 1px solid var(--line); border-radius: 13px }
.inventory section + section { border-top: 1px solid var(--line) }
.inventory section { scroll-margin-top: var(--jump-offset) }
.sec-h { margin: 0 }
.sec-head { display: grid; grid-template-columns: 7px minmax(0, 1fr) auto auto 30px;
  gap: 6px 14px; align-items: center; width: 100%; min-height: 63px; padding: 10px 17px 10px 21px;
  border: 0; background: transparent; text-align: left; cursor: pointer }
.sec-head:focus-visible { outline-offset: -3px; border-radius: 7px }
.sec-head:hover:not(:disabled), .sec-head[aria-expanded="true"]:not(:disabled) { background: var(--hover) }
.inventory section:first-child .sec-head { border-radius: 12px 12px 0 0 }
.inventory section:last-child .sec-head[aria-expanded="false"] { border-radius: 0 0 12px 12px }
.sec-head:disabled { cursor: default; opacity: 1 }
.category-mark { width: 7px; height: 20px; border-radius: 3px; background: var(--category, var(--line)) }
.sec-title { font-size: 15px; line-height: 1.4; font-weight: 700 }
.sec-count { padding: 2px 7px; border-radius: 5px; background: var(--paper);
  font: 12px/1.5 var(--mono); white-space: nowrap }
.sec-meta { min-width: 83px; color: var(--muted); font-size: 12px; font-weight: 400; text-align: right; white-space: nowrap }
.fresh { color: var(--accent) }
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
td.name.mono { font-size: 12.5px }
td.desc, td.meta, td.when { color: var(--muted) }
td.meta { font-size: 12px }
td.unset { color: var(--muted) }
td.when { white-space: nowrap; font-size: 12px }
td.act { text-align: right }
td .src-line { display: block; margin-top: 2px; color: var(--muted); font: 400 11px/1.65 var(--mono) }
tr.group td { padding: 13px 0 6px; border: 0 }
.group-title { margin-right: 10px; font-weight: 700 }
.group-src { color: var(--muted); font-size: 12px }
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
.core-preview summary { min-height: 30px; padding: 4px 0; cursor: pointer; font-weight: 650 }
.core-text { margin: 8px 0 0; padding: 14px; background: var(--paper); border-radius: 7px;
  white-space: pre-wrap; overflow-wrap: anywhere; font: 13px/1.75 var(--mono) }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap }
footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 6px 16px;
  margin: 34px 0 26px; padding-top: 15px; border-top: 1px solid var(--line); color: var(--muted); font-size: 12px }

/* 技能速查：流程条、场景按钮、搜索和卡片 */
.guide-note { margin: 10px 0 16px; color: var(--muted) }
.guide-block { margin: 0 0 14px }
.guide-label { margin: 0 0 7px; color: var(--muted); font-size: 12px; font-weight: 650 }
.steps { display: flex; flex-wrap: wrap; gap: 6px; list-style: none; margin: 0; padding: 0 }
.steps li { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 7px; max-width: 100%;
  padding: 5px 10px 5px 6px; border: 1px solid var(--line); border-radius: 8px; background: var(--paper);
  font-size: 12.5px }
.step-n { display: grid; place-items: center; width: 20px; height: 20px; flex: none; border-radius: 50%;
  background: var(--forest); color: var(--hero-ink); font: 600 11px/1 var(--mono) }
.step-title { font-weight: 650 }
.router { margin: 8px 0 0; color: var(--muted); font-size: 12.5px }
.chips { display: flex; flex-wrap: wrap; gap: 6px }
.chip { min-height: 32px; padding: 3px 12px; border: 1px solid var(--line); border-radius: 999px;
  background: var(--surface); cursor: pointer; font-size: 12.5px }
.chip:hover { background: var(--hover); border-color: var(--muted) }
.chip[aria-pressed="true"] { background: var(--forest); color: var(--hero-ink); border-color: var(--forest) }
.scene-flow { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; margin: 10px 0 0;
  padding: 9px 12px; border-left: 2px solid var(--accent); background: var(--paper); font-size: 13px }
.arrow { color: var(--muted) }
/* 技能名默认是普通文字；脚本给外层容器加上 .is-interactive 后才画成可点的 */
.skill-link { padding: 0; border: 0; background: none; color: inherit; text-align: inherit; cursor: default;
  font: 600 12.5px/1.5 var(--mono); text-decoration: none }
.is-interactive .skill-link { color: var(--accent); cursor: pointer;
  text-decoration: underline; text-underline-offset: .2em }
.is-interactive .skill-link:hover { color: var(--focus) }
.guide-tools { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; margin: 14px 0 }
.guide-search { flex: 1 1 220px; max-width: 360px; min-height: 36px; padding: 4px 12px; color: var(--ink);
  background: var(--surface); border: 1px solid var(--line); border-radius: 7px; font: inherit; font-size: 13px }
.guide-status { margin: 0; color: var(--muted); font-size: 12px }
.guide-group { margin: 0 0 16px }
.guide-group:last-child { margin-bottom: 0 }
.guide-group h4 { display: flex; align-items: baseline; gap: 8px; margin: 0 0 8px; font-size: 14px; font-weight: 700 }
.guide-group h4 span { color: var(--muted); font: 400 12px/1.5 var(--mono) }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(290px, 100%), 1fr)); gap: 10px;
  list-style: none; margin: 0; padding: 0 }
.card { display: flex; flex-direction: column; gap: 6px; padding: 13px 15px 11px; border: 1px solid var(--line);
  border-radius: 9px; background: var(--paper); scroll-margin-top: var(--jump-offset) }
.card h5 { margin: 0 0 2px; font: 650 14px/1.4 var(--mono); overflow-wrap: anywhere }
.card .alias { margin-left: 8px; color: var(--muted); font: 400 11.5px/1.5 var(--sans) }
.card p { margin: 0; font-size: 13px; line-height: 1.6 }
.card .label { color: var(--muted); font-size: 12px; font-weight: 650 }
.card .example { padding-left: 9px; border-left: 2px solid var(--line) }
.card .mine, .card .diff { color: var(--muted) }
.card .diff .skill-link { font-weight: 650 }
.card-foot { display: flex; justify-content: flex-end; margin-top: 2px; font-size: 12px }
.card.flash { outline: 2px solid var(--accent); outline-offset: 2px }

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
  .snapshot { flex-direction: column; align-items: flex-end; gap: 0; text-align: right; font-size: 11px }
  .hero { grid-template-columns: minmax(0, 1fr); gap: 20px; padding: 23px; border-radius: 15px }
  .hero h1 { margin-bottom: 8px }
  .hero .commit { margin-top: 16px }
  .distribution { border-left: 0; border-top: 1px solid #567060; padding: 14px 0 0 }
  .distribution-head { margin-bottom: 9px }
  .legend { margin-top: 5px }
  .catalog-head h2 { font-size: 21px }
  .sec-head { grid-template-columns: 6px minmax(0, 1fr) auto 26px; gap: 3px 9px; padding: 9px 11px; min-height: 62px }
  .category-mark { grid-row: span 2; width: 6px }
  .sec-title { grid-column: 2; font-size: 14px }
  .sec-count { grid-column: 3; grid-row: 1 / span 2 }
  .sec-meta { grid-column: 2; min-width: 0; text-align: left; font-size: 11px }
  .chev { grid-column: 4; grid-row: 1 / span 2 }
  .fold { padding: 0 12px 11px }
  thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%) }
  table, tbody { display: block }
  tbody tr { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: start;
    gap: 3px 8px; padding: 9px 0; border-bottom: 1px solid var(--line) }
  tbody tr:last-child, tr.group { border-bottom: 0 }
  td, tr.group td { grid-column: 1 / -1; padding: 0; border: 0 }
  td.name { min-width: 0; grid-column: 1; grid-row: 1 }
  td.act { grid-column: 2; grid-row: 1 }
  td[data-label]::before { content: attr(data-label); color: var(--muted);
    font: 12px/1.5 var(--sans); margin-right: 8px }
  td.unset { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%) }
  td.desc { line-height: 1.55 }
  .toc a { font-size: 12px }
  .control, .copy, .chip { min-height: 44px }
}
"""

# 折叠、目录和复制。脚本禁用时，正文保持可读。
JS = """
(() => {
  const key = 'qi-dash-fold-v1';
  const sections = [...document.querySelectorAll('.inventory section')];
  const links = [...document.querySelectorAll('.toc a')];
  const directory = document.querySelector('.directory');
  const toggleAll = document.querySelector('#toggle-all');
  let saved = {};
  try {
    const stored = JSON.parse(localStorage.getItem(key));
    if (stored && typeof stored === 'object' && !Array.isArray(stored)) saved = stored;
  } catch {}
  function save() {
    try { localStorage.setItem(key, JSON.stringify(saved)); } catch {}
  }
  function setOpen(section, open) {
    const button = section.querySelector('.sec-head');
    const panel = section.querySelector('.fold');
    if (!open && panel.contains(document.activeElement)) button.focus();
    button.setAttribute('aria-expanded', String(open));
    panel.hidden = !open;
    saved[section.id] = open;
  }
  function syncToggle() {
    toggleAll.textContent = sections.every(section => saved[section.id]) ? '全部收起' : '全部展开';
  }
  function markCurrent(id) {
    for (const link of links) {
      if (link.hash.slice(1) === id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }
  function openHash() {
    const section = sections.find(section => '#' + section.id === location.hash);
    if (!section) return;
    setOpen(section, true);
    save();
    syncToggle();
    section.scrollIntoView();
    markCurrent(section.id);
  }
  for (const section of sections) {
    const button = section.querySelector('.sec-head');
    button.disabled = false;
    setOpen(section, saved[section.id] === true);
    button.addEventListener('click', () => {
      setOpen(section, !saved[section.id]);
      save();
      syncToggle();
      markCurrent(section.id);
    });
  }
  toggleAll.hidden = false;
  syncToggle();
  toggleAll.addEventListener('click', () => {
    const open = !sections.every(section => saved[section.id]);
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

# 技能速查的搜索、场景筛选和跳转。脚本禁用时控件不出，全部卡片可读。
GUIDEJS = """
(() => {
  const root = document.querySelector('#fold-guide');
  if (!root) return;
  const cards = [...root.querySelectorAll('.card')];
  if (!cards.length) return;
  const groups = [...root.querySelectorAll('.guide-group')];
  const search = root.querySelector('#guide-search');
  const reset = root.querySelector('#guide-reset');
  const status = root.querySelector('#guide-status');
  const scenes = root.querySelector('#guide-scenes');
  const chips = scenes ? [...scenes.querySelectorAll('.chip')] : [];
  const flows = scenes ? [...scenes.querySelectorAll('.scene-flow')] : [];
  const squash = text => text.toLowerCase().replace(/[\\t\\n\\r ]+/g, '');
  const haystack = new Map(cards.map(card => [card, squash(card.textContent)]));
  let scene = null;
  function apply() {
    const query = squash(search.value);
    let shown = 0;
    for (const card of cards) {
      const inScene = !scene || card.dataset.scenes.split('|').includes(scene);
      card.hidden = !(inScene && (!query || haystack.get(card).includes(query)));
      if (!card.hidden) shown += 1;
    }
    for (const group of groups) {
      group.hidden = ![...group.querySelectorAll('.card')].some(card => !card.hidden);
    }
    for (const chip of chips) chip.setAttribute('aria-pressed', String(chip.dataset.scene === scene));
    for (const flow of flows) flow.hidden = flow.dataset.scene !== scene;
    const filtering = Boolean(query || scene);
    status.textContent = filtering ? (shown ? `显示 ${shown} 个，共 ${cards.length} 个` : '没有匹配的技能') : '';
    reset.hidden = !filtering;
  }
  // 点流程条或场景里的技能名：清掉筛选，跳到那张卡片。
  function jump(name) {
    const card = document.getElementById('skill-' + name);
    if (!card) return;
    scene = null;
    search.value = '';
    apply();
    card.scrollIntoView({ block: 'center' });
    card.focus({ preventScroll: true });
    card.classList.add('flash');
    setTimeout(() => card.classList.remove('flash'), 1800);
  }
  search.hidden = false;
  search.addEventListener('input', apply);
  reset.addEventListener('click', () => {
    scene = null;
    search.value = '';
    apply();
    search.focus();
  });
  // 技能名到这一步才变成可点、可用 Tab 选中的按钮
  root.classList.add('is-interactive');
  for (const button of root.querySelectorAll('.skill-link')) {
    button.tabIndex = 0;
    button.addEventListener('click', () => jump(button.dataset.skill));
  }
  if (scenes) {
    scenes.hidden = false;
    for (const chip of chips) {
      chip.addEventListener('click', () => {
        scene = chip.dataset.scene === scene ? null : chip.dataset.scene;
        apply();
      });
    }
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
    button.addEventListener('click', async () => {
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


def skill_guide_html(note: list[str], groups: list[dict], flows: dict) -> str:
    """速查板块正文：说明、流程条、场景按钮、搜索和卡片。"""
    names = {entry["name"] for group in groups for entry in group["entries"]}

    def link(name: str) -> str:
        return (
            f'<button type="button" class="skill-link" tabindex="-1" data-skill="{escape(name)}">'
            f'{escape(name)}</button>'
        )

    def with_links(text: str) -> str:
        """反引号里是速查条目里的技能名就画成可点的，其余照代码样式显示。"""
        def repl(m):
            name = m.group(1)
            return link(name) if name in names else f"<code>{escape(name)}</code>"
        return re.sub(r"`([^`]+)`", repl, escape(text))

    def flow_html(flow: str) -> str:
        """「a → b」里的技能名画成可点的；对不上条目的（如简写）照原样显示。"""
        out = []
        for i, part in enumerate(p.strip() for p in flow.split("→")):
            if i:
                out.append('<span class="arrow" aria-hidden="true">→</span>')
            out.append(link(part) if part in names else f"<span>{escape(part)}</span>")
        return "".join(out)

    def card(entry: dict) -> str:
        f = entry["fields"]
        # 标签后面带全角冒号，和说明文件里「键：内容」的写法一致
        rows = [
            f'<p><span class="label">{key}：</span>{plan_text(f[key])}</p>'
            for key in ("干什么", "什么时候用")
        ]
        if "我的用法" in f:
            rows.append(f'<p class="mine"><span class="label">我的用法：</span>{plan_text(f["我的用法"])}</p>')
        rows.append(f'<p class="example"><span class="label">例句：</span>{plan_text(f["例句"])}</p>')
        for other, text in entry["diff"]:
            name = link(other) if other in names else escape(other)
            rows.append(f'<p class="diff"><span class="label">和 {name} 的区别：</span>{plan_text(text)}</p>')
        alias = f'<span class="alias">进货单名 {escape(f["进货单名"])}</span>' if "进货单名" in f else ""
        return (
            f'<li class="card" id="skill-{escape(entry["name"])}" tabindex="-1" '
            f'data-scenes="{"|".join(scenes_of[entry["name"]])}">'
            f'<h5>{escape(entry["name"])}{alias}</h5>{"".join(rows)}'
            f'<div class="card-foot">{ext_link(f["上游"], "作者介绍")}</div></li>'
        )

    scenes_of: dict[str, list[str]] = {name: [] for name in names}
    for s in flows["scenes"]:
        for name in (p.strip() for p in s["flow"].split("→")):
            if name in scenes_of and s["scene"] not in scenes_of[name]:
                scenes_of[name].append(s["scene"])

    steps = "".join(
        f'<li><span class="step-n" aria-hidden="true">{s["n"]}</span>'
        f'<span class="step-title">{escape(s["title"])}</span>'
        f'<span class="step-body">{with_links(s["body"])}</span></li>'
        for s in flows["steps"]
    )
    router = f'<p class="router">{with_links(flows["router"])}</p>' if flows["router"] else ""
    chips = "".join(
        f'<button type="button" class="chip" data-scene="{escape(s["scene"])}" aria-pressed="false">'
        f'{escape(s["scene"])}</button>'
        for s in flows["scenes"]
    )
    scene_flows = "".join(
        f'<p class="scene-flow" data-scene="{escape(s["scene"])}" hidden>{flow_html(s["flow"])}</p>'
        for s in flows["scenes"]
    )

    has_flows = bool(flows["steps"] or flows["scenes"])
    note_html = ""
    if note or has_flows:
        origin = (
            ' 流程和场景出自 <a href="docs/workflows.md"><code>docs/workflows.md</code></a>。'
            if has_flows else ""
        )
        note_html = f'<p class="guide-note">{plan_text(" ".join(note))}{origin}</p>'
    blocks = []
    if steps:
        blocks.append(
            f'<div class="guide-block"><p class="guide-label">主流程</p><ol class="steps">{steps}</ol>{router}</div>'
        )
    if flows["scenes"]:
        blocks.append(
            '<div class="guide-block" id="guide-scenes" hidden><p class="guide-label">我想做…</p>'
            f'<div class="chips">{chips}</div>{scene_flows}</div>'
        )
    blocks.append(
        '<div class="guide-tools"><input type="search" class="guide-search" id="guide-search" '
        'placeholder="搜索技能名或用途" aria-label="搜索技能" hidden>'
        '<button type="button" class="control" id="guide-reset" hidden>清除筛选</button>'
        '<p class="guide-status" id="guide-status" aria-live="polite"></p></div>'
    )
    body = "".join(
        f'<div class="guide-group"><h4>{escape(g["title"])}<span>{len(g["entries"])} 个</span></h4>'
        f'<ul class="cards">{"".join(card(entry) for entry in g["entries"])}</ul></div>'
        for g in groups
    )
    return f'<div class="guide">{note_html}{"".join(blocks)}{body}</div>'


def render() -> str:
    now = datetime.now(timezone.utc)
    skills, t_skills = collect_own_skills()
    tp_sections, t_tp = collect_third_party_skills()
    plugins, t_plugins = collect_own_plugins()
    tpp, t_tpp = collect_third_party_plugins()
    prompts, t_prompts = collect_prompts()
    core_path = REPO / "global" / "AGENTS.md"
    core_text = read_text(core_path)
    t_core = git_last_commit("global/AGENTS.md")
    mcp, t_mcp = collect_mcp()
    plan, t_plan = collect_plan()
    guide_note, guide_groups, t_guide = collect_skill_guide()
    repo_last = git_last_commit()

    # 第三方 skills：分组行挂组级来源；行级来源只在不同于组时以小字挂在名称下
    tp_rows = []
    for sec in tp_sections:
        if not sec["rows"]:
            continue
        gurl, gdisp, gnote = short_url(sec["source"])
        gsrc = f" {ext_link(gurl, gdisp)}" if gurl else ""
        gnote_html = (f' <span class="group-src">{escape(gnote)}</span>'
                      if gnote else "")
        tp_rows.append(
            f'<tr class="group"><td colspan="2"><span class="group-title">{escape(sec["title"])}</span>{gsrc}{gnote_html}</td></tr>'
        )
        for r in sec["rows"]:
            rurl, rdisp, rnote = short_url(r["source"])
            sub = ""
            if rurl and rurl != gurl:
                tail = f" {escape(rnote)}" if rnote else ""
                sub = f'<span class="src-line">{ext_link(rurl, rdisp)}{tail}</span>'
            elif rnote and rnote != gnote:
                sub = f'<span class="src-line">{escape(rnote)}</span>'
            tp_rows.append(
                f'<tr><td class="name mono">{escape(r["name"])}{sub}</td>{desc_cell(r["desc"])}</tr>'
            )
    tp_count = sum(len(s["rows"]) for s in tp_sections)

    skills_body = (
        table_html(
            ["名称", "简介", "最后变更"],
            [f'<tr><td class="name mono">{escape(i["name"])}{src_line(i["src"])}</td>{desc_cell(i["desc"])}{when_cell(i["when"])}</tr>'
             for i in skills],
        )
        if skills
        else '<p class="empty">暂未收录自研技能。将技能放入 <code>skills/</code> 后重新生成面板即可查看。</p>'
    )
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
        f'<details class="core-preview"><summary>查看完整内容</summary><pre class="core-text">{escape(core_text)}</pre></details>'
        if core_text else '<p class="empty">未找到或无法读取 global/AGENTS.md，请检查母版文件。</p>'
    )
    mcp_rows = []
    for i in mcp:
        cmd, _, flagstr = i["meta"].partition(" · ")
        flags = " · ".join(
            f'<span class="warn">{escape(f)}</span>' if "密钥" in f else escape(f)
            for f in flagstr.split("、") if f
        )
        state = f'<span class="flags">{flags}</span>' if flags else ""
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

    if guide_groups:
        guide_body = skill_guide_html(
            guide_note, guide_groups, parse_flows(read_text(REPO / FLOW_FILE))
        )
    else:
        guide_body = '<p class="empty">未找到 <code>docs/skills-guide.md</code>，补上后重新生成面板即可查看。</p>'

    def section(sid: str, category: str, title: str, count: int, when_dt: datetime | None, body: str) -> str:
        change = f"变更 {rel_html(when_dt)}" if when_dt else "未提交"
        return (
            f'<section id="{sid}" data-category="{category}">'
            f'<h3 class="sec-h"><button type="button" class="sec-head" aria-expanded="true" aria-controls="fold-{sid}" disabled>'
            f'<span class="category-mark" aria-hidden="true"></span><span class="sec-title">{title}</span>'
            f'<span class="sec-count">{count} 项{"待办" if sid == "plan" else ""}</span>'
            f'<span class="sec-meta" title="{fmt_date(when_dt)}">{change}</span>'
            f'<span class="chev" aria-hidden="true"></span></button></h3>'
            f'<div class="fold" id="fold-{sid}">{body}</div></section>'
        )

    sections = [
        ("skills", "skills", "自研技能", len(skills), t_skills, skills_body),
        ("tp-skills", "skills", "第三方技能", tp_count, t_tp, table_html(["名称", "用途"], tp_rows)),
        ("guide", "guide", "技能速查", sum(len(g["entries"]) for g in guide_groups), t_guide, guide_body),
        ("plugins", "plugins", "自研插件", len(plugins), t_plugins, plugins_body),
        ("tp-plugins", "plugins", "第三方插件", len(tpp), t_tpp, tpp_body),
        ("prompts", "prompts", "常用提示词", len(prompts), t_prompts, prompts_body),
        ("core-prompt", "prompts", "核心提示词", int(bool(core_text)), t_core, core_body),
        ("mcp", "mcp", "MCP 服务器模板", len(mcp), t_mcp, mcp_body),
        ("plan", "plan", "当前规划", len(plan_open), t_plan, plan_body),
    ]
    categories = {"skills": "技能", "plugins": "插件", "prompts": "提示词", "mcp": "MCP 服务器"}
    totals = {category: sum(row[3] for row in sections if row[1] == category) for category in categories}
    mix = "".join(
        f'<span data-category="{category}" style="flex-grow:{count}"></span>'
        for category, count in totals.items() if count
    )
    legend = "".join(
        f'<li data-category="{category}"><span>{label}</span><b>{totals[category]}</b></li>'
        for category, label in categories.items()
    )
    toc = "".join(
        f'<a href="#{sid}"{" class=maintenance" if sid == "plan" else ""}>'
        f'{"MCP 模板" if sid == "mcp" else title}</a>'
        for sid, _, title, *_ in sections
    )
    inventory = "".join(section(*item) for item in sections)
    snapshot_time = now.astimezone()
    commit_date = fmt_date(repo_last)
    commit = f'<time datetime="{commit_date}">{commit_date}</time>' if repo_last else commit_date

    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Qi 资产面板</title>
<style>{CSS}</style>
</head><body>
<a class="skip" href="#catalog">跳到资产清单</a>
<div class="shell">
<header class="topbar">
  <div class="brand"><span class="seal">Qi</span><span>个人 AI 工具配置中心</span></div>
  <p class="snapshot">快照生成于 <time datetime="{snapshot_time.isoformat(timespec="minutes")}">{snapshot_time:%Y-%m-%d %H:%M}</time></p>
</header>
<main>
  <div class="hero">
    <div class="hero-main">
      <h1>可视化资产面板</h1>
      <p>汇总 Qi 仓库收录的技能、插件、提示词和连接模板。</p>
      <p class="commit"><span>仓库最近提交</span>{commit} <span>{days_ago(repo_last)}</span></p>
    </div>
    <div class="distribution">
      <div class="distribution-head">
        <h2>仓库资产</h2>
        <div class="asset-total"><strong>{sum(totals.values())}</strong><span>项</span></div>
      </div>
      <div class="mix" aria-hidden="true">{mix}</div>
      <ul class="legend" aria-label="按类型统计">{legend}</ul>
    </div>
  </div>
  <div class="workspace">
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
<script>{JS}</script><script>{GUIDEJS}</script><script>{COPYJS}</script>
</body></html>"""


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):  # Windows 控制台默认 GBK，避免中文乱码
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        html = render()
    except GuideError as exc:
        print(f"技能速查文件有误，面板未生成：{exc}", file=sys.stderr)
        return 1
    OUT.write_text(html, encoding="utf-8")
    print(f"已生成 {OUT}（{OUT.stat().st_size / 1024:.1f} KB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
