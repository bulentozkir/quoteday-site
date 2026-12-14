import json
import unittest
from collections import defaultdict
from datetime import datetime
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin
from xml.etree.ElementTree import parse

from build import APP_VERSION, ROOT, build


BASE = "https://example.test/quoteday-site/"
ROUTES = ("", "copyright/", "privacy/", "support/", "license/")
NEW_LANGUAGES = ("fil", "sk", "sl", "hr", "lt", "et", "lv", "ca", "bg", "pa")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = defaultdict(list)
        self.text = []
        self.structured_data = []
        self.quote_texts = []
        self._json_ld = None
        self._quote = None
        self._quote_paragraph = None
        self.html = path.read_text(encoding="utf-8")
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.tags[tag].append(attributes)
        if tag == "script" and attributes.get("type") == "application/ld+json":
            self._json_ld = []
        if tag == "blockquote":
            self._quote = []
            self.quote_texts.append(self._quote)
        if tag == "p" and self._quote is not None:
            self._quote_paragraph = {"attributes": attributes, "text": ""}
            self._quote.append(self._quote_paragraph)

    def handle_data(self, data):
        self.text.append(data)
        if self._json_ld is not None:
            self._json_ld.append(data)
        if self._quote_paragraph is not None:
            self._quote_paragraph["text"] += data

    def handle_endtag(self, tag):
        if tag == "script" and self._json_ld is not None:
            self.structured_data.append(json.loads("".join(self._json_ld)))
            self._json_ld = None
        if tag == "p":
            self._quote_paragraph = None
        if tag == "blockquote":
            self._quote = None


