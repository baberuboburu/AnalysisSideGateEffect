import src.dc.config as DC
import src.triangle.config as TRIANGLE
import os
import numpy as np
import pandas as pd


class Arrange():
  def __init__(self):
    self.data_dir = f'./output/data/{DC.data_origin}'


  def _process_file(self, file_path: str):
    with open(file_path, 'r', newline='', encoding='utf-8') as f:
      lines = f.readlines()

    # "sec," の行を探す（これ以降が必要）
    header_idx = None
    for i, line in enumerate(lines):
      if line.startswith("sec,"):
        header_idx = i
        break

    if header_idx is None:
      print(f"[{os.path.basename(file_path)}] Header not found.")
      return

    header = lines[header_idx].strip().split(',')

    # 整形済みチェック
    if header[1].startswith("V1"):
      print(f"[{os.path.basename(file_path)}] Already arranged.")
      return

    # 新しいヘッダー生成
    new_header = ['time'] + [f'V{i+1}' for i in range(len(header) - 1)]
    lines[header_idx] = ','.join(new_header) + '\n'

    # ヘッダー行から最後までを再構成して保存
    trimmed_lines = lines[header_idx:]

    with open(file_path, 'w', newline='', encoding='utf-8') as f:
      f.writelines(trimmed_lines)

    print(f"[{os.path.basename(file_path)}] Arranged successfully.")


  def arrange_dc(self):
    # Validation
    assert os.path.exists(self.data_dir), f"Data directory does not exist: {self.data_dir}"
    assert isinstance(DC.base_vols, list) and all(isinstance(v, float) for v in DC.base_vols), "DC.base_vols must be a list of floats"
    assert DC.start_index < DC.end_index, "start_index must be less than end_index"

    file_list = sorted([
      f for f in os.listdir(self.data_dir)
      if f.endswith('.csv')
    ])
    assert len(file_list) > 0, f"No CSV files found in {self.data_dir}"

    all_series = []
    column_names = []
    base_vol_outputs = {str(vol): [] for vol in DC.base_vols}
    base_vol_inputs = {str(vol): [] for vol in DC.base_vols}
    total_v2_means = 0

    for file_name in file_list:
      file_path = os.path.join(self.data_dir, file_name)
      self._process_file(file_path)
      df = pd.read_csv(file_path)

      col_input = f'V{DC.sidegate_column}'
      col_output = f'V{DC.output_column}'

      assert col_input in df.columns, f"[{file_name}] Missing required column: {col_input}"
      assert col_output in df.columns, f"[{file_name}] Missing required column: {col_output}"

      clipped_df = df.iloc[DC.start_index:DC.end_index]
      input_mean = clipped_df[col_input].mean()
      output_mean = clipped_df[col_output].mean()

      assert not np.isnan(input_mean), f"[{file_name}] input_mean is NaN"
      assert not np.isnan(output_mean), f"[{file_name}] output_mean is NaN"

      total_v2_means += 1  # <== 各ファイルでV2平均をカウント

      closest_vol = min(DC.base_vols, key=lambda v: abs(v - input_mean))
      closest_vol_str = str(closest_vol)

      base_vol_inputs[closest_vol_str].append(input_mean)
      base_vol_outputs[closest_vol_str].append(output_mean)

      new_col_name = os.path.splitext(file_name)[0]
      series = df[col_output].copy()
      series.name = new_col_name
      all_series.append(series)
      column_names.append(new_col_name)

    assert total_v2_means == len(DC.base_vols), f"Mismatch: computed V2 means = {total_v2_means}, but DC.base_vols = {len(DC.base_vols)}"

    combined_df = pd.concat(all_series, axis=1)

    base_io_df = pd.DataFrame(columns=['input'] + [str(vol) for vol in DC.base_vols])
    for vol in DC.base_vols:
      key = str(vol)
      inputs = base_vol_inputs[key]
      outputs = base_vol_outputs[key]
      if inputs and outputs:
        row = {'input': np.mean(inputs)}
        row[key] = np.mean(outputs)
        base_io_df = pd.concat([base_io_df, pd.DataFrame([row])], ignore_index=True)

    return combined_df, base_io_df