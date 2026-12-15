"""Generate the profile README's SVG assets.

    python3 scripts/build.py          # every asset, stats from the cached data
    python3 scripts/build.py stats    # refetch stats from GitHub (needs GITHUB_TOKEN), rebuild stats only
"""

import base64
import io
import json
import os
import sys
import urllib.request
from datetime import date
from functools import cache
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ROOT / "fonts"
STATS_CACHE = ROOT / "scripts" / "stats.json"
USER = "jafranonline"

THEMES = {
    "light": dict(bg="#F6F4EF", surface="#FBFAF7", border="#E3DFD6", text="#1E1F22",
                  muted="#6B6860", faint="#A8A39A", line="#DCD7CD", accent="#C4552D"),
    "dark": dict(bg="#151618", surface="#1A1B1E", border="#2A2B2F", text="#ECE9E3",
                 muted="#9A968E", faint="#5E5B56", line="#2C2D31", accent="#E2774E"),
}

CHARSET = "".join(chr(c) for c in range(32, 127)) + "·→–’"

FONT_SPECS = {
    "serif": ("InstrumentSerif-Regular.ttf", None),
    "serif-italic": ("InstrumentSerif-Italic.ttf", None),
    "sans": ("Geist-VF.ttf", 400),
    "sans-medium": ("Geist-VF.ttf", 560),
    "mono": ("GeistMono-VF.ttf", 400),
}


@cache
def font_face(name: str) -> str:
    file, weight = FONT_SPECS[name]
    font = TTFont(FONTS / file)
    if weight is not None:
        font = instancer.instantiateVariableFont(font, {"wght": weight})
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga"]
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=CHARSET)
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def svg(width: int, height: int, fonts: list[str], css: str, body: str, title: str) -> str:
    faces = "".join(font_face(f) for f in fonts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        f"<style>{faces}{css}"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
        f"{body}</svg>"
    )


def write(name: str, theme: str, content: str) -> None:
    path = ASSETS / f"{name}-{theme}.svg"
    path.write_text(content)
    print(f"wrote {path.relative_to(ROOT)} ({len(content) // 1024} KB)")


def text(x, y, s, cls, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def hero(t: dict) -> str:
    w, h = 840, 320
    cx, cy = 690, 160
    css = f"""
.mono{{font:12px 'mono';letter-spacing:.14em;fill:{t['muted']}}}
.name{{font:92px 'serif';fill:{t['text']};letter-spacing:-.01em}}
.name-i{{font:92px 'serif-italic';fill:{t['accent']}}}
.role{{font:19px 'sans-medium';fill:{t['text']}}}
.sub{{font:17px 'sans';fill:{t['muted']}}}
.motto{{font:14px 'mono';fill:{t['muted']}}}
.rise{{animation:rise 1s cubic-bezier(.2,.7,.1,1) both}}
.fade{{animation:fade .8s ease both}}
.d1{{animation-delay:.15s}}.d2{{animation-delay:.6s}}.d3{{animation-delay:.8s}}.d4{{animation-delay:1.1s}}
.rule{{stroke:{t['accent']};stroke-width:2;stroke-dasharray:64;stroke-dashoffset:64;animation:draw .7s .5s ease forwards}}
.cursor{{fill:{t['accent']};animation:blink 1.1s steps(1) infinite}}
.ring{{fill:none;stroke:{t['line']}}}
@keyframes rise{{from{{transform:translateY(150px)}}to{{transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes blink{{50%{{opacity:0}}}}
"""

    def orbit(r, dur, dot_r, color, start_deg, reverse=False):
        sweep = f"{start_deg + (-360 if reverse else 360)}"
        return (
            f'<circle class="ring" cx="{cx}" cy="{cy}" r="{r}"/>'
            f'<g><circle cx="{cx + r}" cy="{cy}" r="{dot_r}" fill="{color}"/>'
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="{start_deg} {cx} {cy}" to="{sweep} {cx} {cy}" dur="{dur}s" repeatCount="indefinite"/></g>'
        )

    orbits = (
        f'<g class="fade d3">'
        f'{orbit(46, 14, 3, t["text"], 30)}'
        f'{orbit(84, 26, 4.5, t["accent"], 200, reverse=True)}'
        f'{orbit(122, 40, 2.5, t["faint"], 110)}'
        f'<circle cx="{cx}" cy="{cy}" r="7" fill="{t["accent"]}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="7" fill="none" stroke="{t["accent"]}" opacity=".35">'
        f'<animate attributeName="r" values="7;22" dur="2.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".45;0" dur="2.8s" repeatCount="indefinite"/></circle>'
        f"</g>"
    )

    body = (
        f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}"/>'
        '<clipPath id="nameclip"><rect x="0" y="60" width="600" height="138"/></clipPath>'
        f'<g class="fade">{text(56, 70, "DHAKA, BANGLADESH  ·  SINCE 2018", "mono")}</g>'
        '<g clip-path="url(#nameclip)"><g class="rise d1">'
        f'<text x="52" y="152" class="name">Jafran <tspan class="name-i">Hasan</tspan></text>'
        "</g></g>"
        '<line class="rule" x1="57" y1="186" x2="121" y2="186"/>'
        f'<g class="fade d2">{text(56, 222, "I build agents that do the boring parts.", "role")}</g>'
        f'<g class="fade d3">{text(56, 250, "Architect at heart, security first, no language limits.", "sub")}</g>'
        f'<g class="fade d4">{text(56, 284, "$ think --more && code --less", "motto")}'
        f'<rect class="cursor" x="304" y="273" width="8" height="15"/></g>'
        f"{orbits}"
    )
    return svg(w, h, ["mono", "serif", "serif-italic", "sans", "sans-medium"], css, body,
               "Jafran Hasan. I build agents that do the boring parts.")


