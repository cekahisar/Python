import os
from time import sleep, time
import polars as pl
from sqlalchemy import create_engine, text

# 1. Veritabanı Bağlantısı
db_user = "root"
db_pass = "A2E1225E27"
db_host = os.environ.get("POLI_HOST")
db_port = os.environ.get("POLI_PORT")
db_name = os.environ.get("POLI_DB")

db_url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
engine = create_engine(db_url)

# 2. Excel'den Veriyi Okuma
excel_dosya_yolu = r"C:\Users\celalettin.karakoc\Downloads\mim_tasima.xlsx"

# infer_schema_length=0 tüm kolonları String (metin) olarak okur, tip dönüşüm hatasını önler
df = pl.read_excel(excel_dosya_yolu, infer_schema_length=0)

df = df.select(["hes_kod", "tas1"])

print(df.head(5))
print(f"Excel dosyası başarıyla okundu. Toplam kayıt sayısı: {len(df)}")

sleep(9)

records = df.to_dicts()
toplam_kayit = len(records)

# 3. Parametreli Update Sorgusu
update_stmt = text("""
    UPDATE dbs002.hesapkart 
    SET sube = :tas1
    WHERE hes_kod = :hes_kod 
""")

basarili_sayisi = 0
etkilenmeyen_sayisi = 0
hatali_kayitlar = []
LOG_ARALIGI = 500

print(f"\nToplam {toplam_kayit} kayıt için güncelleme başlatılıyor...\n")
start_time = time()

with engine.connect() as conn:
    for idx, row in enumerate(records, start=1):
        try:
            result = conn.execute(update_stmt, row)
            
            if result.rowcount > 0:
                basarili_sayisi += 1
            else:
                etkilenmeyen_sayisi += 1

        except Exception as e:
            hatali_kayitlar.append({
                "index": idx,
                "veri": row,
                "hata": str(e)
            })

        # Her 5.000 kayıtta bir ve sonda veritabanına COMMIT at ve durum yazdır
        if idx % LOG_ARALIGI == 0 or idx == toplam_kayit:
            conn.commit()  # 5000'lik parçayı kalıcı yap
            gecen_ara_sure = round(time() - start_time, 2)
            print(f"İlerleme: [{idx}/{toplam_kayit}] | Güncellenen: {basarili_sayisi} | Eşleşmeyen: {etkilenmeyen_sayisi} | Hata: {len(hatali_kayitlar)} | Süre: {gecen_ara_sure} sn")

gecen_sure = round(time() - start_time, 2)

print("\n" + "=" * 50)
print(f"İşlem Tamamlandı ({gecen_sure} sn)")
print(f"Başarıyla Güncellenen : {basarili_sayisi}")
print(f"Eşleşmeyen/Değişmeyen : {etkilenmeyen_sayisi}")
print(f"Hata Alan             : {len(hatali_kayitlar)}")
print("=" * 50)

if hatali_kayitlar:
    print(f"\nToplam {len(hatali_kayitlar)} hata oluştu. İlk 5 hata örneği:")
    for err in hatali_kayitlar[:5]:
        print(f"Sıra: {err['index']} | Veri: {err['veri']} | Hata: {err['hata']}")