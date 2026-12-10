# QuotePaper

Static GitHub Pages site for QuotePaper, a daily quote wallpaper app for Windows.
The homepage, copyright, privacy, support, and license pages are available in the app's 40 languages.

## Preview

```powershell
python -m unittest
python build.py
python -m http.server --bind 127.0.0.1 --directory _site 8000
```

Open <http://127.0.0.1:8000/>. Edit `locales.json` for copy and translations.
The site uses no runtime JavaScript, external fonts, or analytics.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.