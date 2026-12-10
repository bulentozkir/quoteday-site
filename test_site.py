import json
import unittest
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin
from xml.etree.ElementTree import parse

from build import ROOT, build


BASE = "https://example.test/quoteday-site/"
ROUTES = ("", "copyright/", "privacy/", "support/", "license/")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = defaultdict(list)
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags[tag].append(dict(attrs))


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
        self.assertEqual(len(list(self.output.rglob("index.html"))), 200)
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    current = url(locale, route)
                    page = Page(self.output / current.removeprefix(BASE) / "index.html")
                    direction = "rtl" if locale in {"ar", "fa", "he", "ur"} else "ltr"
                    self.assertEqual(page.tags["html"], [{"lang": locale, "dir": direction}])
                    translations = [a for a in page.tags["a"] if "hreflang" in a]
                    self.assertEqual(len(translations), 40)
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
                    links = [a["href"] for a in page.tags["a"] if "hreflang" not in a]
                    self.assertEqual(
                        [link for link in (urljoin(current, href) for href in links) if link.startswith(BASE)],
                        [url(locale, target) for target in ROUTES],
                    )
                    stylesheets = [link["href"] for link in page.tags["link"] if link["rel"] == "stylesheet"]
                    self.assertEqual([urljoin(current, link) for link in stylesheets], [BASE + "style.css"])

    def test_every_page_links_to_the_shared_store_listing(self):
        listing = "https://apps.microsoft.com/detail/9N9WD1ZC5W95?ocid=pdpshare&hl=en-US&gl=IN"
        for locale in self.locales:
            for route in ROUTES:
                with self.subTest(locale=locale, route=route):
                    page = Page(self.output / url(locale, route).removeprefix(BASE) / "index.html")
                    links = [a["href"] for a in page.tags["a"] if a.get("class") == "store-link"]
                    self.assertEqual(links, [listing])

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
        }
        sitemap = parse(self.output / "sitemap.xml")
        paths = sitemap.findall("s:url/s:loc", namespaces)
        self.assertCountEqual([path.text for path in paths], canonical_urls)

        image_pages = sitemap.findall("s:url[i:image]", namespaces)
        self.assertEqual([page.findtext("s:loc", namespaces=namespaces) for page in image_pages], [public])
        images = sitemap.findall("s:url/i:image/i:loc", namespaces)
        originals = [
            public + path.relative_to(self.output).as_posix()
            for path in (self.output / "wallpapers").glob("*/*.webp")
            if not path.stem.endswith("-768")
        ]
        self.assertEqual(len(originals), 40)
        self.assertCountEqual([image.text for image in images], originals)

    def test_every_homepage_has_all_preview_choices_and_local_assets(self):
        choices = {"light", "dark", "contrast-light", "contrast-dark"}
        labels = json.loads((ROOT / "preview-labels.json").read_text(encoding="utf-8"))
        for locale in self.locales:
            with self.subTest(locale=locale):
                current = url(locale, "")
                page = Page(self.output / current.removeprefix(BASE) / "index.html")
                themes = [option for option in page.tags["option"] if "data-quote" in option]
                modes = {option["value"] for option in page.tags["option"] if "data-quote" not in option}
                self.assertEqual(len(themes), 10)
                self.assertEqual(modes, choices)
                quotes = {option["data-quote"] for option in themes}
                self.assertEqual(len(quotes), 5)
                captions = [div for div in page.tags["div"] if "data-caption" in div]
                self.assertEqual({div["data-caption"] for div in captions}, quotes)
                self.assertEqual(sum("hidden" not in div for div in captions), 1)

                image, = page.tags["img"]
                self.assertEqual(image["alt"], f"{labels[locale][0]}: Editorial Serif ({labels[locale][4]})")
                self.assertEqual(
                    urljoin(current, image["src"]),
                    BASE + f'wallpapers/{themes[0]["value"]}/dark.webp',
                )
                candidates = [candidate.strip().split() for candidate in image["srcset"].split(",")]
                initial = BASE + f'wallpapers/{themes[0]["value"]}/dark'
                self.assertCountEqual(
                    [(urljoin(current, src), width) for src, width in candidates],
                    [(initial + "-768.webp", "768w"), (initial + ".webp", "1280w")],
                )
                script, = (script for script in page.tags["script"] if "src" in script)
                self.assertEqual(urljoin(current, script["src"]), BASE + "preview.js")
                for theme in themes:
                    for mode in choices:
                        folder = self.output / "wallpapers" / theme["value"]
                        small = (folder / f"{mode}-768.webp").stat().st_size
                        full = (folder / f"{mode}.webp").stat().st_size
                        self.assertTrue(0 < small < full, f'{theme["value"]}/{mode}: {small} vs {full} bytes')
