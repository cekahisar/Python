

from utils import get_db_conn_poli,fix_turkish_encoding
import polars as pl
from sqlalchemy import create_engine


"""
Komisyon gider belgesi için polisoftdan üretim toplamlrını alırız.
"""
def get_data_police(donem:str) -> pl.DataFrame:
    ay=donem.split('-')[0]
    yil=donem.split('-')[1]
    get_db_conn = get_db_conn_poli()        
    engine = create_engine(get_db_conn)
    
    try:
        
        query=f"""SELECT 
                    sirket_adi,
                    SUM(IF(net_prim > 0, acente_kom, 0)) AS kom_p,
                    SUM(IF(net_prim < 0, acente_kom, 0)) AS kom_n
                FROM dbs002.police 
                WHERE YEAR(tarih) = {yil} AND MONTH(tarih) = {ay}
                GROUP BY sirket_adi;
                """


        print('Db den acık police kayıtları çekiliyor')
        df = df = pl.read_database(query, connection=engine)
        print(f'Db den acık police kayıtları çekildi Adet: {len(df)}')
        df=fix_turkish_encoding(df, ["sirket_adi"])
        return df
    

    except Exception as e:
        print("MySQL veritabanına bağlanırken bir hata oluştu:")
        print(e)
        return pl.DataFrame()  # Hata durumunda boş bir DataFrame döndür
    finally:
        # e bağlantı motorunu kapatıyoruz.
        engine.dispose()

if __name__ == "__main__":
    donem = '7-2026'
    df=get_data_police(donem)

    df.head(5)
    df.write_excel(rf"C:\Users\celalettin.karakoc\Documents\kom_gider_belgesi_{donem}.xlsx")

