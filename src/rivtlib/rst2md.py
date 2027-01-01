r"""Convert reStructuredText to Markdown in-process, using only docutils.

    from rst_to_md import rst_to_md
    md = rst_to_md("Title\n=====\n\nSome *text* and :math:`x^2`.")

Output is GitHub-flavored Markdown, using GitHub's $`...`$ and ```math forms
for math because they protect backslashes and underscores in the LaTeX.
Problems in the RST are reported by docutils on stderr, as usual.
"""

import re

from docutils import nodes
from docutils.core import publish_doctree

# Put in front of every relative image or link path in the Markdown, e.g.
# "../project" turns "img/beam.png" into "../project/img/beam.png".
# URLs, #anchors and absolute paths are left alone. "" means no change.
# It is read on every call, so it can be changed between conversions.
PATH_PREFIX = ""

# Put in front of the hashes of every heading, e.g. "#" turns "# Title" into
# "## Title" and "## Loads" into "### Loads", making all headings smaller.
# GitHub allows six hashes at most, so longer runs are cut to six.
# "" means no change. Like PATH_PREFIX, it is read on every call.
HEADER_PREFIX = "#"

_SETTINGS = {
    "doctitle_xform": False,  # keep every title as an ordinary section
    "docinfo_xform": False,  # keep a leading field list as a field list
    "syntax_highlight": "none",  # leave code as plain text
    "smart_quotes": False,
    "_disable_config": True,  # ignore any docutils.conf on the machine
}

_ALERTS = {
    "note": "NOTE",
    "hint": "TIP",
    "tip": "TIP",
    "important": "IMPORTANT",
    "attention": "WARNING",
    "warning": "WARNING",
    "caution": "CAUTION",
    "danger": "CAUTION",
    "error": "CAUTION",
}

_SKIP = (
    nodes.comment,
    nodes.target,
    nodes.substitution_definition,
    nodes.system_message,
    nodes.pending,
    nodes.colspec,
)


def rst_to_md(text, base_level=1, **settings):
    """Return `text` (RST) as Markdown.

    base_level: heading level for the top-level sections (1 gives "#").
    settings:   extra docutils settings, e.g. report_level=3.
    """
    doctree = publish_doctree(
        text, settings_overrides={**_SETTINGS, **settings}
    )
    out = _Renderer(doctree, base_level).blocks(doctree)
    return out + "\n" if out else ""


