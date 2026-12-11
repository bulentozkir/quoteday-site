# QuoteWall - Daily Quote Wallpaper

[QuoteWall](https://bulentozkir.github.io/quoteday-site/) is a daily quote wallpaper app for Windows.
The homepage, copyright, privacy, support, and license pages are available in the app's 40 languages.
Every page links to the Microsoft Store listing in its header.

## App capabilities

The site describes the **0.0.5** Windows app, including ten color-coded settings
tabs, settings search, Help in 40 languages, independent fonts for three display
languages and author bios, and automatic custom-quote translation into the other
39 languages. The localized settings overview also covers live layout editing,
Hold changes, multiple monitors, favorites, portraits, contrast, text sizing,
refresh and quiet hours, image retention, and JSON backups.
Settings descriptions reuse the app's 40-language Help translations. Keep
`APP_VERSION` and the release and settings copy in `locales.json` aligned with
the app when publishing a new version.

Quote wallpapers work offline. Saving a custom quote uses Google Translate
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
localized captions. High contrast hides the portraits, as it does in the app.
Five classic quotes also appear as static, localized cards with author portraits,
readable without JavaScript. Quote sources and portrait artists link to their
original credits. The locally hosted public-domain portraits in `images/authors/`
are cropped to 192 × 192 WebP images and lazy-loaded; all five total about 31 KB.
The three matching quotes use the app's refreshed translation corpus; the Austen
and Douglass excerpts retain separate translations because they are not in the
current app database.
Each 1280 px WebP has a 768 px `-768.webp` variant for smaller displays.
The preview switcher runs locally. Responsive grids, wrapping language menus,
44 px primary touch targets, and a full-width Store link on phones support small
screens and tablets, including right-to-left languages. The site uses no external
fonts or analytics.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.
The build generates canonical URLs, language alternates, and a [sitemap](https://bulentozkir.github.io/quoteday-site/sitemap.xml)
for all 200 pages, wallpaper previews, and author portraits. Every page includes
localized search descriptions, Open Graph and Twitter sharing metadata, and
permission for large search image previews. Homepages include `SoftwareApplication`
structured data with the current app version, visible settings capabilities,
localized support URL, and Store install link. No unverified prices or ratings
are generated; structured data does not guarantee a Google rich result.
In Google Search Console, verify the site’s URL-prefix
property and submit `sitemap.xml`.