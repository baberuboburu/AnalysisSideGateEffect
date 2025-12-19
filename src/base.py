from config import BaseUtilsConfig
import os
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt





class BaseUtils(BaseUtilsConfig):
  def __init__(self, **kwargs):
    super().__init__(**kwargs)
    self.df = None


  def arrange(self):
    self.df_list = []
    self.block_records = []

    input_path = Path(self.input_path) if self.input_path else None
    if input_path and input_path.is_file():
      df = pd.read_csv(input_path)
      required = [self.input1_col, self.input2_col, self.output_col]
      missing = [col for col in required if col not in df.columns]
      if missing:
        raise ValueError(f"Missing columns in {input_path}: {missing}")

      total_rows = len(df)
      for start in range(0, total_rows, self.block_size):
        block = df.iloc[start:start + self.block_size]
        if len(block) < self.min_block_length:
          continue

        end = len(block) - self.discard_edge
        trimmed = block.iloc[self.discard_edge:end]
        if trimmed.empty:
          continue

        input1_mean = round(trimmed[self.input1_col].mean(), 1)
        input2_mean = round(trimmed[self.input2_col].mean(), 1)
        output_mean = trimmed[self.output_col].mean()

        self.block_records.append((input1_mean, input2_mean, self.output_col, output_mean))

      self.arranged = True
      return

    if input_path is not None:
      raise FileNotFoundError(f"Input CSV not found: {input_path}")

    for file in os.listdir(self.input_dir):
      if not file.endswith(".csv"):
        continue

      # '_t.csv' の末尾を '.csv' にリネーム
      if file.endswith("_t.csv"):
        original_path = os.path.join(self.input_dir, file)
        new_name = file.replace("_t.csv", ".csv")
        new_path = os.path.join(self.input_dir, new_name)
        os.rename(original_path, new_path)
        file = new_name  # 後続処理に使う変数を更新

      csv_path = os.path.join(self.input_dir, file)
      df = pd.read_csv(csv_path, skiprows=11, header=None)

      # 初期状態：整形が必要な場合 -> csvファイルを更新
      if list(df.iloc[0]) != self.column:
        df.columns = self.column
        df = df.drop(index=0).reset_index(drop=True)
        df = df.apply(pd.to_numeric, errors='coerce')
        df.to_csv(csv_path, index=False)
      else:
        # すでに整形済み → discard_nのみ処理
        df = pd.read_csv(csv_path)

      df = df.iloc[self.discard_n:].reset_index(drop=True)
      self.df_list.append((file, df))

    self.arranged = True



  def plot_IT(self, df: pd.DataFrame, filename: str):
    # 'time' と 'I'系カラムを抽出
    if 'time' not in df.columns:
      raise ValueError("'time' column is required in the DataFrame.")

    i_cols = [col for col in df.columns if isinstance(col, str) and col.startswith('I')]

    if not i_cols:
      raise ValueError("No 'I' columns found to plot.")

    # 保存先ディレクトリを作成
    save_dir = f'./output/img/{self.date}/'
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, f"IT-{filename}.png")

    # プロット
    plt.figure()
    for i_col in i_cols:
      plt.plot(df['time'], df[i_col], label=i_col)

    plt.xlabel("Time (s)")
    plt.ylabel("Current (A)")
    plt.title("Current vs Time")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Saved I-T plot to: {save_path}")
