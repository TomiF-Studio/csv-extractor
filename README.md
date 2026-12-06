# CSV Extractor

Python／pandasを使用したCSVデータの条件抽出・列選択・出力ツールです。

## 概要

業務におけるデータ抽出作業の効率化を目的としたミニプロジェクトです。

複数の抽出条件と出力対象列を指定し、必要なデータのみを取得・出力することを目的としています。

## 機能

- サンプルデータの一覧表示
- 出力対象列の複数選択
- 複数条件によるデータ抽出（AND条件）
- 抽出結果の一覧表示
- 抽出結果のCSVダウンロード

## 使用技術

- Python
- pandas
- HTML / CSS / JavaScript
- Pyodide
- GitHub Pages

Pyodideを利用し、サーバーを介さずブラウザ上でデータ処理を行う構成とします。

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

サンプルデータには、UCI Machine Learning Repositoryで公開されているIrisデータセットを使用します。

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

本リポジトリの自作プログラムにはMIT Licenseを適用します。

サンプルデータには、配布元が定めるCC BY 4.0が適用されます。

## 開発元

TomiF
