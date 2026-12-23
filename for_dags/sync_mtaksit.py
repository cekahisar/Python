import time
import polars as pl
from sqlalchemy import create_engine, text
from utils import (
    get_db_conn_dwh,
    get_db_conn_poli,
    fix_turkish_encoding,
    time_calculation,
)


def sync_mhsfisi():
    start = time.time()
    source_uri = get_db_conn_poli()
    target_uri = get_db_conn_dwh()
    table_name="mtaksit"

    extract_query = f"""
        select 
        m.hes_kod ,tarih,m.tali_kodu ,poli_id,m.s_sirketi ,
        p_b,polino,m.zeylno ,m.odemeturu ,m.tl_tutari ,m.dvz_tutari ,
        m.vade ,m.tl_odenen ,m.dvz_odenen ,m.cari_id ,m.tl_kalan ,m.dvz_kalan ,m.tn 
        from dbs002.{table_name} m 
        where m.tarih >='2025-01-01'
    """

    print(f"Veri çekiliyor: {table_name}")
    df = pl.read_database_uri(query=extract_query, uri=source_uri)

    if df.is_empty():
        print("Tabloda veri bulunamadı, işlem sonlandırılıyor.")
        return

    print(f"Toplam {df.height} satır veri okundu. {time_calculation(start)}")

    print(f"Hedef tablo raw.{table_name} truncate ediliyor...")
    engine = create_engine(target_uri.replace("postgresql://", "postgresql+psycopg2://"))
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE raw.{table_name}"))
        print(f"Truncate tamamlandı: raw.{table_name}: {time_calculation(start)}")

    try:
        hedef_sutunlar = ["aciklama", "belgeturu"]
        # df = fix_turkish_encoding(df, hedef_sutunlar)
    except Exception as e:
        print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

      # 2. Polars tarafında garanti olması için explicit cast (atama yaparak!)
    df = df.with_columns([
        pl.col("tl_tutari").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("dvz_tutari").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("tl_odenen").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("dvz_odenen").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("tl_kalan").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("dvz_kalan").cast(pl.Decimal(precision=13, scale=2)),
    ])  



    print(f"Veri DWH raw.{table_name} tablosuna yazılıyor...")
    df.write_database(
        table_name=f"raw.{table_name}",
        connection=target_uri,
        if_table_exists="append",
        engine="adbc",
    )
    print(
        f"Veri DWH raw.{table_name} tablosuna başarıyla aktarıldı. {time_calculation(start)}"
    )


if __name__ == "__main__":
    sync_mhsfisi()