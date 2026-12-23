from pathlib import Path

import polars as pl

from utils import fix_turkish_encoding


pl.Config.set_tbl_cols(-1)

# Konsolda satırın yana doğru kesilmemesi için genişliği artırabilirsin
pl.Config.set_tbl_width_chars(100)

path=r"C:\Users\celalettin.karakoc\Downloads\bolge_il_harita_81_il.xlsx"
path=Path(path)
df = pl.read_excel(path)



try:pass
    # hedef_sutunlar = ["kod", "sube","ust_sube","bolge","kaynak"]
    # df=fix_turkish_encoding(df, hedef_sutunlar)
except Exception as e:
    print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")


print(df.head(15))

df.write_csv(path.with_suffix('.csv'), separator=';')

print("Dönüştürme işlemi tamamlandı!")