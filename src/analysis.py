import os
import pandas as pd
import matplotlib.pyplot as plt


class Analyzer():
  def __init__(self):
    self.data_dir = "output/data"
    self.img_dir = "output/img"
    os.makedirs(self.img_dir, exist_ok=True)
    self.mean_outputs = {}  # {(input1, input2): mean_output}


  def collect_mean_outputs(self):
    for filename in os.listdir(self.data_dir):
      if filename.endswith(".csv"):
        input1_str, input2_str = filename.replace("V.csv", "").split("-")
        input1 = float(input1_str.replace("V", ""))
        input2 = float(input2_str.replace("V", ""))
        df = pd.read_csv(os.path.join(self.data_dir, filename))
        mean_output = df["output"].mean()
        self.mean_outputs[(input1, input2)] = mean_output


  def analyze_by_input1(self):
    input1_values = sorted(set(k[0] for k in self.mean_outputs.keys()))
    for input1 in input1_values:
      x = []
      y = []
      for (i1, i2), val in sorted(self.mean_outputs.items()):
        if i1 == input1:
          x.append(i2)
          y.append(val)
      plt.figure()
      plt.plot(x, y, marker="o")
      plt.title(f"input1 = {input1}V")
      plt.xlabel("input2 (V)")
      plt.ylabel("Mean Output")
      plt.grid(True)
      plt.savefig(os.path.join(self.img_dir, f"input1_{input1}V.png"))
      plt.close()


  def analyze_additivity(self):
    records = []
    baseline = self.mean_outputs
    x_vals = []
    y_vals = []

    for (i1, i2), actual in baseline.items():
      if i1 != 0 and i2 != 0:
        base_i1 = baseline.get((i1, 0))
        base_i2 = baseline.get((0, i2))
        if base_i1 is not None and base_i2 is not None:
          predicted = base_i1 + base_i2
          x_vals.append(predicted)
          y_vals.append(actual)
          records.append({
            "input1": i1,
            "input2": i2,
            "predicted_sum": predicted,
            "actual_output": actual,
            "difference": actual - predicted
          })

    # Plot
    plt.figure()
    plt.scatter(x_vals, y_vals)
    plt.plot([min(x_vals), max(x_vals)], [min(x_vals), max(x_vals)], 'r--', label="y = x")
    plt.title("Additivity Check")
    plt.xlabel("Predicted (Base input1 + Base input2)")
    plt.ylabel("Actual output")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(self.img_dir, "deviation_plot.png"))
    plt.close()

    # Save table
    df_diff = pd.DataFrame(records)
    df_diff.to_csv(os.path.join(self.img_dir, "deviation_table.csv"), index=False)


  def run_all(self):
    self.collect_mean_outputs()
    self.analyze_by_input1()
    self.analyze_additivity()