AI_WORK = [
    ("01  ·  AGENTS", "Agents & tool use",
     ["Agent loops that plan, call tools", "and recover on their own."]),
    ("02  ·  MCP", "MCP & Claude Code",
     ["Servers, skills, hooks and subagents", "that put Claude to real work."]),
    ("03  ·  RETRIEVAL", "RAG & search",
     ["Embeddings and hybrid search that", "ground answers in the right context."]),
]

CRAFT = [
    ("01  ·  ARCHITECTURE", "Systems design",
     ["Data models, APIs and trade-offs,", "settled before the first line."]),
    ("02  ·  SECURITY", "Cyber security",
     ["Threat models, hardening, auth and", "audits, built in from the start."]),
    ("03  ·  EDGE", "Cloudflare Workers",
     ["Workers, D1, KV, R2, Durable Objects,", "Queues, Workflows and Workers AI."]),
    ("04  ·  ANALYSIS", "Requirements",
     ["Turning vague asks into clear scope", "and acceptance criteria."]),
    ("05  ·  FUNDAMENTALS", "Algorithms",
     ["Right data structures and complexity,", "fewer round trips, less memory."]),
    ("06  ·  LEADERSHIP", "Leading teams",
     ["Lead engineer and department head.", "Agile, Scrum and steady delivery."]),
    ("07  ·  QUALITY", "Testing",
     ["Unit, integration and end-to-end tests", "that catch real regressions."]),
    ("08  ·  OPERATIONS", "DevOps",
     ["CI/CD, Linux servers, containers", "and observability, run with care."]),
    ("09  ·  HARDWARE", "Robotics & circuits",
     ["Microcontrollers, sensors and", "microelectronics that move things."]),
]

AI_NOTE = "parallel Claude Code agents with my own skills, hooks and MCP servers"


def grid_section(t: dict, items: list, title: str, note: str | None = None) -> str:
    w, col, row_h = 840, 264, 150
    rows = (len(items) + 2) // 3
    grid_h = 40 + rows * row_h - 10
    h = grid_h + 74 if note else (rows - 1) * row_h + 178
    css = f"""
.mono{{font:11px 'mono';letter-spacing:.14em;fill:{t['muted']}}}
.title{{font:27px 'serif';fill:{t['text']}}}
.desc{{font:13.5px 'sans';fill:{t['muted']}}}
.note{{font:13px 'mono';fill:{t['muted']}}}
.in{{animation:in .7s cubic-bezier(.2,.7,.1,1) both}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{50%{{opacity:.25}}}}
"""
    cells = []
    for n, (label, heading, lines) in enumerate(items):
        r, c = divmod(n, 3)
        x, y = 36 + c * col, r * row_h
        divider = (f'<line x1="{x - 18}" y1="{y + 40}" x2="{x - 18}" y2="{y + 150}" stroke="{t["line"]}"/>'
                   if c else "")
        rule = (f'<line x1="36" y1="{y + 4}" x2="{w - 36}" y2="{y + 4}" stroke="{t["line"]}"/>'
                if r and c == 0 else "")
        desc = "".join(text(x, y + 116 + i * 20, line, "desc") for i, line in enumerate(lines))
        cells.append(
            f'<g class="in" style="animation-delay:{0.1 + n * 0.1:.2f}s">{rule}{divider}'
            f'{text(x, y + 50, label, "mono")}{text(x - 1, y + 88, heading, "title")}{desc}</g>'
        )
    footer = ""
    if note:
        y = grid_h + 2
        footer = (
            f'<g class="in" style="animation-delay:.5s">'
            f'<line x1="36" y1="{y}" x2="{w - 36}" y2="{y}" stroke="{t["line"]}"/>'
            f'<circle class="pulse" cx="40" cy="{y + 29}" r="4" fill="{t["accent"]}"/>'
            f'<text x="56" y="{y + 33}" class="note">Daily driver: '
            f'<tspan fill="{t["text"]}">{escape(note)}</tspan></text></g>'
        )
    body = f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}"/>{"".join(cells)}{footer}'
    return svg(w, h, ["mono", "serif", "sans"], css, body,
               f"{title}: " + "; ".join(f"{hd}: {' '.join(l)}" for _, hd, l in items))

