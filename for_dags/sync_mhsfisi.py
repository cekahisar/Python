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
    table_name="mhsfisi"

    extract_query = f"""
        select
            fistar,
            fistip,
            fisno,
            heskod,
            aciklama,
            ba,tutar,pb,
            kur,yer,
            yerid,
            belgeno,
            belgeturu 
        from dbm0022026.{table_name} m 
        -- where fistar >'2026-09-01'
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
        conn.execute(text(f"TRUNCATE TABLE raw.{table_name};"))
        print(f"Truncate tamamlandı: raw.{table_name}: {time_calculation(start)}")

    try:
        hedef_sutunlar = ["aciklama", "belgeturu"]
        df = fix_turkish_encoding(df, hedef_sutunlar)
    except Exception as e:
        print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

      # 2. Polars tarafında garanti olması için explicit cast (atama yaparak!)
    df = df.with_columns([
        pl.col("tutar").cast(pl.Decimal(precision=13, scale=2)),
        pl.col("kur").cast(pl.Decimal(precision=13, scale=2)),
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