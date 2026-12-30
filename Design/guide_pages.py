"""Publish the same navigation and local assets on Pages and in offline guides."""

from hashlib import sha256
from html import escape
from pathlib import Path
import re

import markdown

DESIGN = Path(__file__).resolve().parent
SITE = DESIGN.parent / "docs"


def site_page(html, relative):
    """Resolve local links from this page and refresh only the assets that changed."""
    root = "../" * (len(relative.parts) - 1)
    library = relative == Path("index.html")
    guide = relative.parts[0] == "Guides"
    home = "" if library else root + "index.html"
    nav = (DESIGN / "navigation.html").read_text().strip()
    nav = nav.replace("{{start}}", home or "#top").replace("{{home}}", home)
    if guide:
        nav = nav.replace('#guides">', '#guides" aria-current="location">')

    assets = ["site.css", "navigation.js"]
    if library:
        assets.extend(["library.css", "library.js"])
    if relative.as_posix() in ("Guides/Pull/Use.html", "Guides/Tape/Use.html"):
        assets.append("tape.css")
    if guide:
        assets.append("guide.css")
    tags = []
    for name in assets:
        version = sha256((SITE / name).read_bytes()).hexdigest()[:12]
        url = f"{root}{name}?v={version}"
        if name.endswith(".css"):
            tags.append(f'<link rel="stylesheet" href="{url}">')
        else:
            tags.append(f'<script defer src="{url}"></script>')
    if not library:
        tags.append('<meta name="theme-color" content="#070910">')
    return (
        html.replace("{{site}}", "\n".join(tags))
        .replace("{{navigation}}", nav)
        .replace("{{root}}", root)
    )


def fragment(text, separator):
    # Retain the anchors in the original assembly notes.
    return re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", separator)


def sections(headings):
    if len(headings) < 2:
        return ""
    items = "".join(
        f'<li><a href="#{escape(item["id"])}">{escape(item["name"])}</a></li>'
        for item in headings
    )
    return f"""<aside class="contents" aria-label="On this page">
<details open><summary>On this page</summary><ol>{items}</ol></details>
<a href="#top">Back to top ↑</a></aside>"""


def publish_guides(source, destination):
    template = (DESIGN / "guide_page.html").read_text()
    for path in sorted(source.rglob("*.md")):
        relative = path.relative_to(source)
        target = destination / relative.parent / (path.stem + "-guide.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        parser = markdown.Markdown(
            extensions=["tables", "toc", "sane_lists"],
            extension_configs={"toc": {"slugify": fragment}},
        )
        text = path.read_text()
        body = parser.convert(text)
        # Leave remote URLs such as the editable source links intact.
        body = re.sub(r'href="(?!https?://)([^"#]*?)\.md(?=["#])', r'href="\1-guide.html', body)
        body = body.replace("<img ", '<img loading="lazy" ')
        title = text.splitlines()[0].lstrip("# ")
        heading, end, body = body.partition("</h1>")
        page = template.replace("{{title}}", escape(title))
        page = page.replace("{{heading}}", heading + end)
        page = page.replace("{{sections}}", sections(parser.toc_tokens[0]["children"]))
        relative_html = Path("Guides") / target.relative_to(destination)
        target.write_text(site_page(page.replace("{{content}}", body), relative_html))


def publish_pages(destination, views):
    """Write all secondary pages to the build directory with one shared header."""
    publish_guides(SITE / "Guides", destination / "Guides")
    pages = DESIGN / "pages"
    static = {p.relative_to(pages): p.read_text() for p in pages.rglob("*.html")}
    for relative, html in (views | static).items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(site_page(html, relative))
