# Specification Overview / 規格概要

This document summarizes the technical specification of this open data analysis project in three parts: data structure, formulas, and lightweight design techniques. Everything stated here is based on the existing pages and documents of the project (the method and production pages of the site, the formula list, and the repository READMEs). No methods beyond those are used.

本文件將這個開放資料分析專案的技術規格整理為三個部分：資料結構、數式、輕量化的工夫。以下內容全部依據本專案既有的頁面與文件（網站的分析手法與制作手法頁面、數式清單、各儲存庫的 README）撰寫，未記載的手法並未使用。

Scope / 範圍: This project is a personal technical verification. It is not commissioned or funded by any government or company, and it does not aim at business proposals or petitions. Evaluation and discussion are limited to the technical domain: data structures, the validity of formulas, and the weight reduction of web pages. / 本專案為完全由個人進行的技術驗證，不接受行政機關或企業的委託與資金提供，也不以業務提案或陳情為目的。評價與討論的對象，僅限於資料結構、數式的妥當性、Web 輕量化等技術領域。

The project is published across three repositories: `secret-base` (the site itself), `iwata-open-data-analysis` (the analysis reports), and `iwata-open-data-themes` (the theme pages). / 本專案發佈於三個儲存庫：`secret-base`（網站本體）、`iwata-open-data-analysis`（分析報告）、`iwata-open-data-themes`（主題頁面）。

---

## English

### 1. Data Structure

- All input data are published open data: municipal open data (via LinkData), official city websites, the Housing and Land Survey of the Ministry of Internal Affairs and Communications (e-Stat), and the PLATEAU 3D city model of the Ministry of Land, Infrastructure, Transport and Tourism. Each page credits its sources, and published data are kept distinct from the project's own analysis.
- Pages carry their data embedded in the single HTML file. The dashboard aggregates the embedded data on the spot; no server-side processing is involved.
- On the Iwata dashboard, total population and total households are the sums of 299 town-level records. Age structure is tabulated in 5-year age groups by sex (21 classes). The number of shelters is the count of 43 designated-shelter records.
- The analysis reports follow a fixed format of question, hypothesis, verification, and conclusion across 17 themes. The baseline is the year 2022 (population 167,663). For each theme, the input data, aggregated data, and metadata (source, target year, conversion rules) are stored with the report.
- Where data do not exist for a theme, the result is stated as "not determinable" instead of being filled in by guesswork. Future projections are linear extrapolations provided as reference values, not official projections.
- The hotspot maps use the small district as the unit of analysis. Their indicator is A/H: the number of households (A) divided by the total population (H). A higher A/H means smaller households. Hotspot detection uses the Gi* statistic, and shifts in distribution are measured with the Wasserstein distance, comparing 2010 and 2020.

### 2. Formulas

The formula list is a candidate list: whether a formula is valid and whether it can actually be computed with the data currently available are treated as separate questions. Representative formulas:

| Indicator | Formula |
|---|---|
| Aging rate | P_65+ / P × 100 |
| Dependency ratio | (P_0-14 + P_65+) / P_15-64 × 100 |
| Facility density | D_f = N_f / A |
| Facilities per population | N_f / P × 1,000 (× 10,000 for hospitals, libraries, parks) |
| Location quotient | (E_i / E) / (E_ri / E_r) |
| Coefficient of variation | CV = σ / μ |
| Access distance | d_i = min_j d(i, j) |
| Coverage population rate | P_within coverage / P × 100 |
| Household ratio (hotspot indicator) | A / H (households / total population) |
| Change rate | (P_t − P_0) / P_0 × 100 |
| Compound annual change rate | (P_t / P_0)^(1/n) − 1 |

Symbols: P = population, P_i = population by attribute or district, N = number of facilities or establishments, A = area, H = number of dwellings or households (defined per indicator), σ = standard deviation, μ = mean, t = point in time, n = number of years elapsed.

Common implementation rules:

- Do not compute when the denominator is zero or missing.
- State the unit of every ratio (%, per 1,000 people, per 10,000 people, etc.).
- Unify area units (ha, km², m²) before comparing.
- Match the year, regional division, and population base of the values being compared.
- Never impute values that do not exist in the source data.
- Record the data, source, and computation conditions used for every computed value.
- Correlation does not imply causation.

### 3. Lightweight Design Techniques

