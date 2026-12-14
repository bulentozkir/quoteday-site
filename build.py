import json
import posixpath
from html import escape
from pathlib import Path
from shutil import copyfile, copytree
from xml.etree.ElementTree import Element, ElementTree, SubElement


ROOT = Path(__file__).resolve().parent
PAGES = {"home": 3, "copyright": 2, "privacy": 5, "support": 3, "license": 3}
RTL = {"ar", "fa", "he", "ur"}
APP = "QuoteWall"
APP_TITLE = "QuoteWall - Daily Quote Wallpaper"
APP_VERSION = "0.0.8"
SITE_URL = "https://bulentozkir.github.io/quoteday-site/"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE_SITEMAP_NS = "http://www.google.com/schemas/sitemap-image/1.1"
VIDEO_SITEMAP_NS = "http://www.google.com/schemas/sitemap-video/1.1"
APPEARANCES = ("light", "dark", "contrast-light", "contrast-dark")
DEFAULT_APPEARANCE = "contrast-dark"
EXAMPLE_LANGUAGES = ("en", "tr", "es")
STORE_URL = "https://apps.microsoft.com/detail/9n9wd1zc5w95"
TRAILER_VIDEO = "quotewall-trailer-price-free.mp4"
TRAILER_POSTER = "quotewall-trailer-price-free-poster.webp"
TRAILER_DURATION_SECONDS = 26
TRAILER_UPLOAD_DATE = "2026-12-13T19:53:12Z"
ISSUES = "https://github.com/bulentozkir/quoteday-site/issues/new"
CONTACT = (
    'Bulent Ozkir '
    '(<a href="mailto:bulentozkir@hotmail.com">bulentozkir@hotmail.com</a>)'
)
COPYRIGHT = f'<bdi dir="ltr">&copy; 2026 {CONTACT}</bdi>'
COPYRIGHT_TERMS = f"""<article class="legal" lang="en" dir="ltr" aria-labelledby="copyright-app-title">
      <h2 id="copyright-app-title">QuoteWall — Daily Quote Wallpaper</h2>
      <p>Copyright {COPYRIGHT}. All rights reserved.</p>

      <h3>1. License Grant</h3>
      <p>In addition to the Microsoft Store Standard Application License Terms,
        Bulent Ozkir grants you a non-exclusive, non-transferable, revocable license
        to install and use QuoteWall on compatible Windows devices associated with
        your Microsoft account for personal use. You may not redistribute, resell,
        sublicense, or commercially repackage the software or its bundled assets
        without prior written permission from the copyright holder, except as
        permitted by applicable law.</p>

      <h3>2. Third-Party Content &amp; Open-Source Attributions</h3>
      <ul>
        <li>Bundled Fonts: Inter, Noto font family, and Atkinson Hyperlegible Next
          are licensed under the SIL Open Font License (OFL) 1.1.</li>
        <li>Open-Source Libraries: Built with .NET, SkiaSharp, Topten.RichTextKit,
          and SQLitePCLRaw under their respective open-source licenses.</li>
        <li>Quotations &amp; Author Media: Quotations remain attributed to their
          respective authors and source works (with documented citations sourced
          via Wikiquote). Optional author biographies and portraits fetched on
          demand from Wikipedia, Wikimedia Commons, Wikidata, and Internet Archive
          remain subject to their respective licenses (such as Creative Commons
          Attribution-ShareAlike 4.0, CC0, or public domain); source and license
          links are available inside the app.</li>
      </ul>

      <h3>3. Privacy &amp; Optional Network Features</h3>
      <p>QuoteWall runs offline-first with no user account, no advertisements, and
        no telemetry. Network connections are made only when you enable optional
        author portrait/biography lookups or choose to translate your own custom
        quotes.</p>

      <h3>4. Disclaimer of Warranty &amp; Limitation of Liability</h3>
      <p>THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
        IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
        FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT. TO THE MAXIMUM
        EXTENT PERMITTED BY APPLICABLE LAW, IN NO EVENT SHALL BULENT OZKIR BE LIABLE
        FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR EXEMPLARY DAMAGES
        ARISING OUT OF OR IN CONNECTION WITH YOUR USE OF THE SOFTWARE.</p>

      <h3>5. Contact</h3>
      <p>For licensing, attribution, or support inquiries, contact: {CONTACT}.</p>
    </article>"""