PRODUCTS = [
    ("packedge", "https://packedge.dev", "SAAS  ·  WORDPRESS", "PackEdge",
     ["The business OS for WordPress plugin", "makers: licensing, releases, analytics."]),
    ("xinbox", "https://xinbox.dev", "SAAS  ·  AI SUPPORT", "Xinbox",
     ["Customer support, automated. Inbox, team,", "AI assistant and help center in one place."]),
    ("anycapt", "https://anycapt.com", "CHROME EXTENSION  ·  AI", "AnyCapt",
     ["Captions, subtitles and transcripts for any", "video or meeting on the web, 100+ languages."]),
    ("likhito", "https://likhito.com", "AI  ·  HANDWRITING", "Likhito",
     ["Paste any AI answer and get it back in", "your own handwriting on A4, ready to print."]),
    ("ajaxpress", "https://arraystory.com/ajaxpress/", "WORDPRESS PLUGIN", "AjaxPress",
     ["Turns any WordPress site into a fast", "single-page app with a persistent player."]),
    ("insane-mailer", "https://arraystory.com/insane-mailer/", "EMAIL  ·  COMING SOON", "Insane Mailer",
     ["Queue-based email sending in 130 KB.", "AWS SES, Mailgun or any SMTP."]),
]

OPEN_SOURCE = [
    ("aeon", "https://github.com/jafranonline/aeon", "AI AGENT", "Aeon",
     ["A self-evolving, system-level AI agent that", "lives in your kernel. A virtual sysadmin."]),
    ("sip", "https://github.com/jafranonline/sip", "MACOS APP", "Sip",
     ["Menu bar app for Claude Code: live usage,", "scheduled sessions, a guard at the plan limit."]),
    ("iswordpress", "https://arraystory.com/wordpress-plugin-theme-detector/", "BROWSER EXTENSION", "IsWordPress",
     ["Spot WordPress sites in one click and see", "which theme and plugins they run."]),
    ("thumb-browser", "https://www.npmjs.com/package/thumb-browser", "JS LIBRARY", "Thumb",
     ["Dependency-free browser fingerprinting for", "analytics, bot detection and sessions."]),
    ("owl", "https://github.com/appdets/owl", "REAL-TIME", "Owl",
     ["Real-time push and messaging for the web,", "over WebSockets and WebRTC."]),
    ("socketcast", "https://www.npmjs.com/package/socketcast", "STREAMING", "SocketCast",
     ["Streams audio from a server to browsers", "and APIs over WebSockets."]),
]


def card(t: dict, i: int, label: str, title: str, lines: list[str]) -> str:
    w, h = 412, 168
    css = f"""
.mono{{font:11px 'mono';letter-spacing:.14em;fill:{t['muted']}}}
.title{{font:34px 'serif';fill:{t['text']}}}
.desc{{font:14.5px 'sans';fill:{t['muted']}}}
.arrow{{font:18px 'sans';fill:{t['accent']}}}
.in{{animation:in .7s {0.08 * i:.2f}s cubic-bezier(.2,.7,.1,1) both}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
"""
    desc = "".join(text(28, 118 + n * 21, line, "desc") for n, line in enumerate(lines))
    body = (
        f'<g class="in"><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" '
        f'fill="{t["surface"]}" stroke="{t["border"]}"/>'
        f'<rect x="28" y="28" width="6" height="6" rx="1" fill="{t["accent"]}"/>'
        f'{text(44, 35, label, "mono")}'
        f'{text(26, 84, title, "title")}'
        f'{text(w - 28, 84, "→", "arrow", anchor="end")}'
        f"{desc}</g>"
    )
    return svg(w, h, ["mono", "serif", "sans"], css, body, f"{title}: {' '.join(lines)}")


