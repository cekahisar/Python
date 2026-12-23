import time
import polars as pl
from sqlalchemy import create_engine, text
from utils import (
    get_db_conn_dwh,
    get_db_conn_poli,
    fix_turkish_encoding,
    time_calculation,
)


def sync_police():
  
  start = time.time()
  source_uri = get_db_conn_poli()
  target_uri = get_db_conn_dwh()


  extract_query = """
        SELECT 
                    police_no,
                    zeyl_no,
                    tecditno,
                    poli_tipi,
                    hes_kod,
                    cari_id,
                    bransadi,
                    anabrans,
                    arabrans,
                    pol_kodu,
                    poli_turu,
                    sirket_kodu,
                    plaka,
                    tali_kodu,
                    temsilci,
                    tekper,
                    tarih,
                    bas_tar,
                    bit_tar,
                    brut_tutar,
                    net_prim,
                    acente_kom,
                    tl_kalan,
                    mhs,
                    iptalkodu,
                    poli_id
                FROM dbs002.police
                where tarih > '2023-12-31'
            """

  print("Veri çekiliyor: police")
  df = pl.read_database_uri(query=extract_query, uri=source_uri)


  if df.is_empty():
    print("Tabloda veri bulunamadı, işlem sonlandırılıyor.")
    return

  print(f"Toplam {df.height} satır veri okundu. {time_calculation(start)}")

  print("Hedef tablo raw.police truncate ediliyor...")
  engine = create_engine(target_uri.replace("postgresql://", "postgresql+psycopg2://"))
  with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE raw.police;"))
    print(f"Truncate tamamlandı: raw.police: {time_calculation(start)}")


  try:
    hedef_sutunlar = ["poli_tipi", "bransadi", "poli_turu", "arabrans"]
    df = fix_turkish_encoding(df, hedef_sutunlar)
  except Exception as e:
    print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

  # 2. Polars tarafında garanti olması için explicit cast (atama yaparak!)
  df = df.with_columns([
        pl.col("brut_tutar").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("net_prim").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("acente_kom").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("tl_kalan").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("anabrans").cast(pl.Int32),
        pl.col("iptalkodu").cast(pl.Int32),
        pl.col("cari_id").cast(pl.Int64),
        pl.col("poli_id").cast(pl.Int64),
    ])  
  
  print("Veri DWH raw.police tablosuna yazılıyor...")
  df.write_database(
      table_name="raw.police",
      connection=target_uri,
      if_table_exists="append",
      engine="adbc",
  )
  print(
      f"Veri DWH raw.police tablosuna başarıyla aktarıldı. {time_calculation(start)}"
  )


if __name__ == "__main__":
  sync_police()