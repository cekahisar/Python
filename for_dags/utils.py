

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
    # conn = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
      
    # bu pl.read_database_uri için 
    uri = f"mysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    uri = f"mysql://{db_user}:{db_pass}@{db_host}:{db_port}/dbm0022026"

    return uri



def get_db_conn_dwh() ->  str:
    # Windows sistem değişkenlerinden verileri çekiyoruz
    db_user = os.environ.get("DWH_USER")
    db_pass = os.environ.get("DWH_PASS")
    db_host = os.environ.get("DWH_HOST")
    db_port = os.environ.get("DWH_PORT")
    db_name = os.environ.get("DWH_DB")

    # bu sqlalchemy motoru için. read_database() de kullnılır
    # conn = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    # bu pl.read_database_uri için.engine="connectorx" kullnırken 
    uri = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"

    return uri
    # return "postgresql://celalettin_karakoc:a7zNTfGJ22x2nugXqP@10.10.80.14:5432/dwh"


def time_calculation(start):
    end = time.time()
    elapsed = end - start
    minutes, seconds = divmod(int(elapsed), 60)
    return f" Time: {minutes}:{seconds:02d} minutes"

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



def gmail_smtp():
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 465  # SSL portu (TLS kullanacaksan 587)
    GMAIL_USER = "hisarsigortaraporlama@gmail.com"
    GMAIL_APP_PASS = "watx qvhz kaas emln"  # 16 haneli Google Uygulama Şifresi

    return SMTP_SERVER, SMTP_PORT, GMAIL_USER, GMAIL_APP_PASS
print(get_db_conn_dwh())
# print(get_db_conn_poli())




#   # polissoft db type lere göre cast şlemi yapılacak.
#     df = df.with_columns([
#     # Metin Alanları (varchar -> String)
#     pl.col("poli_tipi").cast(pl.String),
#     pl.col("police_no").cast(pl.String),
#     pl.col("zeyl_no").cast(pl.String),
#     pl.col("tecditno").cast(pl.String),
#     pl.col("hes_kod").cast(pl.String),
#     pl.col("bransadi").cast(pl.String),
#     pl.col("arabrans").cast(pl.String),
#     pl.col("poli_turu").cast(pl.String),
#     pl.col("pol_kodu").cast(pl.String),
#     pl.col("sirket_kodu").cast(pl.String),
#     pl.col("plaka").cast(pl.String),
#     pl.col("tali_kodu").cast(pl.String),
#     pl.col("temsilci").cast(pl.String),
#     pl.col("tekper").cast(pl.String),

#     # Tam Sayılar (int(10) -> Int64)
#     pl.col("anabrans").cast(pl.Int64),
#     pl.col("poli_id").cast(pl.Int64),
#     pl.col("cari_id").cast(pl.Int64),

#     # Finansal Tutarlar (double(13,2) -> Decimal(13,2))
#     pl.col("brut_tutar").cast(pl.Decimal(precision=13, scale=2)),
#     pl.col("net_prim").cast(pl.Decimal(precision=13, scale=2)),
#     pl.col("acente_kom").cast(pl.Decimal(precision=13, scale=2)),
#     pl.col("tl_kalan").cast(pl.Decimal(precision=13, scale=2)),

#     # Tarihler (date -> Date)
#     pl.col("tarih").cast(pl.Date),
#     pl.col("bas_tar").cast(pl.Date),
#     pl.col("bit_tar").cast(pl.Date),
#     ])