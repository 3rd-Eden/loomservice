"""Make the assembly notes readable on Pages and from a downloaded folder."""

from html import escape
from pathlib import Path
import re

import markdown


def fragment(text, separator):
    # Retain the anchors in the original assembly notes.
    return re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", separator)


def publish_guides(source, destination):
    template = Path(__file__).with_name("guide_page.html").read_text()
    for path in sorted(source.rglob("*.md")):
        relative = path.relative_to(source)
        target = destination / relative.parent / (path.stem + "-guide.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        body = markdown.markdown(
            path.read_text(),
            extensions=["tables", "toc", "sane_lists"],
            extension_configs={"toc": {"slugify": fragment}},
        )
        # Leave remote URLs such as the editable source links intact.
        body = re.sub(r'href="(?!https?://)([^"#]*?)\.md(?=["#])', r'href="\1-guide.html', body)
        body = body.replace("<img ", '<img loading="lazy" ')
        title = path.read_text().splitlines()[0].lstrip("# ")
        page = template.replace("{{title}}", escape(title))
        page = page.replace("{{root}}", "../" * len(relative.parts))
        target.write_text(page.replace("{{content}}", body))
