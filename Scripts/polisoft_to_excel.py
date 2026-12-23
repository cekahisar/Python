from ctypes import Union
import time
import os

import polars as pl
from sqlalchemy import create_engine
from utils import get_db_conn_poli, fix_turkish_encoding,sure_hesapla




baglanti_adresi=get_db_conn_poli()
print( baglanti_adresi)

# Database bağlantısı
conn = create_engine(baglanti_adresi)


start = time.time()

query= """
SELECT p.sirket_adi,a.anabransadi ,year(tarih) yil,month(tarih) ay,sum(p.acente_kom ) kom
FROM dbs002.police p 
left join dbs002.anabranslistesi a on a.id=p.anabrans  
WHERE tarih BETWEEN '2025-01-01' AND '2026-08-31'
and month(tarih)  between 1 and 8 
GROUP BY 1,2,3,4
"""

query1="""
SELECT 
    p.hes_kod, 
    h.hes_ad1, 
    p.arabrans, 
    MAX(p.bit_tar) AS son_bitis_tarihi,MAX(t.telefonno) AS telefonno  
FROM dbs002.police p 
LEFT JOIN dbs002.hesapkart h ON h.hes_kod  = p.hes_kod 
left join dbs002.telefonpool t on t.heskod = p.hes_kod and t.tip = 4
WHERE p.anabrans = '0'
  and p.net_prim > 0
  AND p.bit_tar BETWEEN '2025-11-01' AND '2026-08-25'
  AND h.mtipi = 'Bireysel'
  AND NOT EXISTS (     
      SELECT 1
      FROM dbs002.police p2 
      WHERE p2.hes_kod = p.hes_kod 
        AND p2.arabrans = p.arabrans
        AND p2.anabrans = '0' 
        AND p2.bit_tar > DATE_ADD(CURRENT_DATE(), INTERVAL 3 DAY)
  )
GROUP BY 
    p.hes_kod, 
    h.hes_ad1, 
    p.arabrans; 
"""

query2="""
select h.tali c_tali,th.hes_ad1 p_tali_adi,th.sube p_tali_sube,h.hes_kod m_kod,h.hes_ad1  m_ad,h.htipadi,h.sube m_sube,h.refadi ,h.grup 
from dbs002.hesapkart h 
left join dbs002.tali_sil_rp   th on h.tali = th.hes_kod -- tali adını almak için 
where h.htipadi ='Müþteri'
and th.grup  in ('0000000777','0000000555') -- 271,215  --271.249
"""

qu="""
SELECT 
    p.tali_kodu,
    h.hes_ad1,
    max(h.sube) sube,
    MIN(p.tarih) AS ilk_police_tarihi,
    YEAR(MIN(p.tarih)) AS ilk_yil,
    MONTH(MIN(p.tarih)) AS ilk_ay,
    SUBSTRING_INDEX(
        GROUP_CONCAT(p.sirket_adi ORDER BY p.tarih ASC SEPARATOR '|||'),
        '|||',
        1
    ) AS ilk_sirket,
    min(sirket_adi) sirket,
    SUM(p.net_prim) AS toplam_net_prim,
    SUM(p.acente_kom) AS toplam_acente_kom
FROM dbs002.police p
LEFT JOIN dbs002.hesapkart h 
    ON h.hes_kod = p.tali_kodu
WHERE p.tali_kodu in
('127 00538',
'127 03028',
'127 01215',
'127 00150',
'127 02625',
'127 00128',
'127 02514',
'127 00088',
'127 00551',
'127 00076',
'127 02595',
'127 00751',
'127 00555',
'127 02377',
'127 01612',
'127 01048',
'127 00284',
'127 00073',
'127 01947',
'127 01216',
'127 02447',
'127 00311',
'127 02470',
'127 01625',
'127 00160',
'127 00085',
'127 02388',
'127 00427',
'127 02533',
'127 01851',
'127 01925',
'127 01198',
'127 00236',
'127 00315',
'127 01944',
'127 02560',
'127 00182',
'127 02463',
'127 02353',
'127 00235',
'127 00181',
'127 02508',
'127 02694',
'127 02558',
'127 00170',
'127 00087')
GROUP BY 
    p.tali_kodu, 
    h.hes_ad1
ORDER BY 
    ilk_police_tarihi
"""
# Pandas yerine Polars

print("Veri çekiliyor...")
df = pl.read_database(
    query=qu,
    connection=conn,
    infer_schema_length=None
)

try:
    hedef_sutunlar = ["hes_ad1","sube","sirket","ilk_sirket"]
    df=fix_turkish_encoding(df, hedef_sutunlar)
except Exception as e:
    print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")


sure_hesapla(start)

print(df.head(3))
df.write_excel( r"C:\Users\celalettin.karakoc\Documents\tali_ilk_police.xlsx")

# df.write_csv(r"C:\Users\celalettin.karakoc\Documents\ozelkodlar.csv", separator=';')
# df.write_parquet(r"C:\Users\celalettin.karakoc\Documents\tali_tasıma_oncesi_yedek_2026.parquet")
