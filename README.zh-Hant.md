<div align="center">

# secret-base

![Pages](https://img.shields.io/badge/Pages-已上線-brightgreen?style=for-the-badge) ![更新](https://img.shields.io/badge/最後更新-2026--12--03-blue?style=for-the-badge) ![架構](https://img.shields.io/badge/靜態HTML-單一檔案-orange?style=for-the-badge) ![JS](https://img.shields.io/badge/JavaScript-原則不用-lightgrey?style=for-the-badge) ![廣告](https://img.shields.io/badge/廣告・追蹤-無-red?style=for-the-badge)

**1990年代日本個人主頁文化 × 公開開放資料分析**

[公開網站](https://s-toshio-lab.github.io/secret-base/) · [儀表板](https://s-toshio-lab.github.io/secret-base/dashboard.html) · [資料區](https://s-toshio-lab.github.io/secret-base/data.html)

</div>

> 本站的數據與分析是基於公開開放資料的個人試算，不代表任何地方政府的官方立場。

## 頁面一覽

<details>
<summary>主要頁面（點擊展開）</summary>

| 頁面 | 說明 |
|---|---|
| index.html | 站長頁（首頁） |
| dashboard.html | 磐田市開放資料儀表板 |
| data.html | 地方資料區（介紹入口） |
| towns.html / themes.html | 町別・主題別分析 |
| links.html | 站內連結集 |
| method.html / sources.html | 分析方法・出處 |

</details>

<details>
<summary>地方儀表板</summary>

| 頁面 | 說明 |
|---|---|
| fukuroi.html / mori.html / kakegawa.html | 袋井市・森町・掛川市 |
| xx17/（iwata・fukuroi・kakegawa・kikugawa・kosai・mori・omaezaki・fujieda・shimada） | 17主題頁面群 |
| elderly-map.html | 高齡者地圖分析 |
| lab/ | 氣候・公共設施使用分析 |
| akiya/ | 空屋・住宅存量綜合分析（8個畫面） |

</details>

<details>
<summary>文章・工具</summary>

| 頁面 | 說明 |
|---|---|
| kanji-ai*.html | 漢字AI系列 |
| showcase.html | Web Tech Showcase 2026（技術展示集） |
| qc-tool.html | QC Analysis Tool v2（品質管理分析工具） |
| teigen.html | 重振日本製造業——來自現場勞動者的建言 |
| hdbe.html | 尊嚴邊界倫理模型（HDBE）——守護人類尊嚴的實踐倫理體系 |
| seisaku.html | 本站的製作方式 |
| spec-en.html / spec-zh-hant.html / SPEC.md | 規格概要（英文・繁體中文） |

</details>

## 本站的製作方式

### 技術架構

- 靜態HTML（單一檔案構成）＋內嵌CSS。原則上不用 JavaScript，無外部載入、無廣告與追蹤
- 例外：儀表板頁面使用 Tailwind / Chart.js（CDN）
- 發布：GitHub Pages

### 架構圖

```mermaid
flowchart LR
  A["來源資料<br/>開放資料"] --> B["AI：彙整・產生 HTML"]
  B --> C["人類：核對數據・決定公開"]
  C --> D["發布到 GitHub Pages"]
```

### 資料出處

- 磐田市開放資料（LinkData）
- 磐田市官方網站 https://www.city.iwata.shizuoka.jp/
- 袋井市官方網站（人口 Excel／避難所 PDF）
- 森町官方網站（人口統計 PDF／避難所 PDF）
- 掛川市官方網站（開放資料）
- 總務省住宅・土地統計調查（e-Stat）／國土交通省 PLATEAU 3D 城市模型（空屋分析原典）

### 計算公式

- 高齡化率 ＝ 65歲以上人口 ÷ 總人口 × 100
- 總人口・總戶數 ＝ 町別資料299件的合計

### AI 負責的部分，以及人類把關的地方

- AI：資料整理、彙整輔助、HTML 製作、連結檢查
- 人類：數據最終核對、發布前個資檢查、所有合併判斷（AI 不會擅自發布）

最後更新：2026年12月3日
