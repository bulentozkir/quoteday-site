import json
import posixpath
from html import escape
from pathlib import Path
from shutil import copyfile, copytree


ROOT = Path(__file__).resolve().parent
PAGES = {"home": 3, "copyright": 2, "privacy": 4, "support": 3, "license": 3}
RTL = {"ar", "fa", "he", "ur"}
APP = "QuoteWall"
APP_TITLE = "QuoteWall - Daily Quote Wallpaper"
APPEARANCES = ("light", "dark", "contrast-light", "contrast-dark")
STORE_URL = "https://apps.microsoft.com/detail/9N9WD1ZC5W95?ocid=pdpshare&hl=en-US&gl=IN"
ISSUES = "https://github.com/bulentozkir/quoteday-site/issues/new"
POLICY_LINKS = {
    "app": f"<bdi>{APP}</bdi>",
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


def wallpaper_preview(current, previews, labels, texts):
    heading, theme_label, appearance_label, *mode_labels, credits_label = map(escape, labels)
    themes = previews["themes"]
    quotes = previews["quotes"]
    initial = next(iter(themes))
    initial_quote = themes[initial][1]
    assets = posixpath.relpath("wallpapers", current)
    script = posixpath.relpath("preview.js", current)

    theme_options = "\n          ".join(
        f'<option value="{style}" data-quote="{quote}">{escape(label)}</option>'
        for style, (label, quote) in themes.items()
    )
    mode_options = []
    for mode, label in zip(APPEARANCES, mode_labels, strict=True):
        selected = " selected" if mode == "dark" else ""
        mode_options.append(f'<option value="{mode}"{selected}>{label}</option>')
    modes = "\n          ".join(mode_options)

    captions = []
    examples = []
    credits = []
    for quote, info in quotes.items():
        author = escape(info["author"])
        hidden = "" if quote == initial_quote else " hidden"
        captions.append(
            f'<div data-caption="{quote}"{hidden}><q>{escape(texts[quote])}</q>'
            f' <span><bdi lang="en">{author}</bdi></span></div>'
        )
        preset = next(style for style, (_, sample) in themes.items() if sample == quote)
        examples.append(
            f'<button type="button" data-sample="{quote}" data-theme="{preset}" lang="en" dir="ltr" '
            f'aria-pressed="{str(quote == initial_quote).lower()}">{author}</button>'
        )
        credits.append(
            f'<li>{author}: <a href="{escape(info["source"])}">{escape(info["work"])}</a>'
            f' · <a href="{escape(info["portrait"])}">{escape(info["artist"])}</a></li>'
        )

    return f"""<section class="preview" aria-labelledby="preview-title" data-wallpapers="{assets}">
      <h2 id="preview-title">{heading}</h2>
      <div class="preview-controls" hidden>
        <label>{theme_label}
          <select id="wallpaper-theme" dir="ltr" lang="en">
          {theme_options}
          </select>
        </label>
        <label>{appearance_label}
          <select id="wallpaper-appearance">
          {modes}
          </select>
        </label>
      </div>
      <figure class="wallpaper">
        <img id="wallpaper-image" src="{assets}/{initial}/dark.webp" width="1280" height="720" alt="">
        <figcaption aria-live="polite">{"".join(captions)}</figcaption>
      </figure>
      <div class="examples" hidden>{"".join(examples)}</div>
      <details class="credits">
        <summary>{credits_label}</summary>
        <ul lang="en">{"".join(credits)}</ul>
      </details>
    </section>
    <script src="{script}" defer></script>"""


def page_body(text, page, preview, version):
    if page == "home":
        intro, changes = map(escape, text)
        return f"""<p class="intro">{intro}</p>
    <p class="release"><bdi>{APP} {escape(version)}</bdi>: {changes}</p>
    {preview}"""
    if page == "support":
        label, instructions = map(escape, text)
        return f'<p>{instructions}</p>\n    <p><a href="{ISSUES}">{label}</a></p>'

    paragraphs = [f'<p><bdi>&copy; 2026 {APP}</bdi></p>'] if page == "copyright" else []
    paragraphs.extend(f"<p>{escape(line).format_map(POLICY_LINKS)}</p>" for line in text)
    return "\n    ".join(paragraphs)


def render(locales, locale, page, preview, version):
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
    title = APP_TITLE if page == "home" and locale == "en" else f"{heading} · {APP}"

    return f"""<!doctype html>
<html lang="{locale}" dir="{direction(locale)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(copy["home"][1])}">
  <title>{escape(title)}</title>
  <link rel="stylesheet" href="{posixpath.relpath("style.css", current)}">
</head>
<body>
  <header class="wrap site-header">
    <a class="brand" href="{page_link(current, locale, "home")}" dir="ltr">{APP}</a>
    <div class="header-actions">
      <a class="store-link" href="{escape(STORE_URL)}">{escape(copy["store"])}</a>
      <details class="language">
        <summary>{escape(copy["language"])}: <bdi>{escape(copy["name"])}</bdi></summary>
        <ul>
          {language_menu}
        </ul>
      </details>
    </div>
  </header>
  <main class="wrap page-{page}">
    <h1>{escape(heading)}</h1>
    {page_body(body, page, preview, version)}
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
    previews = json.loads((ROOT / "previews.json").read_text(encoding="utf-8"))
    preview_labels = json.loads((ROOT / "preview-labels.json").read_text(encoding="utf-8"))
    preview_quotes = json.loads((ROOT / "preview-quotes.json").read_text(encoding="utf-8"))
    for code, copy in locales.items():
        for field in ("name", "language", "store"):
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
            current = directory(code, page)
            target = output / current / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            preview = wallpaper_preview(current, previews, preview_labels[code], preview_quotes[code]) if page == "home" else ""
            target.write_text(render(locales, code, page, preview, previews["version"]), encoding="utf-8")
    for asset in ("style.css", "preview.js"):
        copyfile(ROOT / asset, output / asset)
    copytree(ROOT / "wallpapers", output / "wallpapers", dirs_exist_ok=True)


if __name__ == "__main__":
    build(ROOT / "_site")