def _slug(title):
    """Heading anchor, following GitHub's rule."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def _escape(text):
    text = re.sub(r"([\\`*\[\]<~])", r"\\\1", text)
    # snake_case is safe in Markdown; only escape underscores at word edges
    return re.sub(r"(?<!\w)_|_(?!\w)", r"\\_", text)


def _escape_line_starts(text):
    """Stop ordinary text from turning into a heading, list or quote."""
    text = re.sub(
        r"(?m)^(#{1,6}(?=\s|$)|[-+](?=\s|$)|>|=+$|-+$)", r"\\\1", text
    )
    return re.sub(r"(?m)^(\d+)([.)])(?=\s|$)", r"\1\\\2", text)


def _code(text):
    text = text.replace("\n", " ")
    runs = [len(r) for r in re.findall(r"`+", text)]
    fence = "`" * next(n for n in range(1, len(runs) + 2) if n not in runs)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _fenced(text, lang=""):
    longest = max((len(r) for r in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{lang}\n{text}\n{fence}"


def _is_relative(url):
    """True for a file path; False for URLs, anchors and absolute paths."""
    return bool(url) and not re.match(r"[a-zA-Z][\w+.-]*:|[/\\#?]", url)


def _url(url):
    if _is_relative(url):
        url = url.replace("\\", "/")
        prefix = str(PATH_PREFIX).replace("\\", "/")
        if prefix:
            url = prefix.rstrip("/") + "/" + url.removeprefix("./")
    return f"<{url}>" if re.search(r"[\s()]", url) else url


def _indent(text, first, rest):
    lines = text.split("\n")
    return "\n".join(
        [first + lines[0]] + [rest + ln if ln else "" for ln in lines[1:]]
    )


def _quote(text):
    return "\n".join(("> " + ln).rstrip() for ln in text.split("\n"))


class _Renderer:
    def __init__(self, doctree, base_level):
        self.level = base_level - 1
        self.anchors = {}
        seen = {}
        for sec in doctree.findall(nodes.section):
            slug = _slug(sec[0].astext())
            n = seen.get(slug, 0)
            seen[slug] = n + 1
            for id_ in sec["ids"]:
                self.anchors[id_] = f"{slug}-{n}" if n else slug

    # ---- dispatch ------------------------------------------------------

    def blocks(self, node, sep="\n\n"):
        parts = (self.block(c) for c in node.children)
        return sep.join(p for p in parts if p)

    def block(self, node):
        if isinstance(node, _SKIP):
            return ""
        method = getattr(self, "b_" + type(node).__name__, None)
        if method:
            return method(node)
        if type(node).__name__ in _ALERTS:
            return _quote(
                f"[!{_ALERTS[type(node).__name__]}]\n" + self.blocks(node)
            )
        if isinstance(node, (nodes.Text, nodes.Inline, nodes.TextElement)):
            return _escape_line_starts(self.inline(node).strip())
        return self.blocks(node)  # unknown container: keep its content

    def inline(self, node):
        if isinstance(node, nodes.Text):
            return self._dollars(node, _escape(node.astext()))
        if isinstance(node, _SKIP):
            return ""
        method = getattr(self, "i_" + type(node).__name__, None)
        return method(node) if method else self.inlines(node)

    def _dollars(self, node, text):
        """Stop GitHub from reading prices such as $5 and $10 as math."""
        if "$" not in text:
            return text
        block = node.parent
        while isinstance(block, nodes.Inline) and block.parent is not None:
            block = block.parent
        if block.astext().count("$") > 1 or any(block.findall(nodes.math)):
            return text.replace("$", "<span>$</span>")
        return text

    def inlines(self, node):
        return "".join(self.inline(c) for c in node.children)

    def one_line(self, node):
        return " ".join(self.inlines(node).split())

    # ---- blocks --------------------------------------------------------

    def b_section(self, node):
        self.level += 1
        out = self.blocks(node)
        self.level -= 1
        return out

    def b_title(self, node):
        if isinstance(node.parent, nodes.section):
            marks = HEADER_PREFIX + "#" * max(self.level, 1)
            marks = re.sub(r"#{7,}", "#" * 6, marks)
            return marks + " " + self.one_line(node)
        return f"**{self.one_line(node)}**"

    b_rubric = b_title

    def b_transition(self, node):
        return "---"

    def b_literal_block(self, node):
        lang = next((c for c in node["classes"] if c != "code"), "")
        return _fenced(node.astext(), node.get("language", lang))

    def b_doctest_block(self, node):
        return _fenced(node.astext(), "pycon")

    def b_math_block(self, node):
        return _fenced(node.astext().strip(), "math")

    def b_raw(self, node):
        fmt = node.get("format", "").split()
        keep = {"html", "markdown", "md"} & set(fmt)
        return node.astext().strip() if keep else ""

    def b_block_quote(self, node):
        return _quote(self.blocks(node))

    def b_attribution(self, node):
        return "— " + self.one_line(node)

    def b_admonition(self, node):
        return _quote(self.blocks(node))

    b_topic = b_sidebar = b_admonition

    def b_line_block(self, node, depth=0):
        lines = []
        for child in node.children:
            if isinstance(child, nodes.line_block):
                lines.append(self.b_line_block(child, depth + 1))
            else:
                lines.append(
                    "&emsp;" * depth + _escape_line_starts(self.one_line(child))
                )
        return (
            "\\\n".join(lines)
            if depth
            else "\\\n".join(ln or "&nbsp;" for ln in lines)
        )

    def b_image(self, node):
        return self.i_image(node)

    def b_reference(self, node):  # a linked image at block level
        return self.i_reference(node)

    def b_caption(self, node):
        return f"*{self.one_line(node)}*"

    def _items(self, node, markers):
        items, tight = [], True
        for item, marker in zip(node.children, markers):
            simple = all(
                isinstance(c, (nodes.bullet_list, nodes.enumerated_list))
                or (i == 0 and isinstance(c, nodes.paragraph))
                for i, c in enumerate(item.children)
            )
            tight = tight and simple
            body = self.blocks(item, "\n" if simple else "\n\n")
            items.append(_indent(body, marker, " " * len(marker)).rstrip())
        return ("\n" if tight else "\n\n").join(items)

    def b_bullet_list(self, node):
        return self._items(node, ["- "] * len(node))

    def b_enumerated_list(self, node):
        start = node.get("start", 1)
        return self._items(node, [f"{start + i}. " for i in range(len(node))])

    def b_definition_list(self, node):
        items = []
        for item in node.children:
            terms = [
                self.one_line(c)
                for c in item.children
                if isinstance(c, (nodes.term, nodes.classifier))
            ]
            body = "\n\n".join(
                self.blocks(c)
                for c in item.children
                if isinstance(c, nodes.definition)
            )
            text = f"**{' : '.join(terms)}**\n\n{body}"
            items.append(_indent(text, "- ", "  ").rstrip())
        return "\n\n".join(items)

    def b_field_list(self, node):
        items = []
        for field in node.children:
            name, body = field.children
            text = f"**{self.one_line(name)}:** {self.blocks(body)}"
            items.append(_indent(text, "- ", "  ").rstrip())
        return "\n".join(items)

    def b_option_list(self, node):
        items = []
        for item in node.children:
            opts = ", ".join(_code(o.astext()) for o in item[0].children)
            items.append(_indent(f"{opts}: {self.blocks(item[1])}", "- ", "  "))
        return "\n".join(items)

    def b_footnote(self, node):
        label = node[0].astext()
        body = "\n\n".join(self.block(c) for c in node.children[1:])
        return _indent(body, f"[^{label}]: ", "    ")

    b_citation = b_footnote

    def b_table(self, node):
        title = "".join(
            f"**{self.one_line(c)}**\n\n"
            for c in node.children
            if isinstance(c, nodes.title)
        )
        group = next(node.findall(nodes.tgroup))
        ncols = group["cols"]
        grid, nhead = [], 0
        carry = {}  # column -> rows still covered by a row span
        for part in group.children:
            if not isinstance(part, (nodes.thead, nodes.tbody)):
                continue
            for row in part.children:
                cells, entries = [], iter(row.children)
                while len(cells) < ncols:
                    col = len(cells)
                    if carry.get(col):
                        carry[col] -= 1
                        cells.append("")
                        continue
                    entry = next(entries, None)
                    if entry is None:
                        cells.append("")
                        continue
                    span = entry.get("morecols", 0) + 1
                    for c in range(col, col + span):
                        carry[c] = entry.get("morerows", 0)
                    cells += [self._cell(entry)] + [""] * (span - 1)
                grid.append(cells)
                nhead += isinstance(part, nodes.thead)
        # Markdown tables have exactly one header row
        if nhead == 0:
            grid.insert(0, [""] * ncols)
        elif nhead > 1:
            head = [" ".join(filter(None, col)) for col in zip(*grid[:nhead])]
            grid[:nhead] = [head]
        grid.insert(1, ["---"] * ncols)
        return title + "\n".join("| " + " | ".join(r) + " |" for r in grid)

    def _cell(self, entry):
        text = self.blocks(entry).replace("|", "\\|")
        text = re.sub(r"\n{2,}", "<br>", text)
        return text.replace(
            "\n",
            "<br>"
            if len(entry) and not isinstance(entry[0], nodes.paragraph)
            else " ",
        )

    # ---- inline --------------------------------------------------------

    def i_emphasis(self, node):
        return f"*{self.inlines(node)}*"

    i_title_reference = i_emphasis

    def i_strong(self, node):
        return f"**{self.inlines(node)}**"

    def i_literal(self, node):
        return _code(node.astext())

    def i_math(self, node):
        return f"$`{node.astext()}`$"

    def i_subscript(self, node):
        return f"<sub>{self.inlines(node)}</sub>"

    def i_superscript(self, node):
        return f"<sup>{self.inlines(node)}</sup>"

    def i_raw(self, node):
        return self.b_raw(node)

    def i_reference(self, node):
        text = self.inlines(node).strip()
        uri = node.get("refuri")
        if uri:
            if not _is_relative(uri) and node.astext() in (
                uri,
                uri.removeprefix("mailto:"),
            ):
                return f"<{node.astext()}>"
            return f"[{text}]({_url(uri)})"
        anchor = self.anchors.get(node.get("refid"))
        return f"[{text}](#{anchor})" if anchor else text

    def i_image(self, node):
        alt = _escape(node.get("alt", ""))
        return f"![{alt}]({_url(node['uri'])})"

    def i_footnote_reference(self, node):
        return f"[^{node.astext()}]"

    i_citation_reference = i_footnote_reference


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    src = (
        open(sys.argv[1], encoding="utf-8").read()
        if len(sys.argv) > 1
        else sys.stdin.read()
    )
    sys.stdout.write(rst_to_md(src))
