# QuoteWall - Daily Quote Wallpaper

[QuoteWall](https://bulentozkir.github.io/quoteday-site/) is a daily quote wallpaper app for Windows.
The homepage, privacy, support, and license pages are available in 50 languages.
Copyright pages use localized headings and navigation with the owner's supplied
English legal terms, explicitly marked as English and left-to-right.
Every page links to the [Microsoft Store listing](https://apps.microsoft.com/detail/9n9wd1zc5w95)
in its header.
The header also has Copyright, Privacy, and Support buttons with localized labels
and routes; the current page is highlighted.
All page footers include the owner's copyright notice and email link.
The copyright pages include the same ownership notice, plus the license grant,
third-party attributions, optional network features, warranty disclaimer, and
contact information. Keep the supplied legal wording in `COPYRIGHT_TERMS` in
`build.py`; the localized copyright summaries remain in `locales.json` for search
descriptions.
Support pages offer an email link to the owner alongside GitHub issue reporting.
The email link opens the visitor's default mail app; the website itself sends no
email.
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
`APP_VERSION` and the homepage introduction and settings copy in `locales.json` aligned with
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
high-contrast modes. The light and dark preview images were rendered with 0.0.2; the app version
shown in structured data is maintained separately as
`APP_VERSION` in `build.py`. Light and dark previews show English wallpapers with
localized captions. Both high-contrast modes show English, Turkish, and Spanish
selected together, with author portraits, using the current app's renderer.
High-contrast dark is the initial preview; all ten styles have both high-contrast
variants. Select the screenshot to open its full-size image. The new
`three-languages-contrast-*` filenames and versioned preview script avoid cached
single-language previews.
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

## App trailer

Every localized homepage includes the English, 26-second app trailer above the
wallpaper previews. The native player has playback controls, inline mobile
playback, a small WebP poster, and `preload="none"`: it does not autoplay or
download the video before the visitor presses play.

Only the web-optimized assets in `media/` are published, not the original
1080p Store trailer from the app's `screenshots/` folder. The 720p, 24 fps MP4
uses H.264 Main / YUV 4:2:0 and 64 kbps AAC stereo audio. Capped video bitrate
(256 kbps, 256 kbit buffer) and fast-start MP4 metadata support slow connections.
The trailer is approximately 1.0 MB, down from 8.0 MB. The tests enforce a
1 MiB video budget, a 64 KiB poster budget, and metadata before video data.
Numeric price callouts are removed from the intro, feature banners, and closing
card. The poster uses the same price-free footage; the soundtrack is retained.
Price-free asset filenames prevent browsers from reusing older priced media.
Each homepage describes the trailer with `VideoObject` structured data, and the
sitemap includes its localized title, description, thumbnail, and video URL.
The metadata records the actual 26-second duration and first successful
publication on December 13, 2026. When replacing the trailer, keep its filenames,
duration, and publication date in `build.py` aligned with the published asset.

To regenerate, first render the app's price-free master, then encode the web
assets. Run these commands from this repository with the app renderer's Python
dependencies and FFmpeg installed, adjusting the app repository path if needed:

```powershell
python "..\quoteday\tools\generate_store_trailer.py"
ffmpeg -i "..\quoteday\screenshots\QuoteWall-Store-Trailer.mp4" -map 0:v:0 -map 0:a:0 -vf "scale=1280:-2:flags=lanczos,fps=24" -c:v libx264 -threads 2 -preset slow -crf 29 -maxrate 256k -bufsize 256k -pix_fmt yuv420p -profile:v main -level:v 3.1 -g 48 -c:a aac -b:a 64k -ar 44100 -movflags +faststart -map_metadata -1 "media\quotewall-trailer-price-free.mp4"
ffmpeg -ss 2 -i "..\quoteday\screenshots\QuoteWall-Store-Trailer.mp4" -frames:v 1 -vf "scale=1280:-2:flags=lanczos" -c:v libwebp -quality 72 -compression_level 6 -an "media\quotewall-trailer-price-free-poster.webp"
```

Translate the `trailer` heading in `locales.json` when adding a site language.

## Publish

GitHub Pages uses **GitHub Actions** as its source. The workflow builds and publishes the site on pushes to `main`.
The build generates canonical URLs, language alternates, and a [sitemap](https://bulentozkir.github.io/quoteday-site/sitemap.xml)
for all 250 pages, wallpaper previews, settings screenshots, author portraits, and
the trailer on all 50 homepages. Every page includes
localized search descriptions, Open Graph and Twitter sharing metadata, and
robots metadata permitting large images and unrestricted text and video preview
lengths. Homepage search and social titles reuse the localized Windows heading
without appending duplicate platform keywords.
Homepages include `SoftwareApplication`
structured data with the current app version, visible settings capabilities,
localized support and license URLs, trailer metadata, and the canonical Store
listing as both the install link and application identity (`sameAs`). No unverified prices or ratings
are generated; structured data does not guarantee a Google rich result.
Verify the site's URL-prefix property in Google Search Console and Bing Webmaster
Tools, then submit <https://bulentozkir.github.io/quoteday-site/sitemap.xml>.
Search engines control crawling, indexing, and rich-result eligibility; publishing
metadata does not guarantee inclusion or rankings.
For this GitHub Pages project site, any `robots.txt` policy must be hosted at
`https://bulentozkir.github.io/robots.txt`, not under `/quoteday-site/`.