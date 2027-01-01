<div align="center">

# secret-base

![Pages](https://img.shields.io/badge/Pages-Live-brightgreen?style=for-the-badge) ![Updated](https://img.shields.io/badge/Updated-2027--01--01-blue?style=for-the-badge) ![Stack](https://img.shields.io/badge/Static_HTML-GitHub_Pages-orange?style=for-the-badge) ![JS](https://img.shields.io/badge/JavaScript-None_in_principle%2C_with_exceptions-lightgrey?style=for-the-badge) ![Ads](https://img.shields.io/badge/Ads_Tracking-None-red?style=for-the-badge)

**1990s Japanese personal-homepage culture × public open-data analysis**

[Live site](https://s-toshio-lab.github.io/secret-base/) · [Towns](https://s-toshio-lab.github.io/secret-base/towns.html) · [Site search](https://s-toshio-lab.github.io/secret-base/search.html) · [How the 17 themes are made](theme17-method/) · [Scripts](scripts/) · [Data](https://s-toshio-lab.github.io/secret-base/data.html)

[日本語](README.md) · [繁體中文](README.zh-Hant.md)

</div>

A personal experiment combining a webmaster page in the style of 1990s Japanese personal homepages with analyses of public open data, mainly for western Shizuoka Prefecture.

> Figures and analyses on this site are personal estimates based on public open data. They are not the official views of any local government.

13 municipalities in total (17-theme page groups for 12, plus a life map for Shimada), 5 analyses, and a site-search index of 421 pages (as of January 1, 2027). The towns entry covers 9 municipalities in western Shizuoka; Tsukuba, Chichibu, Numazu, and Hamamatsu have separate entries. This is a personal technical experiment, not an official site. Last updated: January 1, 2027.

Contact is via [GitHub Issues](https://github.com/s-toshio-lab/secret-base/issues) only. No email or social-media contact is listed.

For full details, see the [Japanese README](README.md). This English version follows its counts, dates, and page list.

## Start here

- Town data: pick a municipality from [Towns](https://s-toshio-lab.github.io/secret-base/towns.html) (the 17-theme groups for Tsukuba, Chichibu, Numazu, and Hamamatsu are reachable from there too)
- Search by words: [Site search](https://s-toshio-lab.github.io/secret-base/search.html) (titles and headings of 421 pages; body text is not indexed)
- Hot springs: [Shizuoka: 9 selected hot springs map](shizuoka-onsen/), [Shizuoka: 40 hot springs map](shizuoka-onsen-40/), [40 hot springs, watercolor list](shizuoka-onsen-list/)
- How it is made: [How the 17 themes are made](theme17-method/) (workflow and scripts), [Vacant-house / regional-stock quality gate](akiya-method/), [Scripts](scripts/) (link checks, hot-spring data verification and conversion)

## What this site does and does not do

Does:
- Publish figures from public data, with their source and date
- Mark items that could not be obtained as "not obtained," with the reason

Does not:
- Invent figures. Numbers that are not in the source material are not written
- Include personal information: no names, addresses, phone numbers, email addresses, keys, tokens, or local paths

## Pages

<details>
<summary>Main pages (click to expand)</summary>

| Page | Description |
|---|---|
| index.html | Webmaster page (top) |
| dashboard.html | Iwata City open-data dashboard |
| data.html | Regional data hub (intro entry) |
| towns.html | Towns entry (pick a municipality) |
| tsukuba17/ · chichibu17/ · numazu17/ · hamamatsu17/ | 17-theme groups for Tsukuba, Chichibu, Numazu, and Hamamatsu (live) |
| hamamatsu-livable/ | Hamamatsu life-access map (500 m mesh; distance to shopping, medical care, bus stops, and parks) |
| shizuoka-onsen/ | Shizuoka: 9 selected hot springs map |
| shizuoka-onsen-40/ | Shizuoka: 40 hot springs map (10 each in the west, center, east, and Izu) |
| shizuoka-onsen-list/ | 40 Shizuoka hot-spring areas and day-use baths, watercolor list |
| search.html | Site search (index of 421 pages, as of January 1, 2027) |
| theme17-method/ | How the 17 themes are made (workflow and scripts) |
| akiya-method/ | Vacant-house / regional-stock quality gate (scripts actually used) |
| scripts/ | Link checks, hot-spring data verification, and other scripts |
| links.html | Internal link collection |
| method.html / sources.html | Methods and sources |

</details>

<details>
<summary>Regional dashboards</summary>

| Page | Description |
|---|---|
| fukuroi.html / mori.html / kakegawa.html | Fukuroi City, Mori Town, Kakegawa City |
| xx17/ (iwata, fukuroi, kakegawa, kikugawa, kosai, mori, omaezaki, fujieda, shimada) | 17-theme page groups (Shimada has a life map only) |
| elderly-map.html | Elderly-population map analysis |
| lab/ | Climate and public-facility access analysis |
| akiya/ | Vacant-house and housing-stock analysis (8 screens) |

</details>

<details>
<summary>Essays and tools</summary>

| Page | Description |
|---|---|
| kanji-ai*.html | Kanji AI series |
| showcase.html | Web Tech Showcase 2026 (tech demos) |
| qc-tool.html | QC Analysis Tool v2 |
| hdbe.html | HDBE — a practical ethical model protecting human dignity |
| seisaku.html | How this site is made |
| spec-en.html / spec-zh-hant.html / SPEC.md | Spec overview (English / Traditional Chinese) |

</details>

## How this site is made

### Tech stack and exceptions

The baseline is static HTML with embedded CSS: no JavaScript, no external loads, no ads, and no tracking. Not every page meets that baseline. The exceptions confirmed in the actual files are listed in full in the [Japanese README](README.md); in short:

- Dashboard pages (dashboard.html / fukuroi.html / mori.html / kakegawa.html): Tailwind CSS and Chart.js via CDN, Google Fonts, JavaScript
- 17-theme groups (xx17/): bundled Leaflet, Chart.js, site.js, and style.css, plus JavaScript; some map pages load OpenStreetMap tiles
- Site search (search.html), towns entry (towns.html), and top page (index.html): in-page JavaScript (the search index is embedded in search.html); no external loads
- Hot-spring maps (shizuoka-onsen/ and shizuoka-onsen-40/): Tailwind CSS and Leaflet via CDN, OpenStreetMap tiles, JavaScript (the 9-spring map also uses Google Fonts; the 40-spring map's data is bundled JSON plus an embedded snapshot)
- Watercolor list (shizuoka-onsen-list/): a single file of about 1.25 MB
- Hamamatsu life-access map (hamamatsu-livable/): separate CSS, JavaScript, and data files; custom JavaScript and OpenStreetMap tiles
- Badges in this README: images loaded from shields.io

Hosting is GitHub Pages. There are no ads and no access analytics.

### Architecture

```mermaid
flowchart LR
  A["Source data<br/>open data"] --> B["AI: aggregate & generate HTML"]
  B --> C["Human: verify figures & approve"]
  C --> D["Publish to GitHub Pages"]
```

### Data sources

Sources and dates are also written on each page. The full table, including which items still need a consolidated check date, is in the [Japanese README](README.md). Main sources include official municipal websites and statistics, Shizuoka Prefecture open data, e-Stat and the national census, National Land Numerical Information, PLATEAU 3D city models, and, for the hot-spring pages, official pages of facilities, municipalities, and tourism associations. Map backgrounds are © OpenStreetMap contributors.

Opening hours, regular holidays, and closures change. Before visiting a hot spring, always check the facility's official website. The 40-hot-spring data was checked on January 1, 2027.

### Formulas

- Aging rate = population aged 65+ ÷ total population × 100
- Total population / households = sum of 299 town-level records

### What the AI did, and where the human stopped it

- AI: data cleaning, aggregation support, HTML generation, link checks
- Human: final figure verification, pre-publish privacy checks, all merge decisions (the AI never publishes on its own)

## Updating

When a page is added or changed: write its source, date, and coverage on the page itself; decide which entries link to it; rebuild the site-search index with [theme17-method/scripts/build_search_index.py](theme17-method/scripts/build_search_index.py) and align the counts and dates in search.html and the READMEs; scan for personal information, keys, tokens, passwords, and local paths with [theme17-method/scripts/check_publish.py](theme17-method/scripts/check_publish.py) and stop if anything looks suspicious; check links with [scripts/check_links.py](scripts/check_links.py) (and hot-spring data with [scripts/onsen_data.py](scripts/onsen_data.py) when it changes); after publishing, open the live pages and verify links in both directions. See the [Japanese README](README.md) for the full procedure.

Last updated: January 1, 2027

---

MIT License © 2026 s-toshio-lab
