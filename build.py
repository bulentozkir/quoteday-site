import json
import posixpath
from html import escape
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parent
PAGES = {"home": 3, "copyright": 2, "privacy": 4, "support": 3, "license": 3}
RTL = {"ar", "fa", "he", "ur"}
ISSUES = "https://github.com/bulentozkir/quoteday-site/issues/new"
POLICY_LINKS = {
    "wikimedia": '<a href="https://foundation.wikimedia.org/wiki/Policy:Privacy_policy">Wikimedia</a>',
    "github": '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Pages</a>',
    "ofl": '<a href="https://openfontlicense.org/">SIL Open Font License</a>',
}


def directory(locale, page):
    language = "" if locale == "en" else locale
    route = "" if page == "home" else page
    return posixpath.join(language, route).rstrip("/") or "."


def page_link(start, locale, page):
    return posixpath.relpath(directory(locale, page), start) + "/"


def direction(locale):
    return "rtl" if locale in RTL else "ltr"


def page_body(text, page):
    if page == "home":
        intro, sample = map(escape, text)
        return f"""<p class="intro">{intro}</p>
    <figure class="wallpaper"><p>{sample}</p></figure>"""
    if page == "support":
        label, instructions = map(escape, text)
        return f'<p>{instructions}</p>\n    <p><a href="{ISSUES}">{label}</a></p>'

    paragraphs = ['<p><bdi>&copy; 2026 QuotePaper</bdi></p>'] if page == "copyright" else []
    paragraphs.extend(f"<p>{escape(line).format_map(POLICY_LINKS)}</p>" for line in text)
    return "\n    ".join(paragraphs)


def render(locales, locale, page):
    copy = locales[locale]
    heading, *body = copy[page]
    current = directory(locale, page)
    languages = []
    for code, translation in locales.items():
        selected = ' aria-current="true"' if code == locale else ""
        languages.append(
            f'<li><a href="{page_link(current, code, page)}" lang="{code}" '
            f'hreflang="{code}" dir="{direction(code)}"{selected}>{escape(translation["name"])}</a></li>'
        )
    links = []
    for other in PAGES:
        if other == "home":
            continue
        selected = ' aria-current="page"' if other == page else ""
        links.append(
            f'<li><a href="{page_link(current, locale, other)}"{selected}>{escape(copy[other][0])}</a></li>'
        )
    language_menu = "\n          ".join(languages)
    footer = "\n        ".join(links)

    return f"""<!doctype html>
<html lang="{locale}" dir="{direction(locale)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(copy["home"][1])}">
  <title>{escape(heading)} · QuotePaper</title>
  <link rel="stylesheet" href="{posixpath.relpath("style.css", current)}">
</head>
<body>
  <header class="wrap site-header">
    <a class="brand" href="{page_link(current, locale, "home")}" dir="ltr">QuotePaper</a>
    <details class="language">
      <summary>{escape(copy["language"])}: <bdi>{escape(copy["name"])}</bdi></summary>
      <ul>
          {language_menu}
      </ul>
    </details>
  </header>
  <main class="wrap page-{page}">
    <h1>{escape(heading)}</h1>
    {page_body(body, page)}
  </main>
  <footer class="wrap site-footer">
    <nav>
      <ul>
        {footer}
      </ul>
    </nav>
  </footer>
</body>
</html>
"""


def build(output):
    locales = json.loads((ROOT / "locales.json").read_text(encoding="utf-8"))
    for code, copy in locales.items():
        for field in ("name", "language"):
            if not isinstance(copy.get(field), str) or not copy[field].strip():
                raise ValueError(f"{code}: {field} must be non-empty text")
        for page, length in PAGES.items():
            text = copy.get(page)
            if not isinstance(text, list) or len(text) != length or any(
                not isinstance(line, str) or not line.strip() for line in text
            ):
                raise ValueError(f"{code}: {page} must have {length} non-empty strings")

    for code in locales:
        for page in PAGES:
            target = output / directory(code, page) / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(render(locales, code, page), encoding="utf-8")
    copyfile(ROOT / "style.css", output / "style.css")


if __name__ == "__main__":
    build(ROOT / "_site")
