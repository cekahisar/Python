
import os

import polars as pl

import time

# pip install polars connectorx adbc-driver-postgresql pyarrow

def get_db_conn_poli() ->  str:
    # Windows sistem değişkenlerinden verileri çekiyoruz
    db_user = os.environ.get("POLI_USER")
    db_pass = os.environ.get("POLI_PASS")
    db_host = os.environ.get("POLI_HOST")
    db_port = os.environ.get("POLI_PORT")
    db_name = os.environ.get("POLI_DB")

    # bu sqlalchemy motoru için. read_database() de kullnılır
    conn = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
      
    # bu pl.read_database_uri için 
    # uri = f"mysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

    return conn



def get_db_conn_dwh() ->  str:
    # Windows sistem değişkenlerinden verileri çekiyoruz
    db_user = os.environ.get("DWH_USER")
    db_pass = os.environ.get("DWH_PASS")
    db_host = os.environ.get("DWH_HOST")
    db_port = os.environ.get("DWH_PORT")
    db_name = os.environ.get("DWH_DB")

    # bu sqlalchemy motoru için. read_database() de kullnılır
    # conn = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    # bu pl.read_database_uri için
    uri = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

    return uri



def fix_turkish_encoding(df: pl.DataFrame, columns) -> pl.DataFrame:
    """
    Belirtilen sütun(lar)daki bozuk Türkçe karakterleri düzeltir.
    columns parametresi tek bir string veya string listesi alabilir.
    """
    # Eğer tek bir string geldiyse listeye çevirelim ki döngü kurabilelim
    if isinstance(columns, str):
        columns = [columns]
        
    # Karakter haritası (Bozuk karakter -> Doğru karakter)
    replacements = {
        "Ý": "İ",
        "ý": "ı",
        "Þ": "Ş",
        "þ": "ş",
        "Ð": "Ğ",
        "ð": "ğ",
        "Ç": "Ç",
        "ç": "ç",
        "Ö": "Ö",
        "ö": "ö",
        "Ü": "Ü",
        "ü": "ü"
    }
    
    # Her bir sütun için dönüşüm ifadelerini hazırlayalım
    expressions = []
    for col in columns:
        expr = pl.col(col)
        for bad_char, good_char in replacements.items():
            expr = expr.str.replace_all(bad_char, good_char)
        expressions.append(expr.alias(col))
        
    return df.with_columns(expressions)


def sure_hesapla(start):
    end = time.time()
    elapsed = end - start
    minutes, seconds = divmod(int(elapsed), 60)
    print(f"Query execution time: {minutes}:{seconds:02d} minutes")


# celalettin_karakoc:a7zNTfGJ22x2nugXqP@10.10.80.14:5432/dwh