def physics(t: dict) -> str:
    import math
    w, h = 840, 270
    cx, cy, r = 680, 135, 84
    css = f"""
.mono{{font:11px 'mono';letter-spacing:.14em;fill:{t['muted']}}}
.big{{font:40px 'serif';fill:{t['text']}}}
.big-i{{font:40px 'serif-italic';fill:{t['accent']}}}
.sub{{font:15px 'sans';fill:{t['muted']}}}
.pole{{font:13px 'mono';fill:{t['muted']}}}
.in{{animation:in .8s cubic-bezier(.2,.7,.1,1) both}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
"""
    steps = 48
    pts = [(cx + 58 * math.cos(2 * math.pi * k / steps), cy - 46 + 16 * math.sin(2 * math.pi * k / steps))
           for k in range(steps + 1)]
    xs = ";".join(f"{x:.1f}" for x, _ in pts)
    ys = ";".join(f"{y:.1f}" for _, y in pts)
    anim = lambda attr, vals: f'<animate attributeName="{attr}" values="{vals}" dur="7s" repeatCount="indefinite"/>'
    sphere = (
        f'<g class="in" style="animation-delay:.3s">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="22" fill="none" stroke="{t["line"]}" stroke-dasharray="3 4"/>'
        f'<ellipse cx="{cx}" cy="{cy - 46}" rx="58" ry="16" fill="none" stroke="{t["accent"]}" stroke-opacity=".3"/>'
        f'<line x1="{cx}" y1="{cy - r - 8}" x2="{cx}" y2="{cy + r + 8}" stroke="{t["line"]}"/>'
        f'{text(cx + 10, cy - r - 4, "|0>", "pole")}{text(cx + 10, cy + r + 14, "|1>", "pole")}'
        f'<line x1="{cx}" y1="{cy}" x2="{pts[0][0]:.1f}" y2="{pts[0][1]:.1f}" stroke="{t["accent"]}" stroke-width="2">'
        f'{anim("x2", xs)}{anim("y2", ys)}</line>'
        f'<circle r="5" fill="{t["accent"]}" cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}">{anim("cx", xs)}{anim("cy", ys)}</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="3" fill="{t["text"]}"/></g>'
    )
    body = (
        f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}"/>'
        f'<g class="in">{text(48, 62, "CLASSICAL  ·  QUANTUM", "mono")}'
        f'<text x="46" y="118" class="big">Not bound to</text>'
        f'<text x="46" y="162" class="big">zero <tspan class="big-i">and</tspan> one.</text></g>'
        f'<g class="in" style="animation-delay:.2s">'
        f'{text(48, 206, "I study classical and quantum physics and carry", "sub")}'
        f'{text(48, 228, "that thinking back into how I build technology.", "sub")}</g>'
        f"{sphere}"
    )
    return svg(w, h, ["mono", "serif", "serif-italic", "sans"], css, body,
               "Off the clock: classical and quantum physics. Not bound to zero and one.")


JOBS = [
    ("2021 – NOW", "Senior Software Engineer", "WPPOOL"),
    ("2019 – 2021", "Lead Software Engineer", "Combosoft Ltd"),
    ("2019", "Full Stack Developer", "Linkin Group"),
    ("2018 – 2019", "Head of Web Design & Development", "Global IT & Language Institute"),
]


