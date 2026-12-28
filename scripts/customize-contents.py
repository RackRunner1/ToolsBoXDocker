#!/usr/bin/env python3
"""Customize a freshly cloned ToolsBoXMachine checkout for ToolsBoXDocker.

Usage: customize-contents.py [contents-dir]

The script removes pages and links that do not belong in the Docker edition and
points the GitHub links to the ToolsBoXDocker repository. It is idempotent.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REMOVED_PAGES = ("app", "about", "philosophy")
TOOLSBOX_DOCKER_URL = "https://github.com/ToolsBoXCompany/ToolsBoXDocker"
GITHUB_MACHINE_RE = re.compile(
    r"https://github\.com/[A-Za-z0-9_.-]+/ToolsBoXMachine"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def remove_anchor(html: str, href_pattern: str) -> str:
    """Remove <a ...>...</a> elements whose href matches href_pattern."""
    pattern = re.compile(
        r"[ \t]*<a\b(?=[^>]*\bhref=\"" + href_pattern + r"\")[^>]*>.*?</a\s*>[ \t]*\n?",
        re.DOTALL,
    )
    return pattern.sub("", html)


def update_navbar(path: Path) -> None:
    if not path.exists():
        return

    html = read(path)
    html = remove_anchor(html, r"/pages/app")
    html = remove_anchor(html, r"https://mastodon\.social/[^\"]*")
    # Remove the edition label next to the logo.
    html = re.sub(
        r"[ \t]*<a\b(?=[^>]*\bclass=\"[^\"]*\bnav-edition\b[^\"]*\")[^>]*>.*?</a\s*>[ \t]*\n?",
        "",
        html,
        flags=re.DOTALL,
    )
    html = GITHUB_MACHINE_RE.sub(TOOLSBOX_DOCKER_URL, html)
    write(path, html)


def update_footer(path: Path) -> None:
    if not path.exists():
        return

    html = read(path)

    # Remove the whole "Project" column (About, Philosophy, Status).
    project_column = re.compile(
        r"[ \t]*<div class=\"footer-column\">\s*"
        r"<h2 class=\"footer-heading\">Project</h2>.*?</div>[ \t]*\n?",
        re.DOTALL,
    )
    html = project_column.sub("", html)

    # Remove links that may remain even if the markup changed slightly.
    for href in (r"/pages/about", r"/pages/philosophy", r"https://status\.tbxm\.org[^\"]*"):
        html = remove_anchor(html, href)

    # Remove the Mastodon link and point GitHub to ToolsBoXDocker.
    html = remove_anchor(html, r"https://mastodon\.social/[^\"]*")
    html = GITHUB_MACHINE_RE.sub(TOOLSBOX_DOCKER_URL, html)
    write(path, html)


def remove_pages(root: Path) -> None:
    for name in REMOVED_PAGES:
        page = root / "pages" / f"{name}.html"
        if page.exists():
            page.unlink()

        og_image = root / "og" / f"{name}.png"
        if og_image.exists():
            og_image.unlink()


def update_sitemap(path: Path) -> None:
    if not path.exists():
        return

    xml = read(path)
    page_re = "|".join(REMOVED_PAGES)
    pattern = re.compile(
        r"[ \t]*<url>\s*<loc>[^<]*/pages/(?:" + page_re + r")(?:\.html)?/?</loc>"
        r".*?</url>[ \t]*\n?",
        re.DOTALL,
    )
    write(path, pattern.sub("", xml))


def update_llms(path: Path) -> None:
    if not path.exists():
        return

    page_re = "|".join(REMOVED_PAGES)
    pattern = re.compile(
        r"^.*\]\(/pages/(?:" + page_re + r")(?:\.html)?\).*$\n?",
        re.MULTILINE,
    )
    write(path, pattern.sub("", read(path)))


def update_catalog(path: Path) -> None:
    if not path.exists():
        return

    data = json.loads(read(path))
    pages = data.get("pages")
    if isinstance(pages, list):
        removed = {f"/pages/{name}" for name in REMOVED_PAGES}
        data["pages"] = [
            page
            for page in pages
            if not (isinstance(page, dict) and page.get("url") in removed)
        ]
    write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def update_calculator(path: Path) -> None:
    if not path.exists():
        return

    html = read(path)

    # Remove the ToolsBoXApp mention from the main content.
    html = re.sub(
        r"See the\s*<a href=\"/pages/privacy\">privacy policy</a> for details, or try\s*"
        r"<a href=\"/pages/app\">ToolsBoXApp</a> if you want a fully offline\s*"
        r"desktop copy of the tools\.",
        'See the <a href="/pages/privacy">privacy policy</a> for details.',
        html,
    )

    # Remove ToolsBoXApp mentions from the FAQ (visible text and JSON-LD).
    html = re.sub(
        r",\s*or you can use the offline\s+ToolsBoXApp for a fully local copy\.",
        ".",
        html,
    )
    html = re.sub(
        r", or you can use the offline ToolsBoXApp for a fully local copy\.",
        ".",
        html,
    )
    html = re.sub(
        r"\s*<a href=\"/pages/app\">ToolsBoXApp</a>",
        "",
        html,
    )
    write(path, html)


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "contents")
    if not root.is_dir():
        print(f"error: contents directory not found: {root}", file=sys.stderr)
        return 1

    remove_pages(root)
    update_navbar(root / "ui" / "navbar.html")
    update_footer(root / "ui" / "footer.html")
    update_sitemap(root / "sitemap.xml")
    update_llms(root / "llms.txt")
    update_catalog(root / "public" / "tools" / "index.json")
    update_calculator(root / "tools" / "calculator" / "calculator.html")

    print(f"Customized ToolsBoXMachine contents in {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
