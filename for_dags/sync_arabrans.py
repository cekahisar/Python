import polars as pl
from utils import get_db_conn_dwh,get_db_conn_poli,fix_turkish_encoding,time_calculation
import time

def hesapkart_sync():
    start=time.time()
    source_uri = get_db_conn_poli()
    target_uri =get_db_conn_dwh()
    
    extract_query = """
        select 
        id,arabranskodu ,arabransaciklama 
        from dbs002.arabrans
        """
    
    print(f"Veri çekiliyor :arabrans")

    df = pl.read_database_uri(query=extract_query, uri=source_uri)
    
    
    if df.is_empty():
        print("Tabloda veri bulunamadı, işlem atlanıyor.")
        return
    
    print(f"Toplam {df.height} satır veri okundu. Time: {time_calculation(start)}")
    try:
        hedef_sutunlar = ["arabranskodu","arabransaciklama"]
        df=fix_turkish_encoding(df, hedef_sutunlar)
    except Exception as e:
        print(f"Türkçe karakter düzeltme sırasında hata oluştu: {e}")

    
    df.write_database(
        table_name="raw.arabrans_list",
        connection=target_uri,
        if_table_exists="replace",
        engine="adbc"
    )
    print(f"Veri DWH raw.arabrans tablosuna başarıyla aktarıldı.Time: {time_calculation(start)}")



if __name__ == "__main__":
    hesapkart_sync()