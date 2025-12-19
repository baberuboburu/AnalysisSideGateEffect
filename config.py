from __future__ import annotations

from datetime import datetime
from typing import List, Optional


class BaseUtilsConfig:
  def __init__(
    self,
    filename: Optional[str] = None,
    input_path: Optional[str] = None,
    output_dir: Optional[str] = None,
    block_size: int = 5000,
    discard_edge: int = 500,
    min_block_length: int = 4750,
    input1_col: str = 'E3',
    input2_col: str = 'E5',
    output_col: str = 'E4',
    dc_axis: Optional[str] = None,
    # Legacy options (kept for compatibility)
    date: Optional[str] = None,
    discard_n: Optional[int] = None,
    column: Optional[List[str]] = None,
    input_dir: Optional[str] = None,
    arranged: bool = False,
  ):
    # Common
    self.date = date or datetime.now().strftime("%Y%m%d")
    self.filename = filename or f"{self.date}.csv"
    self.input_path = input_path or f'./data/raw/{self.filename}'
    self.output_dir = output_dir or './result/img'

    # Block processing
    self.block_size = block_size
    self.discard_edge = discard_edge
    self.min_block_length = min_block_length

    # Column names
    self.input1_col = input1_col
    self.input2_col = input2_col
    self.output_col = output_col

    # DC
    self.dc_axis = dc_axis or 'input2'

    # Legacy options (kept for compatibility)
    self.discard_n = discard_n if discard_n is not None else 0
    self.column = column or ['time', 'E3', 'E5', 'E4']
    self.input_dir = input_dir or f'./output/data/{self.date}/'
    self.arranged = arranged or False
