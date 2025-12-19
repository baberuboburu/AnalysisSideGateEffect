# SideGateEffect2

SideGateEffect の有無を確認する解析ツールです。入力は単一の CSV ファイルで、各ブロック（固定行数）ごとに入力電圧の平均値を推定し、既存の解析ロジック（加算性チェック）を実行します。

## 使い方（最小手順）
1. `config.py` を編集して、入力ファイル名・列名・ブロック設定を指定します。
2. `python main.py` を実行します。
3. 出力画像は `./result/img/` に保存されます。

## ディレクトリ構成
```
SideGateEffect2/
  README.md
  config.py
  main.py
  src/
    base.py
    dc.py
    utils/
  scripts/
    formatting.py
    combine.py
    plot_all.py
  data/
    raw/            # サンプル/元データ（CSV）
    formatted/      # 整形後のCSV（必要に応じて）
  result/
    img/            # 解析結果の図（出力）
```

## 設定（config.py）
- `filename`: 入力CSV名（拡張子 .csv を含む）
- `input_path`: 入力CSVのパス（デフォルト: `./data/raw/{filename}`）
- `output_dir`: 出力ディレクトリ（デフォルト: `./result/img`）
- `block_size`: ブロック分割の行数（デフォルト: 5000）
- `discard_edge`: 前後で削除する点数（デフォルト: 500）
- `min_block_length`: 有効長の下限（デフォルト: 4750）
- `input1_col`, `input2_col`, `output_col`: 入力/出力の列名

## 出力
- 加算性チェックの散布図: `./result/img/{filename}_input2_{value}V.png`
- 差分テーブル: `./result/img/deviation_table_{filename}_input2_{value}V.csv`

## 補助スクリプト（scripts/）
- `formatting.py`: 生データのヘッダ整形とリネームを行う
- `combine.py`: ディレクトリ内のCSVを結合して `data/formatted/` に出力
- `plot_all.py`: `data/raw/` のCSVを全列プロットして `result/img/raw/` に保存

## 実行例
```sh
python main.py
python scripts/plot_all.py
```
