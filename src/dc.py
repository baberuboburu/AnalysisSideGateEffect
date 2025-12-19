from config import BaseUtilsConfig
from src.base import BaseUtils
import matplotlib.pyplot as plt
import os
import re
import pandas as pd




class DC(BaseUtils):
  def __init__(self, config: BaseUtilsConfig):
    super().__init__(**config.__dict__)
    self.arrange()
    self.mean_outputs = {}
    self.output_dir_dc = self.output_dir
    self.output_dir_csv = "./result/csv"


  def run(self):
    # 各ブロックに対して平均出力を収集
    if hasattr(self, 'block_records') and self.block_records:
      for input1, input2, col, mean_output in self.block_records:
        self.mean_outputs[(input1, input2, col)] = mean_output
    else:
      for filename, df in self.df_list:
        self.analyze(filename, df)

    # 解析1: 入力電圧を1つ固定してプロット
    if self.dc_axis == 'input1':
      self.analyze_by_input1()
    elif self.dc_axis == 'input2':
      self.analyze_by_input2()

    # 解析2: 加算性の確認
    self.analyze_additivity()


  def analyze(self, filename, df):
    name = os.path.splitext(filename)[0]  # 例: "-0.5V-2.0V"
    try:
      # 正規表現：2つの "±数値V" を "-" で区切って抽出
      match = re.match(r'^(-?\d+(?:\.\d+)?)V-(-?\d+(?:\.\d+)?)V$', name)
      if not match:
        raise ValueError(f"Invalid format: {name}")
      input1 = float(match.group(1))
      input2 = float(match.group(2))
    except Exception as e:
      print(f"Skipping invalid filename format: {filename}")
      return

    # 'I{n}' に該当するカラムすべてに対して平均をとる
    for col in df.columns:
      if isinstance(col, str) and col.startswith("I") and col[1:].isdigit():
        mean_output = df[col].mean()
        self.mean_outputs[(input1, input2, col)] = mean_output


  def analyze_by_input1(self):
    os.makedirs(self.output_dir_dc, exist_ok=True)
    os.makedirs(self.output_dir_csv, exist_ok=True)

    # すべての current 名（"I1", "I2", ...）を抽出
    current_names = sorted(set(k[2] for k in self.mean_outputs.keys()))

    for current in current_names:
      input1_values = sorted(set(k[0] for k in self.mean_outputs if k[2] == current))

      for input1 in input1_values:
        x, y = [], []
        for (i1, i2, cname), val in sorted(self.mean_outputs.items()):
          if i1 == input1 and cname == current:
            x.append(i2)
            y.append(val)

        plt.figure()
        plt.plot(x, y, marker="o")
        plt.title(f"{current}: input1 = {input1}V")
        plt.xlabel("input2 (V)")
        plt.ylabel(f"Mean {current}")
        plt.grid(True)
        filename = f"{self.filename}_input1_{input1}V.png"
        plt.savefig(os.path.join(self.output_dir_dc, filename))
        plt.close()


  def analyze_by_input2(self):
    os.makedirs(self.output_dir_dc, exist_ok=True)

    # すべての current 名（"I1", "I2", ...）を抽出
    current_names = sorted(set(k[2] for k in self.mean_outputs.keys()))

    for current in current_names:
      # 固定するinput2のすべての値を抽出
      input2_values = sorted(set(k[1] for k in self.mean_outputs if k[2] == current))

      for input2 in input2_values:
        x, y = [], []
        for (i1, i2, cname), val in sorted(self.mean_outputs.items()):
          if i2 == input2 and cname == current:
            x.append(i1)
            y.append(val)

        plt.figure()
        plt.plot(x, y, marker="o")
        plt.title(f"{current}: input2 = {input2}V")
        plt.xlabel("input1 (V)")
        plt.ylabel(f"Mean {current}")
        plt.grid(True)
        filename = f"{self.filename}_input2_{input2}V.png"
        plt.savefig(os.path.join(self.output_dir_dc, filename))
        plt.close()


  def analyze_additivity(self):
    os.makedirs(self.output_dir_dc, exist_ok=True)
    current_names = sorted(set(k[2] for k in self.mean_outputs.keys()))

    for current in current_names:
      records_by_input2 = {}

      for (i1, i2, cname), actual in self.mean_outputs.items():
        if cname != current:
          continue

        base_i1 = self.mean_outputs.get((i1, 0, current))
        base_i2 = self.mean_outputs.get((0, i2, current))
        if base_i1 is not None and base_i2 is not None:
          predicted = base_i1 + base_i2
          record = {
            "input1": i1,
            "input2": i2,
            "current": current,
            "predicted_sum": predicted,
            "actual_output": actual,
            "difference": actual - predicted
          }
          records_by_input2.setdefault(i2, []).append(record)

      for input2, records in records_by_input2.items():
        if not records:
          continue

        df_diff = pd.DataFrame(records).sort_values(by="input1")
        csv_name = f"deviation_table_{self.filename}_input2_{input2}V.csv"
        csv_path = os.path.join(self.output_dir_csv, csv_name)
        df_diff.to_csv(csv_path, index=False)

        x_vals = df_diff["predicted_sum"].tolist()
        y_vals = df_diff["actual_output"].tolist()

        plt.figure()
        plt.scatter(x_vals, y_vals)
        if x_vals:
          min_val, max_val = min(x_vals), max(x_vals)
          plt.plot([min_val, max_val], [min_val, max_val], 'r--', label="y = x")
        plt.title(f"Additivity Check: {current}, input2 = {input2}V")
        plt.xlabel("Predicted (input1 + input2)")
        plt.ylabel(f"Actual {current}")
        plt.grid(True)
        filename = f"{self.filename}_input2_{input2}V.png"
        plt.savefig(os.path.join(self.output_dir_dc, filename))
        plt.close()
