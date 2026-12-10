# QuoteWall - Daily Quote Wallpaper

Static GitHub Pages site for QuoteWall, a daily quote wallpaper app for Windows.
The homepage, copyright, privacy, support, and license pages are available in the app's 40 languages.

## Preview

```powershell
python -m unittest
python build.py
python -m http.server --bind 127.0.0.1 --directory _site 8000
```

Open <http://127.0.0.1:8000/>. Edit `locales.json` for copy and translations.
The homepage previews all ten styles from the 0.0.1 Windows renderer in light,
dark, and both high-contrast modes. Previews show the English wallpaper with a
localized caption. High contrast hides the portraits, as it does in the app.
The five public-domain quotes and portraits are credited below the preview.
The preview switcher runs locally. The site uses no external fonts or analytics.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.