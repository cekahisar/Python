import polars as pl
from pathlib import Path
from datetime import datetime
path=Path(r"C:\Users\celalettin.karakoc\Documents\ANKARA KART RAPOR.xlsx")
print(path.parent)
print(path.with_stem("ankara_sigorta_kart_raporu" +datetime.now().strftime("_%Y_%m_%d")).with_suffix(".csv"))









