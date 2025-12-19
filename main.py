from config import BaseUtilsConfig
from src.dc import DC


if __name__ == "__main__":
  # Setting
  config = BaseUtilsConfig()
  config.filename = '3-4-5.csv'
  config.input_path = f'./data/{config.filename}'
  config.input1_col = 'E3'
  config.input2_col = 'E5'
  config.output_col = 'E4'
  config.column = ['E3', 'E5', 'E4']
  
  # Sidegate Check with DC
  dc = DC(config)
  dc.run()