POLICY_LINKS = {
    "app": f"<bdi>{APP}</bdi>",
    "wikimedia": '<a href="https://foundation.wikimedia.org/wiki/Policy:Privacy_policy">Wikimedia</a>',
    "archive": '<a href="https://archive.org/about/terms.php#privacy">Internet Archive</a>',
    "github": '<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Pages</a>',
    "google": '<a href="https://policies.google.com/privacy">Google Translate</a>',
    "ofl": '<a href="https://openfontlicense.org/">SIL Open Font License</a>',
}


def directory(locale, page):
    language = "" if locale == "en" else locale
    route = "" if page == "home" else page
    return posixpath.join(language, route).rstrip("/") or "."


def page_link(start, locale, page):
    return posixpath.relpath(directory(locale, page), start) + "/"


def page_url(locale, page):
    route = directory(locale, page)
    return SITE_URL if route == "." else f"{SITE_URL}{route}/"


def direction(locale):
    return "rtl" if locale in RTL else "ltr"


def app_trailer(current, label):
    assets = posixpath.relpath("media", current)
    return f"""<section class="trailer" aria-labelledby="trailer-title">
      <h2 id="trailer-title">{escape(label)}</h2>
      <video controls playsinline preload="none" lang="en"
        poster="{assets}/{TRAILER_POSTER}"
        width="1280" height="720" aria-labelledby="trailer-title">
        <source src="{assets}/{TRAILER_VIDEO}" type="video/mp4">
        <a class="trailer-download" href="{assets}/{TRAILER_VIDEO}">{APP} (MP4)</a>
      </video>
    </section>"""


def appearance_asset(appearance):
    return f"three-languages-{appearance}" if appearance.startswith("contrast-") else appearance


def wallpaper_preview(current, previews, labels, texts, contrast_languages):
    heading, theme_label, appearance_label, *mode_labels, credits_label = map(escape, labels)
    themes = previews["themes"]
    quotes = previews["quotes"]
    initial = next(iter(themes))
    initial_quote = themes[initial][1]
    assets = posixpath.relpath("wallpapers", current)
    script = posixpath.relpath("preview.js", current) + "?v=three-languages"
    wallpaper = f"{assets}/{initial}/{appearance_asset(DEFAULT_APPEARANCE)}"
    image_alt = f"{heading}: {escape(themes[initial][0])} ({mode_labels[APPEARANCES.index(DEFAULT_APPEARANCE)]})"
    if DEFAULT_APPEARANCE.startswith("contrast-"):
        image_alt += f" — {escape(contrast_languages)}"

    theme_options = "\n          ".join(
        f'<option value="{style}" data-quote="{quote}">{escape(label)}</option>'
        for style, (label, quote) in themes.items()
    )
    mode_options = []
    for mode, label in zip(APPEARANCES, mode_labels, strict=True):
        selected = " selected" if mode == DEFAULT_APPEARANCE else ""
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

    return f"""<section class="preview" aria-labelledby="preview-title" data-wallpapers="{assets}"
      data-contrast-languages="{escape(contrast_languages)}">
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
        <a id="wallpaper-fullsize" class="wallpaper-screenshot-link" href="{wallpaper}.webp">
          <img id="wallpaper-image" src="{wallpaper}.webp"
            srcset="{wallpaper}-768.webp 768w, {wallpaper}.webp 1280w"
            sizes="(min-width: 66rem) 64rem, calc(100vw - 2rem)"
            width="1280" height="720" alt="{image_alt}" fetchpriority="high">
        </a>
        <figcaption aria-live="polite">{"".join(captions)}</figcaption>
      </figure>
      <div class="examples" hidden>{"".join(examples)}</div>
      <details class="credits">
        <summary>{credits_label}</summary>
        <ul lang="en">{"".join(credits)}</ul>
      </details>
    </section>
    <script src="{script}" defer></script>"""


