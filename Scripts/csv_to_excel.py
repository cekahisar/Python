import polars as pl
from pathlib import Path
from utils import fix_turkish_encoding

# path=input('Lütfen path Giriniz: ').replace('"','').replace("'","")

path=r"C:\Users\celalettin.karakoc\Downloads\1_adana_kasko olmayan.csv"

path=Path(path)
print("-" * 50)

df = pl.read_csv(path,separator=';',encoding='utf8',infer_schema_length=0)



try:
    hedef_sutunlar = ["hes_ad",'sube']
    df=fix_turkish_encoding(df, hedef_sutunlar)
except Exception as e:
    print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

print(df.head(9))

df.write_excel(path.with_suffix('.xlsx'))
#   "python": "$pythonPath -u $fullFileName",

print("Csv dosyasi basariyla xlsx formatina donüsturuldu!")