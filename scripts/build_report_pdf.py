"""Build report/Group_92_A1_PhaseI_Report.pdf from its Markdown source.

Usage (needs the `markdown` package and Google Chrome / Chromium):
    python scripts/build_report_pdf.py [--chrome /path/to/chrome]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "report" / "Group_92_A1_PhaseI_Report.md"
OUT = ROOT / "report" / "Group_92_A1_PhaseI_Report.pdf"

CHROME_CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/opt/pw-browsers/chromium",
    "google-chrome",
    "chromium",
    "chromium-browser",
]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1a1a1a; }
h1.title { font-size: 20pt; margin: 0 0 2pt; }
p.subtitle { font-size: 13pt; color: #444; margin: 0 0 14pt; }
h1 { font-size: 15pt; border-bottom: 1px solid #ccc; padding-bottom: 3pt; margin-top: 18pt; }
h2 { font-size: 12.5pt; margin-top: 14pt; }
h3 { font-size: 11pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9pt; }
th, td { border: 1px solid #bbb; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #f0f0f0; }
code { font-family: Menlo, Consolas, monospace; font-size: 8.8pt; background: #f4f4f4;
       padding: 0 2pt; border-radius: 2pt; overflow-wrap: anywhere; }
pre { background: #f6f6f6; border: 1px solid #ddd; padding: 6pt; font-size: 8.3pt;
      white-space: pre-wrap; word-break: break-word; }
pre code { background: none; padding: 0; }
img { max-width: 100%; display: block; margin: 6pt auto; border: 1px solid #ddd; }
blockquote { border-left: 3px solid #ccc; margin: 6pt 0; padding: 2pt 8pt; color: #444; }
"""


def find_chrome(explicit: str | None) -> str:
    for cand in [explicit or "", *CHROME_CANDIDATES]:
        if not cand:
            continue
        path = cand if os.path.isabs(cand) else shutil.which(cand)
        if path and os.path.exists(path):
            return path
    sys.exit("Chrome/Chromium not found; pass --chrome or set CHROME.")


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if text.startswith("---\n"):
        end = text.index("\n---", 4)
        for line in text[4:end].splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip().strip('"')
        text = text[end + 4 :]
    return meta, text


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome")
    args = parser.parse_args()

    meta, body = split_front_matter(SRC.read_text(encoding="utf-8"))
    html_body = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
    header = ""
    if meta.get("title"):
        header += f'<h1 class="title">{meta["title"]}</h1>'
    if meta.get("subtitle"):
        header += f'<p class="subtitle">{meta["subtitle"]}</p>'
    html = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{meta.get("title", "")}</title>'
        f"<style>{CSS}</style></head><body>{header}{html_body}</body></html>"
    )

    # Write next to the Markdown so relative image paths (figures/...) resolve.
    with tempfile.NamedTemporaryFile(
        "w", suffix=".html", dir=SRC.parent, delete=False, encoding="utf-8"
    ) as fh:
        fh.write(html)
        html_path = Path(fh.name)
    try:
        with tempfile.TemporaryDirectory() as profile:
            subprocess.run(
                [
                    find_chrome(args.chrome),
                    "--headless=new",
                    "--disable-gpu",
                    f"--user-data-dir={profile}",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT}",
                    html_path.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    finally:
        html_path.unlink(missing_ok=True)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
