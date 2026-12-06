# CSV Extractor

同梱の Iris データ150件から、必要な行と列をブラウザで選び、CSVに書き出すミニプロジェクトです。

[CSV Extractor を開く](https://tomif-studio.github.io/csv-extractor/)

## 使い方

1. 出力したい列を1つ以上選びます。初期状態では5列すべてが選ばれています。
2. 必要に応じて「条件を追加」を押し、列・比較演算子・値を指定します。条件なしで全件を抽出できます。複数条件は同じ列への指定も含め、すべて満たす行を抽出します。
3. 「データを抽出」を押すと、件数と先頭10行が表示されます。「CSVをダウンロード」を押すと、抽出した全行を選択列の見出し付きで保存できます（UTF-8 BOM付き）。

数値列では `=`、`!=`、`>`、`>=`、`<`、`<=` を使えます。種類（`species`）では `=` と `!=` を使えます。指定例は `species = Iris-setosa` です。

## 使用技術

- Python
- pandas
- HTML / CSS / JavaScript
- Pyodide
- GitHub Pages

Pyodideでブラウザ内にPythonを読み込み、pandasを使ってCSVの抽出と出力を行います。JavaScriptは画面操作とPythonへの入出力を担当します。

## 起動方法

プロジェクトのルートで静的HTTPサーバーを起動します。

```bash
python3 -m http.server 8000
```

ブラウザで `http://localhost:8000` を開いてください。PyodideとpandasはCDNから読み込むため、インターネット接続が必要です。

抽出処理の単体テストは、Python環境で `python3 -m pip install pandas pytest` を実行した後、`python3 -m pytest` で実行できます。

## ディレクトリ構成

```text
csv-extractor/
├── index.html
├── css/
│   └── style.css
├── js/
│   └── app.js
├── src/
│   └── extractor.py
├── data/
│   └── iris.csv
├── tests/
├── README.md
├── LICENSE
└── .gitignore
```

## 使用データ

同梱の [data/iris.csv](data/iris.csv) は、UCI Machine Learning Repository の Iris データセットです。元データのCSVには見出しがなく、アプリで読み込む際に列名を付けています。

あやめ3種類の計150件のデータで構成され、以下の項目を持ちます。

- がく片の長さ（cm）
- がく片の幅（cm）
- 花弁の長さ（cm）
- 花弁の幅（cm）
- 種類

### 出典

Fisher, R. (1936). Iris [Dataset]. UCI Machine Learning Repository.

- データセット：https://archive.ics.uci.edu/dataset/53/iris
- DOI：https://doi.org/10.24432/C56C76
- ライセンス：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## ライセンス

本リポジトリの自作プログラムには [MIT License](LICENSE) を適用します。

サンプルデータには、配布元が定めるCC BY 4.0が適用されます。

## 開発元

TomiF