- Each page is a single static HTML file with embedded CSS. As a rule there is no JavaScript, no external resource loading, no advertising, and no analytics. Pages remain readable with JavaScript disabled.
- Data are embedded in the page itself, so no API calls or server-side aggregation are needed at view time.
- Pre-aggregation: values that do not need to be computed in the browser are computed in advance and embedded as final figures. With this technique, one dashboard page was reduced from 420,197 bytes to 7,093 bytes and became display-only, with all displayed values verified to match the original.
- Stated exceptions: the dashboard pages use Tailwind and Chart.js from a CDN, and the GIS maps load Leaflet and map tiles from external sources.
- Hosting is GitHub Pages. There is no build step for the published pages.
- Production is divided among AI agents by process (Research, Data Engineering, Analysis, Design, Development, Quality Assurance). A human sets the goals, makes the final decisions, checks the numbers, and performs the pre-publication check; nothing is published without that human check.

---

## 繁體中文

### 1. 資料結構

- 輸入資料全部是公開的開放資料：市町村開放資料（經由 LinkData）、各市官方網站、總務省住宅・土地統計調査（e-Stat），以及國土交通省 PLATEAU 3D 都市模型。各頁面均標明出典，並將公開資料與本站自行分析的結果明確區分。
- 頁面將資料直接內嵌在單一 HTML 檔案中。儀表板（Dashboard）在頁面內即時彙總內嵌資料，不經由伺服器端處理。
- いわた儀表板的總人口與總戶數，是 299 筆町別資料的合計。年齡結構以 5 歲為一組、按性別區分（共 21 個區分）。避難所數量是指定避難所資料 43 筆的件數。
- 分析報告以「提問 → 假設 → 驗證 → 結論」的固定形式，涵蓋 17 個主題。基準為 2022 年（人口 167,663 人）。每個主題的輸入資料、彙總資料與後設資料（出典、對象年度、轉換規則）都與報告一併保存。
- 某個主題不存在資料時，結果會明記為「無法判定」，不會以推測補齊。未來推計是線性外推的參考值，並非官方推計。
- 熱點地圖以小地域為分析單位，指標為 A/H：戶數（A）除以人口總數（H）。A/H 愈高，代表每戶的人數愈少（家戶規模愈小）。熱點偵測使用 Gi* 統計量，分布的移動則以 Wasserstein 距離量測，比較 2010 年與 2020 年。

### 2. 數式

數式清單是候選清單：數式本身是否成立，與目前手邊的資料是否真的能計算，是分開看待的。代表性的數式如下：

| 指標 | 數式 |
|---|---|
| 高齡化率 | P_65+ / P × 100 |
| 扶養比（從屬人口指數） | (P_0-14 + P_65+) / P_15-64 × 100 |
| 設施密度 | D_f = N_f / A |
| 每人口設施數 | N_f / P × 1,000（醫院、圖書館、公園以 × 10,000 計） |
| 產業特化係數（區位商） | (E_i / E) / (E_ri / E_r) |
| 變異係數 | CV = σ / μ |
| 可及距離 | d_i = min_j d(i, j) |
| 可及圈人口率 | P_圈內 / P × 100 |
| 家戶比率（熱點指標） | A / H（戶數 / 人口總數） |
| 增減率 | (P_t − P_0) / P_0 × 100 |
| 年平均增減率 | (P_t / P_0)^(1/n) − 1 |

符號：P = 人口，P_i = 按屬性或地區區分的人口，N = 設施數或事業所數，A = 面積，H = 住宅數或戶數（依指標定義），σ = 標準差，μ = 平均，t = 時點，n = 經過年數。

實作時的共通檢查規則：

- 分母為 0 或缺漏時，不進行計算。
- 比率的單位必須明示（%、每千人件數、每萬人件數等）。
- 面積單位必須統一（ha、km²、m²）。
- 比較的年度、地區區分與母體人口必須一致。
- 原始資料中不存在的數值，不以推測補完。
- 每個算出值都要記錄所用的資料、出典與計算條件。
- 相關性不代表因果關係。

### 3. 輕量化的工夫

- 每個頁面都是單一靜態 HTML 檔案，CSS 內嵌。原則上不使用 JavaScript、不載入外部資源、沒有廣告、沒有流量分析。即使停用 JavaScript，頁面仍可閱讀。
- 資料內嵌在頁面本身，檢視時不需要呼叫 API，也不需要伺服器端彙總。
- 事前彙總：不需要在瀏覽器即時計算的數值，先計算好再以最終數字內嵌。運用這項工夫後，其中一個儀表板頁面從 420,197 位元組縮減到 7,093 位元組，改為純顯示專用，且所有顯示數值都已核對與原版一致。
- 明示的例外：儀表板頁面使用 CDN 上的 Tailwind 與 Chart.js；GIS 地圖從外部載入 Leaflet 與地圖圖磚。
- 託管於 GitHub Pages，公開頁面沒有建置步驟。
- 製作由 AI 代理依工程分工（Research、Data Engineering、Analysis、Design、Development、Quality Assurance）。人類負責目的設定與最終判斷、數值核對與公開前檢查；未經人類檢查，不會公開。
