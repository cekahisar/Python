import time
import polars as pl
from sqlalchemy import create_engine, text
from utils import (
    get_db_conn_dwh,
    get_db_conn_poli,
    fix_turkish_encoding,
    time_calculation,
)


def sync_hesapkart():
    start = time.time()
    source_uri = get_db_conn_poli()
    target_uri = get_db_conn_dwh()

    extract_query = """
        SELECT 
            h.htipadi,
            h.hes_kod,
            h.hes_ad1,
            h.sube,
            h.mtipi,
            h.tali,
            h.temsilci,
            h.grup,
            h.kullanici,
            h.mhs_heskod,
            h.webadresi 
        FROM dbs002.hesapkart h
    """

    print("Veri çekiliyor: hesapkart")
    df = pl.read_database_uri(query=extract_query, uri=source_uri)

    if df.is_empty():
        print("Tabloda veri bulunamadı, işlem sonlandırılıyor.")
        return

    print(f"Toplam {df.height} satır veri okundu. {time_calculation(start)}")

    print("Hedef tablo raw.hesapkart truncate ediliyor...")
    engine = create_engine(target_uri.replace("postgresql://", "postgresql+psycopg2://"))
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.hesapkart;"))
        print(f"Truncate tamamlandı: raw.hesapkart. {time_calculation(start)}")

    try:
        hedef_sutunlar = ["htipadi", "hes_ad1", "sube"]
        df = fix_turkish_encoding(df, hedef_sutunlar)
    except Exception as e:
        print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

    # ADBC binary uyumluluğu için tüm string kolonları garantiye alıyoruz
    df = df.with_columns(pl.all().cast(pl.Utf8))

    print("Veri DWH raw.hesapkart tablosuna yazılıyor...")
    df.write_database(
        table_name="raw.hesapkart",
        connection=target_uri,
        if_table_exists="append",
        engine="adbc",
    )
    print(
        f"Veri DWH raw.hesapkart tablosuna başarıyla aktarıldı. {time_calculation(start)}"
    )


if __name__ == "__main__":
    sync_hesapkart()