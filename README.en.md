<div align="center">

# secret-base

![Pages](https://img.shields.io/badge/Pages-Live-brightgreen?style=for-the-badge) ![Updated](https://img.shields.io/badge/Updated-2026--12--03-blue?style=for-the-badge) ![Stack](https://img.shields.io/badge/Static_HTML-Single_file-orange?style=for-the-badge) ![JS](https://img.shields.io/badge/JavaScript-Minimal-lightgrey?style=for-the-badge) ![Ads](https://img.shields.io/badge/Ads_Tracking-None-red?style=for-the-badge)

**1990s Japanese personal-homepage culture × public open-data analysis**

[Live site](https://s-toshio-lab.github.io/secret-base/) · [Dashboard](https://s-toshio-lab.github.io/secret-base/dashboard.html) · [Data](https://s-toshio-lab.github.io/secret-base/data.html)

</div>

> Figures and analyses on this site are personal estimates based on public open data. They are not the official views of any local government.

## Pages

<details>
<summary>Main pages (click to expand)</summary>

| Page | Description |
|---|---|
| index.html | Webmaster page (top) |
| dashboard.html | Iwata City open-data dashboard |
| data.html | Regional data hub (intro entry) |
| towns.html / themes.html | Town / theme analysis |
| links.html | Internal link collection |
| method.html / sources.html | Methods and sources |

</details>

<details>
<summary>Regional dashboards</summary>

| Page | Description |
|---|---|
| fukuroi.html / mori.html / kakegawa.html | Fukuroi City, Mori Town, Kakegawa City |
| xx17/ (iwata, fukuroi, kakegawa, kikugawa, kosai, mori, omaezaki, fujieda, shimada) | 17-theme page groups |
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
| teigen.html | A proposal to rebuild Japanese manufacturing — from a worker on the floor |
| hdbe.html | HDBE — a practical ethical model protecting human dignity |
| seisaku.html | How this site is made |
| spec-en.html / spec-zh-hant.html / SPEC.md | Spec overview (English / Traditional Chinese) |

</details>

## How this site is made

### Tech stack

- Static HTML (single-file pages) + embedded CSS. Basically no JavaScript, no external loads, no ads or tracking
- Exception: dashboard pages use Tailwind / Chart.js (CDN)
- Hosting: GitHub Pages

### Architecture

```mermaid
flowchart LR
  A["Source data<br/>open data"] --> B["AI: aggregate & generate HTML"]
  B --> C["Human: verify figures & approve"]
  C --> D["Publish to GitHub Pages"]
```

### Data sources

- Iwata City open data (LinkData)
- Iwata City official website https://www.city.iwata.shizuoka.jp/
- Fukuroi City official website (population Excel / shelter PDF)
- Mori Town official website (population PDF / shelter PDF)
- Kakegawa City official website (open data)
- National census (e-Stat, MIC) / PLATEAU 3D city models (MLIT, for vacant-house analysis)

### Formulas

- Aging rate = population aged 65+ ÷ total population × 100
- Total population / households = sum of 299 town-level records

### What the AI did, and where the human stopped it

- AI: data cleaning, aggregation support, HTML generation, link checks
- Human: final figure verification, pre-publish privacy checks, all merge decisions (the AI never publishes on its own)

Last updated: December 3, 2026