def url(locale, route):
    prefix = "" if locale == "en" else f"{locale}/"
    return BASE + prefix + route


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.output = Path(temp.name)
        cls.locales = json.loads((ROOT / "locales.json").read_text(encoding="utf-8"))
        build(cls.output)

    def test_every_page_preserves_its_route_when_switching_language(self):
        self.assertEqual(len(self.locales), 50)
        self.assertTrue(set(NEW_LANGUAGES).issubset(self.locales))
        self.assertEqual(len(list(self.output.rglob("index.html"))), 250)
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    current = url(locale, route)
                    page = Page(self.output / current.removeprefix(BASE) / "index.html")
                    direction = "rtl" if locale in {"ar", "fa", "he", "ur"} else "ltr"
                    self.assertEqual(page.tags["html"], [{"lang": locale, "dir": direction}])
                    translations = [a for a in page.tags["a"] if "hreflang" in a]
                    self.assertEqual(len(translations), 50)
                    self.assertEqual(
                        {a["hreflang"]: urljoin(current, a["href"]) for a in translations},
                        {code: url(code, route) for code in self.locales},
                    )
                    self.assertEqual(
                        [a["hreflang"] for a in translations if a.get("aria-current") == "true"],
                        [locale],
                    )

    def test_local_navigation_and_styles_stay_under_the_pages_base_path(self):
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    current = url(locale, route)
                    page = Page(self.output / current.removeprefix(BASE) / "index.html")
                    links = [
                        a["href"] for a in page.tags["a"]
                        if "hreflang" not in a
                        and a.get("class") not in {
                            "settings-screenshot-link", "trailer-download", "header-link",
                            "wallpaper-screenshot-link",
                        }
                    ]
                    self.assertEqual(
                        [link for link in (urljoin(current, href) for href in links) if link.startswith(BASE)],
                        [url(locale, target) for target in ROUTES],
                    )
                    stylesheets = [link["href"] for link in page.tags["link"] if link["rel"] == "stylesheet"]
                    self.assertEqual([urljoin(current, link) for link in stylesheets], [BASE + "style.css"])

    def test_header_buttons_preserve_language_and_mark_the_current_page(self):
        routes = ("copyright/", "privacy/", "support/")
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    current = url(locale, route)
                    page = Page(self.output / current.removeprefix(BASE) / "index.html")
                    buttons = [a for a in page.tags["a"] if a.get("class") == "header-link"]
                    self.assertEqual(
                        [urljoin(current, button["href"]) for button in buttons],
                        [url(locale, target) for target in routes],
                    )
                    self.assertEqual(
                        [urljoin(current, button["href"]) for button in buttons if "aria-current" in button],
                        [current] if route in routes else [],
                    )
                    self.assertTrue(all(
                        button.get("aria-current") in {None, "page"} for button in buttons
                    ))

    def test_every_page_links_to_the_shared_store_listing(self):
        listing = "https://apps.microsoft.com/detail/9n9wd1zc5w95"
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    page = Page(self.output / url(locale, route).removeprefix(BASE) / "index.html")
                    links = [a["href"] for a in page.tags["a"] if a.get("class") == "store-link"]
                    self.assertEqual(links, [listing])

    def test_owner_copyright_and_email_appear_on_every_localized_page(self):
        notice = '<bdi dir="ltr">&copy; 2026 Bulent Ozkir '
        email = "mailto:bulentozkir@hotmail.com"
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    page = Page(self.output / url(locale, route).removeprefix(BASE) / "index.html")
                    expected = 2 if route == "copyright/" else 1
                    self.assertEqual(page.html.count(notice), expected)
                    self.assertEqual(
                        [a["href"] for a in page.tags["a"] if a["href"].startswith("mailto:")],
                        [email] * {"copyright/": 3, "support/": 2}.get(route, 1),
                    )
                    self.assertNotIn("&copy; 2026 QuoteWall", page.html)

    def test_support_offers_email_and_preserves_localized_github_reporting(self):
        for locale, copy in self.locales.items():
            with self.subTest(locale=locale):
                page = Page(self.output / url(locale, "support/").removeprefix(BASE) / "index.html")
                links = [a["href"] for a in page.tags["a"]]
                self.assertIn("mailto:bulentozkir@hotmail.com", links)
                self.assertIn("https://github.com/bulentozkir/quoteday-site/issues/new", links)
                expected = (
                    f'{copy["support"][2]} Bulent Ozkir (bulentozkir@hotmail.com) '
                    f'{copy["support"][1]}'
                )
                self.assertTrue(
                    " ".join(expected.split()) in " ".join("".join(page.text).split()),
                    f"{locale}: email contact or localized GitHub support missing",
                )

    def test_copyright_pages_preserve_the_supplied_english_legal_terms(self):
        expected = """QuoteWall — Daily Quote Wallpaper
Copyright © 2026 Bulent Ozkir (bulentozkir@hotmail.com). All rights reserved.

1. License Grant
In addition to the Microsoft Store Standard Application License Terms, Bulent Ozkir grants you a non-exclusive, non-transferable, revocable license to install and use QuoteWall on compatible Windows devices associated with your Microsoft account for personal use. You may not redistribute, resell, sublicense, or commercially repackage the software or its bundled assets without prior written permission from the copyright holder, except as permitted by applicable law.

2. Third-Party Content & Open-Source Attributions
Bundled Fonts: Inter, Noto font family, and Atkinson Hyperlegible Next are licensed under the SIL Open Font License (OFL) 1.1.
Open-Source Libraries: Built with .NET, SkiaSharp, Topten.RichTextKit, and SQLitePCLRaw under their respective open-source licenses.
Quotations & Author Media: Quotations remain attributed to their respective authors and source works (with documented citations sourced via Wikiquote). Optional author biographies and portraits fetched on demand from Wikipedia, Wikimedia Commons, Wikidata, and Internet Archive remain subject to their respective licenses (such as Creative Commons Attribution-ShareAlike 4.0, CC0, or public domain); source and license links are available inside the app.

3. Privacy & Optional Network Features
QuoteWall runs offline-first with no user account, no advertisements, and no telemetry. Network connections are made only when you enable optional author portrait/biography lookups or choose to translate your own custom quotes.

4. Disclaimer of Warranty & Limitation of Liability
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT. TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, IN NO EVENT SHALL BULENT OZKIR BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR EXEMPLARY DAMAGES ARISING OUT OF OR IN CONNECTION WITH YOUR USE OF THE SOFTWARE.

5. Contact
For licensing, attribution, or support inquiries, contact: Bulent Ozkir (bulentozkir@hotmail.com)."""
        expected = " ".join(expected.split())
        for locale in self.locales:
            with self.subTest(locale=locale):
                page = Page(self.output / url(locale, "copyright/").removeprefix(BASE) / "index.html")
                article, = page.tags["article"]
                self.assertEqual(article["lang"], "en")
                self.assertEqual(article["dir"], "ltr")
                self.assertEqual(len(page.tags["h3"]), 5)
                self.assertTrue(
                    expected in " ".join("".join(page.text).split()),
                    f"{locale}: supplied copyright terms changed or incomplete",
                )

    def test_trailer_is_localized_and_downloads_only_on_play_on_homepages(self):
        for locale, copy in self.locales.items():
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    current = url(locale, route)
                    page = Page(self.output / current.removeprefix(BASE) / "index.html")
                    if route:
                        self.assertEqual(page.tags["video"], [])
                        self.assertEqual(page.tags["source"], [])
                        continue

                    video, = page.tags["video"]
                    self.assertIn("controls", video)
                    self.assertIn("playsinline", video)
                    self.assertNotIn("autoplay", video)
                    self.assertNotIn("loop", video)
                    self.assertEqual(video["preload"], "none")
                    self.assertEqual(video["lang"], "en")
                    self.assertEqual((video["width"], video["height"]), ("1280", "720"))
                    self.assertTrue(
                        f'<h2 id="{video["aria-labelledby"]}">{escape(copy["trailer"])}</h2>' in page.html,
                        f"{locale}: localized trailer heading missing",
                    )
                    source, = page.tags["source"]
                    self.assertEqual(source["type"], "video/mp4")
                    self.assertEqual(
                        urljoin(current, source["src"]),
                        BASE + "media/quotewall-trailer-price-free.mp4",
                    )
                    self.assertEqual(
                        urljoin(current, video["poster"]),
                        BASE + "media/quotewall-trailer-price-free-poster.webp",
                    )
                    fallback, = (a for a in page.tags["a"] if a.get("class") == "trailer-download")
                    self.assertEqual(fallback["href"], source["src"])
                    for href in (source["src"], video["poster"]):
                        self.assertTrue((self.output / urljoin(current, href).removeprefix(BASE)).is_file())

                    software, = page.structured_data
                    trailer = software["video"]
                    self.assertEqual(trailer["@type"], "VideoObject")
                    self.assertEqual(trailer["name"], copy["trailer"])
                    self.assertEqual(trailer["description"], copy["home"][1])
                    self.assertLessEqual(len(trailer["name"]), 100)
                    self.assertLessEqual(len(trailer["description"]), 2048)
                    self.assertEqual(trailer["inLanguage"], video["lang"])
                    public = "https://bulentozkir.github.io/quoteday-site/"
                    for field, href in (
                        ("contentUrl", source["src"]), ("thumbnailUrl", video["poster"]),
                    ):
                        self.assertEqual(trailer[field], public + urljoin(current, href).removeprefix(BASE))
                    uploaded = datetime.fromisoformat(trailer["uploadDate"].replace("Z", "+00:00"))
                    self.assertIsNotNone(uploaded.utcoffset())

    def test_trailer_assets_stay_small_and_mp4_metadata_precedes_video_data(self):
        video = self.output / "media" / "quotewall-trailer-price-free.mp4"
        poster = self.output / "media" / "quotewall-trailer-price-free-poster.webp"
        self.assertTrue(0 < video.stat().st_size <= 1024 * 1024)
        self.assertTrue(0 < poster.stat().st_size <= 64 * 1024)
        self.assertFalse((self.output / "media" / "quotewall-trailer.mp4").exists())
        self.assertFalse((self.output / "media" / "quotewall-trailer-poster.webp").exists())
        for asset in (video, poster):
            self.assertEqual(asset.read_bytes(), (ROOT / "media" / asset.name).read_bytes())

        data = video.read_bytes()
        atoms = {}
        offset = 0
        while offset < len(data):
            size = int.from_bytes(data[offset:offset + 4], "big")
            self.assertGreaterEqual(size, 8)
            self.assertLessEqual(offset + size, len(data))
            atoms[data[offset + 4:offset + 8]] = offset
            offset += size
        self.assertLess(atoms[b"moov"], atoms[b"mdat"])

    def test_sitemap_and_search_links_cover_the_same_locale_routes(self):
        public = "https://bulentozkir.github.io/quoteday-site/"
        canonical_urls = []
        for route in ROUTES:
            alternate_urls = {locale: public + url(locale, route).removeprefix(BASE) for locale in self.locales}
            canonical_urls.extend(alternate_urls.values())
            for locale, canonical in alternate_urls.items():
                with self.subTest(locale=locale, route=route):
                    page = Page(self.output / canonical.removeprefix(public) / "index.html")
                    links = page.tags["link"]
                    self.assertEqual([link["href"] for link in links if link["rel"] == "canonical"], [canonical])
                    alternates = [(link["hreflang"], link["href"]) for link in links if link["rel"] == "alternate"]
                    self.assertCountEqual(alternates, [*alternate_urls.items(), ("x-default", alternate_urls["en"])])

        namespaces = {
            "s": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "i": "http://www.google.com/schemas/sitemap-image/1.1",
            "v": "http://www.google.com/schemas/sitemap-video/1.1",
        }
        sitemap = parse(self.output / "sitemap.xml")
        paths = sitemap.findall("s:url/s:loc", namespaces)
        self.assertCountEqual([path.text for path in paths], canonical_urls)

        video_pages = sitemap.findall("s:url[v:video]", namespaces)
        self.assertCountEqual(
            [page.findtext("s:loc", namespaces=namespaces) for page in video_pages],
            [public + url(locale, "").removeprefix(BASE) for locale in self.locales],
        )
        for entry in video_pages:
            location = entry.findtext("s:loc", namespaces=namespaces)
            with self.subTest(video_page=location):
                page = Page(self.output / location.removeprefix(public) / "index.html")
                software, = page.structured_data
                trailer = software["video"]
                video, = entry.findall("v:video", namespaces)
                for field, key in (
                    ("title", "name"), ("description", "description"),
                    ("thumbnail_loc", "thumbnailUrl"), ("content_loc", "contentUrl"),
                    ("publication_date", "uploadDate"),
                ):
                    self.assertEqual(video.findtext(f"v:{field}", namespaces=namespaces), trailer[key])
                duration = int(video.findtext("v:duration", namespaces=namespaces))
                self.assertGreater(duration, 0)
                self.assertEqual(trailer["duration"], f"PT{duration}S")

        image_pages = sitemap.findall("s:url[i:image]", namespaces)
        self.assertEqual([page.findtext("s:loc", namespaces=namespaces) for page in image_pages], [public])
        images = sitemap.findall("s:url/i:image/i:loc", namespaces)
        originals = [
            public + path.relative_to(self.output).as_posix()
            for path in (self.output / "wallpapers").glob("*/*.webp")
            if not path.stem.endswith("-768")
        ]
        self.assertEqual(len(originals), 40)
        portraits = [
            public + path.relative_to(self.output).as_posix()
            for path in (self.output / "images" / "authors").glob("*.webp")
        ]
        self.assertEqual(len(portraits), 5)
        settings = [
            public + f"images/settings/tab-{index:02}.webp"
            for index in range(1, 11)
        ]
        self.assertCountEqual([image.text for image in images], originals + portraits + settings)

    def test_search_and_social_metadata_match_each_localized_page(self):
        for locale, copy in self.locales.items():
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    page = Page(self.output / url(locale, route).removeprefix(BASE) / "index.html")
                    metadata = {
                        meta.get("name", meta.get("property")): meta["content"]
                        for meta in page.tags["meta"] if "content" in meta
                    }
                    self.assertEqual(
                        metadata["robots"],
                        "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1",
                    )
                    self.assertIn(f'<title>{escape(metadata["og:title"])}</title>', page.html)
                    self.assertEqual(metadata["twitter:card"], "summary_large_image")
                    self.assertEqual(metadata["twitter:title"], metadata["og:title"])
                    self.assertEqual(metadata["twitter:description"], metadata["description"])
                    self.assertEqual(metadata["og:description"], metadata["description"])
                    self.assertEqual(metadata["twitter:image"], metadata["og:image"])
                    self.assertEqual(metadata["twitter:image:alt"], metadata["og:image:alt"])
                    self.assertTrue(metadata["og:image:alt"].strip())
                    image = metadata["og:image"].removeprefix("https://bulentozkir.github.io/quoteday-site/")
                    self.assertTrue((self.output / image).is_file())
                    if route:
                        self.assertEqual(page.structured_data, [])
                    else:
                        software, = page.structured_data
                        self.assertEqual(
                            metadata["og:title"], f'QuoteWall - {copy["home"][0]}',
                        )
                        self.assertEqual(software["softwareVersion"], APP_VERSION)
                        self.assertNotIn(f"QuoteWall {APP_VERSION}:", "".join(page.text))
                        self.assertNotIn(copy["home"][2], "".join(page.text))
                        self.assertEqual(software["featureList"], copy["settings"][1:])
                        self.assertEqual(software["description"], metadata["description"])
                        self.assertEqual(software["url"], metadata["og:url"])
                        self.assertEqual(software["inLanguage"], locale)
                        self.assertEqual(software["softwareHelp"], metadata["og:url"] + "support/")
                        self.assertEqual(software["license"], metadata["og:url"] + "license/")
                        store, = (a["href"] for a in page.tags["a"] if a.get("class") == "store-link")
                        self.assertEqual(software["installUrl"], store)
                        self.assertEqual(software["sameAs"], store)

    def test_settings_and_five_credited_quote_portraits_are_static_and_localized(self):
        texts = json.loads((ROOT / "preview-quotes.json").read_text(encoding="utf-8"))
        previews = json.loads((ROOT / "previews.json").read_text(encoding="utf-8"))
        portrait_bytes = 0
        for locale, copy in self.locales.items():
            with self.subTest(locale=locale):
                current = url(locale, "")
                page = Page(self.output / current.removeprefix(BASE) / "index.html")
                self.assertEqual(len(page.tags["h1"]), 1)
                self.assertEqual(len(page.tags["blockquote"]), 5)
                self.assertEqual(
                    [figure["class"] for figure in page.tags["figure"]],
                    ["wallpaper", *["settings-card"] * 10, *["quote-card"] * 5],
                )
                for text in [*copy["settings"], copy["quotes"], *texts[locale].values()]:
                    self.assertIn(escape(text), page.html)
                self.assertTrue(all("hidden" not in tag for tag in page.tags["blockquote"]))
                portraits = [image for image in page.tags["img"] if image.get("class") == "author-portrait"]
                self.assertEqual(len(portraits), 5)
                for image, (quote, info) in zip(portraits, previews["quotes"].items(), strict=True):
                    self.assertEqual(image["alt"], info["author"])
                    self.assertEqual((image["width"], image["height"]), ("192", "192"))
                    self.assertEqual(image["loading"], "lazy")
                    self.assertEqual(image["decoding"], "async")
                    source = urljoin(current, image["src"])
                    self.assertEqual(source, BASE + f"images/authors/{quote}.webp")
                    asset = self.output / source.removeprefix(BASE)
                    self.assertTrue(asset.is_file())
                    if locale == "en":
                        portrait_bytes += asset.stat().st_size
                    links = [a["href"] for a in page.tags["a"]]
                    self.assertIn(info["source"], links)
                    self.assertIn(info["portrait"], links)
        self.assertLessEqual(portrait_bytes, 128 * 1024)

    def test_every_homepage_has_ten_accessible_responsive_settings_screenshots(self):
        for locale, copy in self.locales.items():
            with self.subTest(locale=locale):
                current = url(locale, "")
                page = Page(self.output / current.removeprefix(BASE) / "index.html")
                images = [
                    image for image in page.tags["img"]
                    if image.get("class") == "settings-screenshot"
                ]
                links = [
                    link for link in page.tags["a"]
                    if link.get("class") == "settings-screenshot-link"
                ]
                self.assertEqual(len(images), 10)
                self.assertEqual(len(links), 10)
                for index, (image, link) in enumerate(zip(images, links, strict=True), 1):
                    full = BASE + f"images/settings/tab-{index:02}.webp"
                    small = BASE + f"images/settings/tab-{index:02}-960.webp"
                    self.assertEqual(urljoin(current, link["href"]), full)
                    self.assertEqual(urljoin(current, image["src"]), small)
                    self.assertEqual((image["width"], image["height"]), ("1920", "1080"))
                    self.assertEqual(image["loading"], "lazy")
                    self.assertEqual(image["decoding"], "async")
                    self.assertEqual(image["alt"], "")
                    self.assertIn(
                        f'<figcaption id="{link["aria-labelledby"]}">'
                        f'{escape(copy["settings"][index])}</figcaption>',
                        page.html,
                    )
                    candidates = [
                        candidate.strip().split() for candidate in image["srcset"].split(",")
                    ]
                    self.assertCountEqual(
                        [(urljoin(current, src), width) for src, width in candidates],
                        [(small, "960w"), (full, "1920w")],
                    )
                    small_asset = self.output / small.removeprefix(BASE)
                    full_asset = self.output / full.removeprefix(BASE)
                    self.assertTrue(0 < small_asset.stat().st_size < full_asset.stat().st_size)

    def test_custom_quote_translation_privacy_is_disclosed_in_every_language(self):
        for locale, copy in self.locales.items():
            with self.subTest(locale=locale):
                page = Page(self.output / url(locale, "privacy/").removeprefix(BASE) / "index.html")
                self.assertIn('href="https://policies.google.com/privacy"', page.html)
                self.assertIn('href="https://archive.org/about/terms.php#privacy"', page.html)
                self.assertIn("49", page.html)
                self.assertNotIn("{google}", page.html)
                self.assertIn(escape(copy["privacy"][1]), page.html)

    def test_five_quotes_show_three_distinct_languages_without_javascript(self):
        texts = json.loads((ROOT / "preview-quotes.json").read_text(encoding="utf-8"))
        previews = json.loads((ROOT / "previews.json").read_text(encoding="utf-8"))
        for locale in self.locales:
            with self.subTest(locale=locale):
                page = Page(self.output / url(locale, "").removeprefix(BASE) / "index.html")
                languages = [locale, *(code for code in ("en", "tr", "es") if code != locale)][:3]
                self.assertEqual(len(page.quote_texts), 5)
                for paragraphs, quote in zip(page.quote_texts, previews["quotes"], strict=True):
                    self.assertEqual(len(paragraphs), 3)
                    self.assertEqual(
                        [paragraph["attributes"]["lang"] for paragraph in paragraphs], languages,
                    )
                    for paragraph, language in zip(paragraphs, languages, strict=True):
                        self.assertEqual(paragraph["text"], texts[language][quote])
                        expected_direction = "rtl" if language in {"ar", "fa", "he", "ur"} else "ltr"
                        self.assertEqual(paragraph["attributes"]["dir"], expected_direction)
                        self.assertNotIn("hidden", paragraph["attributes"])
                controls = [
                    select for select in page.tags["select"] if "data-quote-language-slot" in select
                ]
                self.assertEqual(len(controls), 3)
                options = [option for option in page.tags["option"] if "lang" in option]
                self.assertEqual(len(options), 3 * len(self.locales))
                self.assertEqual({option["value"] for option in options}, set(self.locales))
                self.assertEqual([option["value"] for option in options if "selected" in option], languages)

    def test_added_languages_have_localized_copy_and_preview_translations(self):
        labels = json.loads((ROOT / "preview-labels.json").read_text(encoding="utf-8"))
        texts = json.loads((ROOT / "preview-quotes.json").read_text(encoding="utf-8"))
        self.assertEqual(set(labels), set(self.locales))
        for locale in NEW_LANGUAGES:
            with self.subTest(locale=locale):
                self.assertTrue(locale in self.locales, f"{locale}: missing page translations")
                self.assertTrue(locale in labels, f"{locale}: missing preview labels")
                self.assertTrue(locale in texts, f"{locale}: missing quote translations")
                copy = self.locales[locale]
                for field in ("name", "language", "store", "quotes"):
                    self.assertNotEqual(copy[field], self.locales["en"][field])
                for field in ("settings", "home", "copyright", "privacy", "support", "license"):
                    self.assertEqual(len(copy[field]), len(self.locales["en"][field]))
                    for translated, english in zip(copy[field], self.locales["en"][field], strict=True):
                        self.assertNotEqual(translated, english)
                self.assertEqual(len(labels[locale]), 8)
                for translated, english in zip(labels[locale], labels["en"], strict=True):
                    self.assertNotEqual(translated, english)
                for quote, translated in texts[locale].items():
                    self.assertNotEqual(translated, texts["en"][quote])

    def test_settings_describe_separate_wallpaper_and_author_portrait_retention(self):
        for locale, copy in self.locales.items():
            with self.subTest(locale=locale):
                self.assertEqual(len(copy["settings"][1:]), 10)
                self.assertIn("3650", copy["settings"][9])
                self.assertIn("365", copy["settings"][9])
                self.assertIn("720", copy["settings"][9])
                self.assertIn("3,415", copy["home"][1])
                self.assertIn("50", copy["home"][1])
                self.assertIn("49", copy["settings"][2])

    def test_every_homepage_has_all_preview_choices_and_local_assets(self):
        choices = {"light", "dark", "contrast-light", "contrast-dark"}
        labels = json.loads((ROOT / "preview-labels.json").read_text(encoding="utf-8"))
        for locale in self.locales:
            with self.subTest(locale=locale):
                current = url(locale, "")
                page = Page(self.output / current.removeprefix(BASE) / "index.html")
                themes = [option for option in page.tags["option"] if "data-quote" in option]
                modes = {
                    option["value"] for option in page.tags["option"]
                    if "data-quote" not in option and "lang" not in option
                }
                self.assertEqual(len(themes), 10)
                self.assertEqual(modes, choices)
                quotes = {option["data-quote"] for option in themes}
                self.assertEqual(len(quotes), 5)
                captions = [div for div in page.tags["div"] if "data-caption" in div]
                self.assertEqual({div["data-caption"] for div in captions}, quotes)
                self.assertEqual(sum("hidden" not in div for div in captions), 1)

                image, = (image for image in page.tags["img"] if image.get("id") == "wallpaper-image")
                languages = ", ".join(self.locales[code]["name"] for code in ("en", "tr", "es"))
                self.assertEqual(
                    image["alt"],
                    f"{labels[locale][0]}: Editorial Serif ({labels[locale][6]}) — {languages}",
                )
                self.assertEqual(
                    urljoin(current, image["src"]),
                    BASE + f'wallpapers/{themes[0]["value"]}/three-languages-contrast-dark.webp',
                )
                candidates = [candidate.strip().split() for candidate in image["srcset"].split(",")]
                initial = BASE + f'wallpapers/{themes[0]["value"]}/three-languages-contrast-dark'
                self.assertCountEqual(
                    [(urljoin(current, src), width) for src, width in candidates],
                    [(initial + "-768.webp", "768w"), (initial + ".webp", "1280w")],
                )
                fullsize, = (a for a in page.tags["a"] if a.get("id") == "wallpaper-fullsize")
                self.assertEqual(fullsize["href"], image["src"])
                script, = (script for script in page.tags["script"] if "src" in script)
                self.assertEqual(urljoin(current, script["src"]), BASE + "preview.js?v=three-languages")
                for theme in themes:
                    for mode in choices:
                        folder = self.output / "wallpapers" / theme["value"]
                        asset = f"three-languages-{mode}" if mode.startswith("contrast-") else mode
                        small = (folder / f"{asset}-768.webp").stat().st_size
                        full = (folder / f"{asset}.webp").stat().st_size
                        self.assertTrue(0 < small < full, f'{theme["value"]}/{mode}: {small} vs {full} bytes')

    def test_high_contrast_examples_show_three_languages_and_stay_small(self):
        previews = json.loads((ROOT / "previews.json").read_text(encoding="utf-8"))
        names = ", ".join(self.locales[code]["name"] for code in ("en", "tr", "es"))
        for locale in self.locales:
            with self.subTest(locale=locale):
                page = Page(self.output / url(locale, "").removeprefix(BASE) / "index.html")
                section, = (tag for tag in page.tags["section"] if tag.get("class") == "preview")
                self.assertEqual(section["data-contrast-languages"], names)
                selected = [
                    option["value"] for option in page.tags["option"]
                    if "selected" in option and option["value"] in {"light", "dark", "contrast-light", "contrast-dark"}
                ]
                self.assertEqual(selected, ["contrast-dark"])
        for theme in previews["themes"]:
            for mode in ("contrast-light", "contrast-dark"):
                with self.subTest(theme=theme, mode=mode):
                    folder = self.output / "wallpapers" / theme
                    full = folder / f"three-languages-{mode}.webp"
                    small = folder / f"three-languages-{mode}-768.webp"
                    self.assertTrue(0 < small.stat().st_size < full.stat().st_size <= 96 * 1024)
                    self.assertLessEqual(small.stat().st_size, 64 * 1024)
                    self.assertFalse((folder / f"{mode}.webp").exists())
