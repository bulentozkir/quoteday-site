import json
import unittest
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin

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
