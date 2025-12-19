# SideGateEffect2

SideGateEffect の有無を確認する解析ツールです。入力は単一の CSV ファイルで、各ブロック（固定行数）ごとに入力電圧の平均値を推定し、既存の解析ロジック（加算性チェック）を実行します。

## 使い方（最小手順）

### データの準備
Waveファクトリーのカスタム入力にて、任意の入力1, 入力2のDC電圧の組み合わせを測定します。
例えば、
- input1 = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
- input2 = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5] 
の場合、`data/` に配置するCSVファイルは、
- 0     〜 5000:    (V1, V2) = (0.0, 0.0)
- 5001  〜 10000:   (V1, V2) = (0.0, 0.5)
- 10001 〜 10000:   (V1, V2) = (0.0, 1.0)
- 15001 〜 20000:   (V1, V2) = (0.0, 1.5)
- 20001 〜 25000:   (V1, V2) = (0.0, 2.0)
- 25001 〜 30000:   (V1, V2) = (0.0, 2.5)
- 30001 〜 35000:   (V1, V2) = (0.5, 0.0)
- ...
- 175001 〜 180000: (V1, V2) = (2.5, 2.5)
とします。

*Note:*
- データはピッタリ5000点のようになっていなくてもOKです。前後10%ずつ切るので、4501〜5500の間でDC電圧が切り替わっていれば解析可能です。
- サンプリングレートを1000Hz, 各DCの測定時間を5秒に設定すると、この構成になります。

### 環境構築
```
pip install pandas matplotlib
```

### 実行方法
1. `main.py` を編集して、入力ファイル名・列名・ブロック設定を指定します。
2. `main.py` の設定以外の設定は、`config.py` で設定します。
2. `python main.py` を実行します。
3. 出力画像は `./result/img/` に保存されます。

## ディレクトリ構成
```
AnalysisSideGateEffect/
  README.md
  config.py
  main.py
  src/
    base.py
    dc.py
    utils/
  data/
    raw/            # サンプル/元データ（CSV）
    formatted/      # 整形後のCSV（必要に応じて）
  result/
    img/            # 解析結果の図（出力）
    csv/            # 解析結果の図に使用した情報（出力の定量データ）
```

## 設定（config.py）
- `filename`: 入力CSV名（拡張子 .csv を含む）
- `input_path`: 入力CSVのパス（デフォルト: `./data/raw/{filename}`）
- `output_dir`: 出力ディレクトリ（デフォルト: `./result/img`）
- `column`: 使用するcsvデータの列名(コラム)の配列(リスト)
- `block_size`: ブロック分割の行数（デフォルト: 5000）
- `discard_edge`: 前後で削除する点数（デフォルト: 500）
- `min_block_length`: 有効長の下限（デフォルト: 4750）
- `input1_col`, `input2_col`, `output_col`: 入力/出力の列名

## 出力
- 加算性チェックの散布図: `./result/img/{filename}_input2_{value}V.png`
- 差分テーブル: `./result/img/deviation_table_{filename}_input2_{value}V.csv`

## 実行例
```sh
python main.py
python scripts/plot_all.py
```
