import matplotlib.pyplot as plt
import os
import src.dc.config as DC


class Plotter():
  def __init__(self):
    pass


  def plot_output(self, df):
    output = df['output']
    plt.figure()
    plt.plot(output)
    plt.title('Output Data')
    plt.xlabel('Index')
    plt.ylabel('Output')
    plt.grid(True)
    plt.savefig('output/img/output_plot.png')
    plt.close()



class Plot():
  def __init__(self):
    self.output_dir = f'./output/data/{DC.data_origin}'
    self.base_vols = DC.base_vols


  def plot_dc(self, io_df):
    assert 'input' in io_df.columns, "'input' column missing"
    assert isinstance(DC.base_vols, list) and all(isinstance(v, float) for v in DC.base_vols), "DC.base_vols must be a list of floats"

    if not os.path.exists(self.output_dir):
      os.makedirs(self.output_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ['tab:blue', 'tab:green', 'tab:orange', 'tab:red', 'tab:purple']

    for i, base_vol in enumerate(DC.base_vols):
      base_key = f"{base_vol:.1f}_"
      color = colors[i % len(colors)]

      matching_cols = sorted([col for col in io_df.columns if col.startswith(base_key)])

      for j, col in enumerate(matching_cols):
        x_vals = io_df['input'].values
        y_vals = io_df[col].values

        # 最初の1本のみ凡例をつける（カラーごとに1つ）
        if j == 0:
          ax.plot(x_vals, y_vals, color=color, marker='o', markersize=4, linewidth=0.5, label=f"Base {base_vol:.1f}V")
        else:
          ax.plot(x_vals, y_vals, color=color, marker='o', markersize=4, linewidth=0.5)

    ax.set_xlabel("Side Gate Voltage (V)")
    ax.set_ylabel("Output Current (A)")
    ax.set_title("I-V Characteristics by Base Voltage")
    ax.legend(loc='upper left', fontsize=8)
    plt.tight_layout()

    save_path = os.path.join(self.output_dir, 'result.png')
    plt.savefig(save_path)
    plt.close()

    print(f"[Saved] Plot saved to {save_path}")