def settings_capabilities(current, text):
    heading, *items = map(escape, text)
    assets = posixpath.relpath("images/settings", current)
    capabilities = "\n        ".join(
        f"""<li><figure class="settings-card">
          <a class="settings-screenshot-link" href="{assets}/tab-{index:02}.webp"
            aria-labelledby="settings-caption-{index}">
            <img class="settings-screenshot" src="{assets}/tab-{index:02}-960.webp"
              srcset="{assets}/tab-{index:02}-960.webp 960w, {assets}/tab-{index:02}.webp 1920w"
              sizes="(min-width: 60rem) 31rem, calc(100vw - 2rem)"
              width="1920" height="1080" alt="" loading="lazy" decoding="async">
          </a>
          <figcaption id="settings-caption-{index}">{item}</figcaption>
        </figure></li>"""
        for index, item in enumerate(items, 1)
    )
    return f"""<section class="settings" aria-labelledby="settings-title">
      <h2 id="settings-title">{heading}</h2>
      <ul class="settings-grid" role="list">
        {capabilities}
      </ul>
    </section>"""


def famous_quotes(current, previews, locales, texts, locale):
    portraits = posixpath.relpath("images/authors", current)
    languages = [locale, *(code for code in EXAMPLE_LANGUAGES if code != locale)][:3]
    controls = []
    for slot, language in enumerate(languages):
        options = "\n            ".join(
            f'<option value="{code}" lang="{code}" dir="{direction(code)}"'
            f'{" selected" if code == language else ""}>{escape(copy["name"])}</option>'
            for code, copy in locales.items()
        )
        controls.append(f"""<label>{escape(locales[locale]["language"])} {slot + 1}
          <select data-quote-language-slot="{slot}">
            {options}
          </select>
        </label>""")
    cards = []
    for quote, info in previews["quotes"].items():
        author = escape(info["author"])
        translations = "\n            ".join(
            f'<div class="quote-translation" data-quote-language="{slot}">'
            f'<span class="quote-language" lang="{code}" dir="{direction(code)}">'
            f'{escape(locales[code]["name"])}</span>'
            f'<p lang="{code}" dir="{direction(code)}">{escape(texts[code][quote])}</p></div>'
            for slot, code in enumerate(languages)
        )
        cards.append(f"""<figure class="quote-card">
          <img class="author-portrait" src="{portraits}/{quote}.webp"
            width="192" height="192" alt="{author}" loading="lazy" decoding="async">
          <blockquote cite="{escape(info["source"])}" data-quote="{quote}">{translations}</blockquote>
          <figcaption>
            <bdi lang="en" class="quote-author">{author}</bdi>
            <cite lang="en"><a href="{escape(info["source"])}">{escape(info["work"])}</a></cite>
            <span lang="en"><a href="{escape(info["portrait"])}">{escape(info["artist"])}</a></span>
          </figcaption>
        </figure>""")
    translations = json.dumps({
        code: {"name": copy["name"], "dir": direction(code), "quotes": texts[code]}
        for code, copy in locales.items()
    }, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<section class="quotes" aria-labelledby="quotes-title">
      <h2 id="quotes-title">{escape(locales[locale]["quotes"])}</h2>
      <div class="quote-controls" hidden>{"".join(controls)}</div>
      <div class="quote-grid" aria-live="polite">{"".join(cards)}</div>
    </section>
    <script type="application/json" id="quote-translations">{translations}</script>"""


def page_body(text, page, home_content):
    if page == "home":
        intro = escape(text[0])
        return f"""<p class="intro">{intro}</p>
    {home_content}"""
    if page == "copyright":
        return COPYRIGHT_TERMS
    if page == "support":
        label, instructions = map(escape, text)
        return (
            f'<p>{instructions}</p>\n    <p><bdi dir="ltr">{CONTACT}</bdi></p>'
            f'\n    <p><a href="{ISSUES}">{label}</a></p>'
        )

    paragraphs = [f"<p>{escape(line).format_map(POLICY_LINKS)}</p>" for line in text]
    return "\n    ".join(paragraphs)


def trailer_metadata(copy):
    return {
        "@type": "VideoObject",
        "@id": f"{SITE_URL}#trailer",
        "name": copy["trailer"],
        "description": copy["home"][1],
        "thumbnailUrl": f"{SITE_URL}media/{TRAILER_POSTER}",
        "contentUrl": f"{SITE_URL}media/{TRAILER_VIDEO}",
        "uploadDate": TRAILER_UPLOAD_DATE,
        "duration": f"PT{TRAILER_DURATION_SECONDS}S",
        "inLanguage": "en",
    }


def search_metadata(canonical, locale, title, description, previews, home=None):
    theme = next(iter(previews["themes"]))
    image = f"{SITE_URL}wallpapers/{theme}/{appearance_asset(DEFAULT_APPEARANCE)}.webp"
    image_alt = escape(f"{APP_TITLE} - {previews['themes'][theme][0]}")
    structured_data = ""
    if home is not None:
        software = json.dumps({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "@id": f"{SITE_URL}#app",
            "name": APP_TITLE,
            "description": description,
            "url": canonical,
            "image": image,
            "screenshot": image,
            "inLanguage": locale,
            "operatingSystem": "Windows 10, Windows 11",
            "applicationCategory": "UtilitiesApplication",
            "softwareVersion": APP_VERSION,
            "installUrl": STORE_URL,
            "sameAs": STORE_URL,
            "softwareHelp": page_url(locale, "support"),
            "license": page_url(locale, "license"),
            "featureList": home["settings"][1:],
            "video": trailer_metadata(home),
        }, ensure_ascii=False).replace("<", "\\u003c")
        structured_data = f'\n  <script type="application/ld+json">{software}</script>'
    return f"""
  <meta property="og:image" content="{image}">
  <meta property="og:image:type" content="image/webp">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:image:alt" content="{image_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{image}">
  <meta name="twitter:image:alt" content="{image_alt}">{structured_data}"""


def render(locales, locale, page, home_content, previews):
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
    header_links = []
    for other in PAGES:
        if other == "home":
            continue
        selected = ' aria-current="page"' if other == page else ""
        href = page_link(current, locale, other)
        label = escape(copy[other][0])
        links.append(
            f'<li><a href="{href}"{selected}>{label}</a></li>'
        )
        if other in {"copyright", "privacy", "support"}:
            header_links.append(f'<a class="header-link" href="{href}"{selected}>{label}</a>')
    language_menu = "\n          ".join(languages)
    footer = "\n        ".join(links)
    toolbar = "\n      ".join(header_links)
    title = f"{APP} - {heading}" if page == "home" else f"{heading} · {APP}"
    description = body[1 if page == "support" else 0].replace("{app}", APP)
    canonical = page_url(locale, page)
    alternates = "\n  ".join(
        f'<link rel="alternate" hreflang="{code}" href="{page_url(code, page)}">'
        for code in locales
    )
    metadata = search_metadata(
        canonical, locale, title, description, previews,
        copy if page == "home" else None,
    )

    return f"""<!doctype html>
<html lang="{locale}" dir="{direction(locale)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <title>{escape(title)}</title>
  <link rel="canonical" href="{canonical}">
  {alternates}
  <link rel="alternate" hreflang="x-default" href="{page_url("en", page)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{APP}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">{metadata}
  <link rel="stylesheet" href="{posixpath.relpath("style.css", current)}">
</head>
<body>
  <header class="wrap site-header">
    <a class="brand" href="{page_link(current, locale, "home")}" dir="ltr">{APP}</a>
    <details class="language">
      <summary>{escape(copy["language"])}: <bdi>{escape(copy["name"])}</bdi></summary>
      <ul>
          {language_menu}
      </ul>
    </details>
    <div class="header-links">
      {toolbar}
    </div>
    <a class="store-link" href="{escape(STORE_URL)}">{escape(copy["store"])}</a>
  </header>
  <main class="wrap page-{page}">
    <h1>{escape(heading)}</h1>
    {page_body(body, page, home_content)}
  </main>
  <footer class="wrap site-footer">
    <nav>
      <ul>
        {footer}
      </ul>
    </nav>
    <p class="copyright">{COPYRIGHT}</p>
  </footer>
</body>
</html>
"""


def write_sitemap(output, locales, previews):
    sitemap = Element("urlset", {
        "xmlns": SITEMAP_NS,
        "xmlns:image": IMAGE_SITEMAP_NS,
        "xmlns:video": VIDEO_SITEMAP_NS,
    })
    for code in locales:
        for page in PAGES:
            entry = SubElement(sitemap, "url")
            SubElement(entry, "loc").text = page_url(code, page)
            if page == "home":
                trailer = trailer_metadata(locales[code])
                video = SubElement(entry, "video:video")
                for field, value in {
                    "thumbnail_loc": trailer["thumbnailUrl"],
                    "title": trailer["name"],
                    "description": trailer["description"],
                    "content_loc": trailer["contentUrl"],
                    "duration": str(TRAILER_DURATION_SECONDS),
                    "publication_date": trailer["uploadDate"],
                }.items():
                    SubElement(video, f"video:{field}").text = value
            if code == "en" and page == "home":
                for theme in previews["themes"]:
                    for appearance in APPEARANCES:
                        image = SubElement(entry, "image:image")
                        SubElement(image, "image:loc").text = (
                            f"{SITE_URL}wallpapers/{theme}/{appearance_asset(appearance)}.webp"
                        )
                for quote in previews["quotes"]:
                    image = SubElement(entry, "image:image")
                    SubElement(image, "image:loc").text = f"{SITE_URL}images/authors/{quote}.webp"
                for index in range(1, len(locales["en"]["settings"])):
                    image = SubElement(entry, "image:image")
                    SubElement(image, "image:loc").text = f"{SITE_URL}images/settings/tab-{index:02}.webp"
    ElementTree(sitemap).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def build(output):
    locales = json.loads((ROOT / "locales.json").read_text(encoding="utf-8"))
    previews = json.loads((ROOT / "previews.json").read_text(encoding="utf-8"))
    preview_labels = json.loads((ROOT / "preview-labels.json").read_text(encoding="utf-8"))
    preview_quotes = json.loads((ROOT / "preview-quotes.json").read_text(encoding="utf-8"))
    for code, copy in locales.items():
        for field in ("name", "language", "store", "quotes", "trailer"):
            if not isinstance(copy.get(field), str) or not copy[field].strip():
                raise ValueError(f"{code}: {field} must be non-empty text")
        for page, length in PAGES.items():
            text = copy.get(page)
            if not isinstance(text, list) or len(text) != length or any(
                not isinstance(line, str) or not line.strip() for line in text
            ):
                raise ValueError(f"{code}: {page} must have {length} non-empty strings")
        settings = copy.get("settings")
        if not isinstance(settings, list) or len(settings) != 11 or any(
            not isinstance(line, str) or not line.strip() for line in settings
        ):
            raise ValueError(f"{code}: settings must have 11 non-empty strings")

    if len(previews["quotes"]) != 5:
        raise ValueError("previews must have exactly five quotes")
    if set(preview_quotes) != set(locales):
        raise ValueError("quote translations must cover every site language")
    for code, texts in preview_quotes.items():
        if not isinstance(texts, dict) or set(texts) != set(previews["quotes"]) or any(
            not isinstance(text, str) or not text.strip() for text in texts.values()
        ):
            raise ValueError(f"{code}: quote translations must have five non-empty strings")

    contrast_languages = ", ".join(locales[code]["name"] for code in EXAMPLE_LANGUAGES)
    for code in locales:
        for page in PAGES:
            current = directory(code, page)
            target = output / current / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            home_content = ""
            if page == "home":
                home_content = "\n    ".join((
                    app_trailer(current, locales[code]["trailer"]),
                    wallpaper_preview(
                        current, previews, preview_labels[code], preview_quotes[code], contrast_languages,
                    ),
                    settings_capabilities(current, locales[code]["settings"]),
                    famous_quotes(current, previews, locales, preview_quotes, code),
                ))
            target.write_text(render(locales, code, page, home_content, previews), encoding="utf-8")
    write_sitemap(output, locales, previews)
    for asset in ("style.css", "preview.js"):
        copyfile(ROOT / asset, output / asset)
    copytree(ROOT / "wallpapers", output / "wallpapers", dirs_exist_ok=True)
    copytree(ROOT / "images", output / "images", dirs_exist_ok=True)
    copytree(ROOT / "media", output / "media", dirs_exist_ok=True)


if __name__ == "__main__":
    build(ROOT / "_site")
