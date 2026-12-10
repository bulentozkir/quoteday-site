# QuoteWall - Daily Quote Wallpaper

[QuoteWall](https://bulentozkir.github.io/quoteday-site/) is a daily quote wallpaper app for Windows.
The homepage, copyright, privacy, support, and license pages are available in the app's 40 languages.
Every page links to the Microsoft Store listing in its header.

## Preview

```powershell
python -m unittest
python build.py
python -m http.server --bind 127.0.0.1 --directory _site 8000
```

Open <http://127.0.0.1:8000/>. Edit `locales.json` for copy and translations.
The homepage previews all ten styles from the 0.0.2 Windows release in light,
dark, and both high-contrast modes. Previews show English wallpapers with
localized captions. High contrast hides the portraits, as it does in the app.
The five public-domain quotes and portraits are credited below the preview.
Each 1280 px WebP has a 768 px `-768.webp` variant for smaller displays.
The preview switcher runs locally. The site uses no external fonts or analytics.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.
The build generates canonical URLs, language alternates, and a [sitemap](https://bulentozkir.github.io/quoteday-site/sitemap.xml)
for the pages and wallpaper previews. In Google Search Console, verify the site’s URL-prefix
property and submit `sitemap.xml`.