def timeline(t: dict) -> str:
    row = 64
    w, top = 840, 48
    h = top + row * (len(JOBS) - 1) + 36
    css = f"""
.mono{{font:12px 'mono';letter-spacing:.12em;fill:{t['muted']}}}
.role{{font:26px 'serif';fill:{t['text']}}}
.org{{font:15px 'sans';fill:{t['muted']}}}
.line{{stroke:{t['line']};stroke-width:1.5;stroke-dasharray:400;stroke-dashoffset:400;animation:draw 1.2s ease forwards}}
.row{{animation:in .6s cubic-bezier(.2,.7,.1,1) both}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
"""
    x_line = 200
    rows = []
    for n, (years, role, org) in enumerate(JOBS):
        y = top + n * row
        dot = t["accent"] if n == 0 else t["faint"]
        halo = (f'<circle cx="{x_line}" cy="{y - 7}" r="12" fill="{t["accent"]}" opacity=".15"/>'
                if n == 0 else "")
        rows.append(
            f'<g class="row" style="animation-delay:{0.15 + n * 0.18:.2f}s">'
            f'{text(x_line - 32, y - 2, years, "mono", anchor="end")}'
            f'{halo}<circle cx="{x_line}" cy="{y - 7}" r="5" fill="{dot}" stroke="{t["bg"]}" stroke-width="3"/>'
            f'<text x="{x_line + 32}" y="{y}" class="role">{escape(role)}'
            f'<tspan class="org" dx="14">{escape(org)}</tspan></text></g>'
        )
    body = (
        f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}"/>'
        f'<line class="line" x1="{x_line}" y1="{top - 7}" x2="{x_line}" y2="{top - 7 + row * (len(JOBS) - 1)}"/>'
        + "".join(rows)
    )
    return svg(w, h, ["mono", "serif", "sans"], css, body,
               "Experience: " + "; ".join(f"{r} at {o} ({y})" for y, r, o in JOBS))


STATS_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}
"""


def fetch_stats() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set; locally run: GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py stats")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": STATS_QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-readme-build"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        sys.exit(f"GitHub GraphQL error: {payload['errors']}")
    user = payload["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    stats = {
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in user["repositories"]["nodes"]),
        "followers": user["followers"]["totalCount"],
        "contributions": calendar["totalContributions"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in calendar["weeks"]],
        "updated": date.today().isoformat(),
    }
    STATS_CACHE.write_text(json.dumps(stats))
    print(f"fetched stats: {stats['repos']} repos, {stats['stars']} stars, {stats['contributions']} contributions")
    return stats


def stats_card(t: dict, s: dict) -> str:
    w, h = 840, 250
    cell, gap = 11, 3
    css = f"""
.mono{{font:11px 'mono';letter-spacing:.14em;fill:{t['muted']}}}
.num{{font:44px 'serif';fill:{t['text']}}}
.cell{{animation:fade .5s ease both}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
"""
    figures = [("CONTRIBUTIONS, 12 MO", s["contributions"]), ("PUBLIC REPOS", s["repos"]),
               ("STARS", s["stars"]), ("FOLLOWERS", s["followers"])]
    nums = "".join(
        f'{text(40 + n * 200, 74, f"{value:,}", "num")}{text(42 + n * 200, 98, label, "mono")}'
        for n, (label, value) in enumerate(figures)
    )
    peak = max((c for wk in s["weeks"] for c in wk), default=0) or 1
    weeks = s["weeks"][-53:]
    grid_w = len(weeks) * (cell + gap) - gap
    x0, y0 = (w - grid_w) / 2, 134
    cells = []
    for wi, wk in enumerate(weeks):
        for di, count in enumerate(wk):
            level = 0 if count == 0 else min(4, 1 + int(4 * (count / peak) ** 0.5))
            fill, op = (t["line"], 1) if level == 0 else (t["accent"], (0.28, 0.5, 0.75, 1)[level - 1])
            cells.append(
                f'<rect class="cell" style="animation-delay:{wi * 0.012:.3f}s" x="{x0 + wi * (cell + gap):.1f}" '
                f'y="{y0 + di * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}" fill-opacity="{op}"/>'
            )
    body = f'<rect width="{w}" height="{h}" rx="18" fill="{t["bg"]}"/>{nums}{"".join(cells)}'
    return svg(w, h, ["mono", "serif"], css, body,
               f"{s['contributions']} contributions in the last year, {s['repos']} public repos, {s['stars']} stars")


def build_stats(refetch: bool) -> None:
    s = fetch_stats() if refetch else json.loads(STATS_CACHE.read_text())
    for name, t in THEMES.items():
        write("stats", name, stats_card(t, s))


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    if sys.argv[1:] == ["stats"]:
        build_stats(refetch=True)
        return
    for name, t in THEMES.items():
        write("hero", name, hero(t))
        write("experience", name, timeline(t))
        write("ai", name, grid_section(t, AI_WORK, "What I build with AI", AI_NOTE))
        write("craft", name, grid_section(t, CRAFT, "Beyond the code"))
        write("physics", name, physics(t))
        for i, (slug, _, label, title, lines) in enumerate(PRODUCTS + OPEN_SOURCE):
            write(f"project-{slug}", name, card(t, i % 6, label, title, lines))
    build_stats(refetch=not STATS_CACHE.exists())


if __name__ == "__main__":
    main()
