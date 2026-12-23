import polars as pl
from utils import get_db_conn_dwh

query = """
with bkb_dernek as (
select si.bolge,si.sube,h.hes_kod ,h.hes_ad1 ,h.grup  from
raw.hesapkart h 
left join upload.sube_info si on si.kod =h.sube 
where h.htipadi ='Müşteri' and h.grup='0000000222'
and si.bolge ='Batı Karadeniz Bölge'
)
select bk.*,a.il,a.ilce ,a.adres1   from bkb_dernek  bk
left join raw.adrespool a on a.heskod = bk.hes_kod and a.tip =1
"""

# 1. Veriyi Polars DataFrame olarak çek
df = pl.read_database_uri(query=query, uri=get_db_conn_dwh())

# 2. Excel (TR bölge ayarları) için ; ayraçlı, virgül ondalıklı ve UTF-8 BOM'lu CSV'ye yaz
output_path = r"C:\Users\celalettin.karakoc\Documents\batı_karadeniz_dernek_il.xlsx"

df.write_excel( output_path )

print(f"Tamamlandı! Toplam {df.height} satır kaydedildi -> {output_path}")






