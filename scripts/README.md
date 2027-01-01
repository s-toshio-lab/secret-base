# スクリプト置き場

このサイトの点検とデータ変換に使うスクリプトです。すべてPython標準ライブラリだけで動きます。通信はしません。

テーマ17の作り方とスクリプトは [../theme17-method/](../theme17-method/)、空き家・地域ストックの品質ゲートは [../akiya-method/](../akiya-method/) にあります。

## 一覧

| スクリプト | 何をするか |
|---|---|
| [check_links.py](check_links.py) | サイト内の内部リンク点検（行き先ファイルの実在）と、全ページ検索の索引（search.html の var INDEX）と実ファイルの照合 |
| [onsen_data.py](onsen_data.py) | 温泉40件データの点検（必須項目・件数・座標）と、JSONと index.html 埋め込みスナップショットの照合・同期、CSVへの変換 |

## 使い方

リンク点検（公開前の確認と、月1回の点検に使います）:

```text
python3 scripts/check_links.py <サイトのフォルダ> --base-url https://s-toshio-lab.github.io/secret-base/
```

- 内部リンクの行き先が無いもの、索引の行き先が無いもの、索引URLの重複を問題として出します
- 外部リンクは数えるだけで開きません（通信しません）
- 索引に載っていないHTMLは参考として件数を出します。不一致として扱いたいときは `--strict-index` を付けます
- 終了コードは 0=問題なし、1=問題あり

温泉データ（shizuoka-onsen-40/ の data/shizuoka_onsen.json と index.html の埋め込みは同じ内容の二重持ちなので、片方だけ直すと食い違います）:

```text
python3 scripts/onsen_data.py check shizuoka-onsen-40/data/shizuoka_onsen.json --html shizuoka-onsen-40/index.html
python3 scripts/onsen_data.py to-csv shizuoka-onsen-40/data/shizuoka_onsen.json onsen.csv
python3 scripts/onsen_data.py embed shizuoka-onsen-40/data/shizuoka_onsen.json shizuoka-onsen-40/index.html --out index-new.html
```

- `check` は必須項目、idの重複、地域（西部・中部・東部・伊豆）、座標の範囲、件数と、JSONと埋め込みの項目ごとの違いを出します
- `official_url` と `spring_quality` は、素材に無い施設では null が正しい形です。警告として数えますが問題にはしません。数字やURLを作って埋めません
- `embed` は元の index.html を変えずに書き出します。上書きしたいときだけ `--in-place` を付けます

## できること・できないこと

できること:

- 切れた内部リンクと、索引と実ファイルの食い違いを機械的に見つけること
- 温泉データの二重持ちの食い違いを、項目の単位で見つけること

できないこと:

- 外部リンクの生き死にの確認（通信しないため）
- ページの内容が正しいかどうかの判定（数字の照合は各ページの出典と人間が確かめます）
