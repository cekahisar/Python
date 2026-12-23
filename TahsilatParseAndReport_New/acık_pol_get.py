from utils import get_db_conn_poli
import polars as pl





"""
kayıt adet: müşteri kartı girdiğimiz alanda . müşteriye ait kaç tane açık poliçe olduğunu verir. 1 adetlerde direk robot kurabilir. 1 den fazla ise  manuel olarak bakılması gerekir.
boş olnlar ise. mhs =0 odır ama . ona rağman üzerinde odemesi vardır. bakılıp odmeenin silinmesi daha sonra mkk girilebilir.
Tss ve öss lerde bireyselm üşteriler kapatılacak
Trafik ve dask da tüm açık poliçeler kapatılacka
"""
import polars as pl


def get_data_police(donem: str) -> pl.DataFrame:
    # get_db_conn_poli() fonksiyonun 'mysql+pymysql://...' dönüyorsa
    # connectorx için saf 'mysql://...' formatına çeviriyoruz
    uri = get_db_conn_poli()

    query = f"""
        SELECT 
            p.poli_id, p.police_no, p.zeyl_no, p.tecditno,
            p.hes_kod, h.hes_ad1, p.sirket_adi,
            CASE 
                WHEN h2.grup = '0000000444' THEN 'B_SUBE' 
                WHEN h2.grup IS NULL OR h2.grup = '' THEN 'SUBE'
                ELSE h2.grup 
            END AS kaynak,
            p.anabrans, p.arabrans,
            ar.arabransaciklama, h.mtipi, p.iptalkodu, p.tarih, p.brut_tutar, p.tl_odenen, pa.kayit_adet 
        FROM dbs002.police p 
        LEFT JOIN dbs002.arabrans ar ON ar.arabranskodu = p.arabrans
        LEFT JOIN (
            SELECT p.hes_kod, COUNT(*) AS kayit_adet 
            FROM dbs002.police p  
            WHERE mhs = 0 AND p.tl_odenen = 0 AND p.net_prim > 0 AND tarih > '2026-05-01'
            GROUP BY 1
        ) pa ON p.hes_kod = pa.hes_kod 
        LEFT JOIN dbs002.hesapkart h2 ON p.tali_kodu = h2.hes_kod 
        LEFT JOIN dbs002.hesapkart h ON h.hes_kod = p.hes_kod 
        WHERE TRUE
          AND not (p.anabrans IN (4, 9) OR (p.anabrans = 11 AND h.mtipi = 'Bireysel' AND p.arabrans NOT IN ('YBN', 'SYH01')))
          AND mhs = 0 AND p.net_prim > 0
          AND donem = '{donem}'
    """

    try:
        print("Db den acık police kayıtları çekiliyor")
        df = pl.read_database_uri(query=query, uri=uri, engine="connectorx")
        print(f"Db den acık police kayıtları çekildi Adet: {len(df)}")
        return df

    except Exception as e:
        print("MySQL veritabanına bağlanırken bir hata oluştu:")
        print(e)
        return pl.DataFrame()


if __name__ == "__main__":
    donem = "11-2026"
    df = get_data_police(donem)

    if not df.is_empty():
        print(df.head(5))
        df.write_excel(rf"C:\Users\celalettin.karakoc\Documents\2_acik_police_listesi_{donem}.xlsx")