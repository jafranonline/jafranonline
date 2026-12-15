"""Render readme.md the way GitHub does and write .preview/{light,dark}.html for local review.

Uses GitHub's markdown render API (renders only, publishes nothing). Serve the repo root:
    python3 scripts/preview.py && python3 -m http.server 8787
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".preview"

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Preview ({theme})</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/github-markdown-{theme}.min.css">
<style>body{{margin:0;background:{bg}}}.box{{max-width:880px;margin:32px auto;border:1px solid {border};border-radius:6px;padding:24px}}</style>
</head><body><div class="box markdown-body">{html}</div></body></html>"""


def main() -> None:
    html = subprocess.run(
        ["gh", "api", "markdown", "-f", f"text={(ROOT / 'readme.md').read_text()}", "-f", "mode=markdown"],
        check=True, capture_output=True, text=True,
    ).stdout
    html = html.replace('src="assets/', 'src="../assets/').replace('srcset="assets/', 'srcset="../assets/')
    OUT.mkdir(exist_ok=True)
    for theme, bg, border in (("light", "#ffffff", "#d0d7de"), ("dark", "#0d1117", "#30363d")):
        forced = re.sub(r'<source media="\(prefers-color-scheme: dark\)" srcset="([^"]+)">', "", html)
        if theme == "dark":
            forced = re.sub(r'(assets/[\w-]+)-light\.svg', r"\1-dark.svg", forced)
        (OUT / f"{theme}.html").write_text(PAGE.format(theme=theme, bg=bg, border=border, html=forced))
        print(f"wrote .preview/{theme}.html")


if __name__ == "__main__":
    main()
