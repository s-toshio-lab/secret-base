<div align="center">

# secret-base

![Pages](https://img.shields.io/badge/Pages-公開中-brightgreen?style=for-the-badge) ![更新](https://img.shields.io/badge/最終更新-2026--12--29-blue?style=for-the-badge) ![構成](https://img.shields.io/badge/静的HTML-単一ファイル-orange?style=for-the-badge) ![JS](https://img.shields.io/badge/JavaScript-原則なし-lightgrey?style=for-the-badge) ![広告](https://img.shields.io/badge/広告・解析-なし-red?style=for-the-badge)

**1990年代の個人ホームページ文化 × 公開オープンデータ分析**

[公開サイト](https://s-toshio-lab.github.io/secret-base/) · [まちの入口](https://s-toshio-lab.github.io/secret-base/towns.html) · [全ページ検索](https://s-toshio-lab.github.io/secret-base/search.html) · [テーマ17の作り方](theme17-method/) · [データ置き場](https://s-toshio-lab.github.io/secret-base/data.html)

[English](README.en.md) · [繁體中文](README.zh-Hant.md)

</div>

1990年代の個人ホームページ文化を再現した管理人ページと、静岡県西部などの公開オープンデータ分析で構成する個人の実験プロジェクトです。

> 本サイトの数値・分析は公開オープンデータに基づく個人の試算です。自治体の公式見解ではありません。

全13市町（17テーマは12市町、しまだは生活マップ1市）・分析5・全ページ検索419ページ。まちの入口は静岡県西部9市町、つくば・ちちぶ・ぬまづ・はままつは別入口です。各ページの肩書きは「〇〇のまち」表記に統一。個人の技術検証です。公式ではありません。最終更新：2026年12月29日

## 初めての方へ

- 街のデータを見る: [まちの入口](https://s-toshio-lab.github.io/secret-base/towns.html)から市を選んでください（つくば・秩父・沼津・浜松の17テーマもここから行けます）
- 言葉で探す: [全ページ検索](https://s-toshio-lab.github.io/secret-base/search.html)
- 作り方を知る: [テーマ17の作り方](theme17-method/)（流れとスクリプト）

## できること・できないこと

できること:
- 公開データにある数字を、出典と時点を付けて出すこと
- 未取得の項目を「未取得」と明示し、理由を書くこと

できないこと:
- 数字を作ること。素材にない数字は書きません
- 個人情報を入れること。氏名、住所、電話番号、メールアドレス、キー、トークン、ローカルパスは入れません

## ページ一覧

<details>
<summary>主要ページ（クリックで展開）</summary>

| ページ | 内容 |
|---|---|
| index.html | 管理人ページ（トップ） |
| dashboard.html | 磐田市オープンデータ ダッシュボード |
| data.html | 地域データ置き場（紹介用入口） |
| towns.html | まちの入口（市を選んで進む） |
| tsukuba17/・chichibu17/・numazu17/・hamamatsu17/ | つくば・秩父・沼津・浜松の17テーマ（公開中） |
| search.html | 全ページ検索 |
| theme17-method/ | テーマ17の作り方（流れとスクリプト） |
| links.html | サイト内リンク集 |
| method.html / sources.html | 分析手法・出典 |

</details>

<details>
<summary>地域ダッシュボード</summary>

| ページ | 内容 |
|---|---|
| fukuroi.html / mori.html / kakegawa.html | 袋井市・森町・掛川市 |
| xx17/（iwata・fukuroi・kakegawa・kikugawa・kosai・mori・omaezaki・fujieda・shimada） | 17テーマ別ページ群 |
| elderly-map.html | 高齢者マップ分析 |
| lab/ | 気候・公共施設アクセス分析 |
| akiya/ | 空き家・住宅ストック統合分析（8画面） |

</details>

<details>
<summary>読みもの・ツール</summary>

| ページ | 内容 |
|---|---|
| kanji-ai*.html | 漢字AIシリーズ |
| showcase.html | Web Tech Showcase 2026（技術デモ集） |
| qc-tool.html | QC Analysis Tool v2 |
| hdbe.html | 尊厳境界倫理モデル（HDBE） |
| seisaku.html | 制作手法・このサイトについて |
| spec-en.html / spec-zh-hant.html / SPEC.md | 仕様概要（英・繁體中文） |

</details>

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

最終更新：2026年12月29日

---

MIT License © 2026 s-toshio-lab
