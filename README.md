# secret-base

![Pages](https://img.shields.io/badge/Pages-公開中-brightgreen) ![更新](https://img.shields.io/badge/最終更新-2026--12--03-blue) ![構成](https://img.shields.io/badge/構成-静的HTML-orange) ![JS](https://img.shields.io/badge/JS-原則なし-lightgrey) ![広告](https://img.shields.io/badge/広告・解析-なし-red)

1990年代の個人ホームページ文化を再現した管理人ページと、静岡県西部などの公開オープンデータ分析で構成する個人の実験プロジェクトです。

公開サイト: https://s-toshio-lab.github.io/secret-base/

> 本サイトの数値・分析は公開オープンデータに基づく個人の試算です。自治体の公式見解ではありません。

## ページ一覧

| ページ | 内容 |
|---|---|
| index.html | 管理人ページ（トップ） |
| dashboard.html | 磐田市オープンデータ ダッシュボード |
| data.html | 地域データ置き場（紹介用入口） |
| towns.html / themes.html | 町別・テーマ別 分析 |
| links.html | サイト内リンク集 |
| method.html / sources.html | 分析手法・出典 |
| seisaku.html | 制作手法・このサイトについて |
| fukuroi.html / mori.html / kakegawa.html | 袋井市・森町・掛川市 ダッシュボード |
| xx17/（iwata・fukuroi・kakegawa・kikugawa・kosai・mori・omaezaki・fujieda・shimada） | 17テーマ別ページ群 |
| elderly-map.html | 高齢者マップ分析 |
| kanji-ai*.html | 漢字AIシリーズ |
| lab/ | 気候・公共施設アクセス分析 |
| akiya/ | 空き家・住宅ストック統合分析（8画面） |
| showcase.html | Web Tech Showcase 2026（技術デモ集） |
| qc-tool.html | QC Analysis Tool v2 |
| teigen.html | 製造業への提言 |
| hdbe.html | 尊厳境界倫理モデル（HDBE） |
| spec-en.html / spec-zh-hant.html / SPEC.md | 仕様概要（英・繁體中文） |

## 証明（このサイトの作り方）

### 技術スタック

- 静的HTML（単一ファイル構成）＋埋め込みCSS。原則 JavaScript なし、外部読み込み・広告・解析なし
- 例外：Dashboard系ページは Tailwind / Chart.js（CDN）を使用
- 公開：GitHub Pages

### アーキテクチャ

```mermaid
flowchart LR
  A["出典データ<br/>オープンデータ"] --> B["AI: 集計・HTML生成"]
  B --> C["人間: 数値照合・公開判断"]
  C --> D["GitHub Pages 公開"]
```

### データの出典

- 磐田市オープンデータ（LinkData）
- 磐田市公式ウェブサイト https://www.city.iwata.shizuoka.jp/
- 袋井市公式ウェブサイト（人口表 Excel／避難所 PDF）
- 森町公式ウェブサイト（人口統計表 PDF／避難所 PDF）
- 掛川市公式ウェブサイト（オープンデータ）
- 総務省 住宅・土地統計調査（e-Stat）／国土交通省 PLATEAU 3D都市モデル（空き家分析の原典）

### 計算式

- 高齢化率 ＝ 65歳以上人口 ÷ 総人口 × 100
- 総人口・総世帯数 ＝ 町別データ299件の合計

### AIが担った工程と、人間が止めた箇所

- AI：データ整理、集計補助、HTML作成、リンクの整合性チェック
- 人間：数値の最終照合、公開前の個人情報チェック、全変更のマージ判断（AIは勝手に公開しない）

最終更新：2026年12月3日
