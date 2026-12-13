# QuoteWall - Daily Quote Wallpaper

[QuoteWall](https://bulentozkir.github.io/quoteday-site/) is a daily quote wallpaper app for Windows.
The homepage, copyright, privacy, support, and license pages are available in 50 languages.
Every page links to the Microsoft Store listing in its header.
The latest additions are Filipino (`fil`), Slovak (`sk`), Slovenian (`sl`),
Croatian (`hr`), Lithuanian (`lt`), Estonian (`et`), Latvian (`lv`),
Catalan (`ca`), Bulgarian (`bg`), and Punjabi (`pa`, Gurmukhi).

## App capabilities

The site describes the **0.0.8** Windows app and its **3,415** bundled quotes.
The settings overview covers all ten tabs with localized captions in all
50 languages. It includes bulk custom-quote entry, hidden quotes
and authors on Today, independent fonts for three display languages and author
bios, live layout editing, Hold changes, multiple monitors, favorites, contrast,
text sizing, schedules, an independent lock-screen picture, and JSON backups.
Rendered wallpapers stay for 1–720 days (default 2); downloaded author portraits
have a separate 1–3650-day retention setting (default 365).
Settings descriptions follow the app's settings and Help copy. Keep
`APP_VERSION` and the release and settings copy in `locales.json` aligned with
the app when publishing a new version.
Each of the ten settings cards includes a real app screenshot with a localized
caption. Select an image to open its full-size 1920 x 1080 screenshot.
The English screenshots use an isolated sample profile, not personal app data.
Locally hosted WebP images in `images/settings/` have lazy-loaded 960 px variants.

Quote wallpapers work offline. Optional app portraits and bios use Wikipedia,
Wikimedia, and Internet Archive; the localized privacy pages disclose these services.
Saving a custom quote uses Google Translate
online; each localized privacy page discloses the text sent and links to Google's
privacy policy. The website itself makes no translation or portrait API requests.

## Preview

```powershell
python -m unittest
python build.py
python -m http.server --bind 127.0.0.1 --directory _site 8000
```

Open <http://127.0.0.1:8000/>. Edit `locales.json` for copy and translations.
The homepage previews all ten wallpaper styles in light, dark, and both
high-contrast modes. The preview images were rendered with 0.0.2; the app version
shown in release copy and structured data is maintained separately as
`APP_VERSION` in `build.py`. Previews show English wallpapers with
localized captions. These older preview images do not reflect the current app's
high-contrast portrait support.
Five classic quotes also appear with author portraits and **three languages
visible at once**, even without JavaScript. English pages start with English,
Turkish, and Spanish; other pages keep their own language first. Three language
pickers let visitors choose from all 50 languages, including right-to-left text.
Selecting a language already in another slot swaps the slots, keeping three
distinct languages visible. These website controls demonstrate quote display;
they do not change the Windows app's settings.
Quote sources and portrait artists link to their
original credits. The locally hosted public-domain portraits in `images/authors/`
are cropped to 192 × 192 WebP images and lazy-loaded; all five total about 31 KB.
Examples that match the current app database use its refreshed translations.
Other classic excerpts retain their separate translations.
Each 1280 px WebP has a 768 px `-768.webp` variant for smaller displays.
The preview switcher runs locally. Responsive grids, wrapping language menus,
44 px primary touch targets, and a full-width Store link on phones support small
screens and tablets, including right-to-left languages. The site uses no external
fonts or analytics.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.
The build generates canonical URLs, language alternates, and a [sitemap](https://bulentozkir.github.io/quoteday-site/sitemap.xml)
for all 250 pages, wallpaper previews, settings screenshots, and author portraits. Every page includes
localized search descriptions, Open Graph and Twitter sharing metadata, and
permission for large search image previews. Homepages include `SoftwareApplication`
structured data with the current app version, visible settings capabilities,
localized support URL, and Store install link. No unverified prices or ratings
are generated; structured data does not guarantee a Google rich result.
In Google Search Console, verify the site’s URL-prefix
property and submit `sitemap.xml`.