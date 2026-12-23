from curl_cffi import requests
import os
import time  # Bekleme süresi için ekledik

# İndirilen PDF'lerin kaydedileceği klasörü oluştur (yoksa)
os.makedirs("indirilen_pdfler", exist_ok=True)

with open('link_list.txt', 'r', encoding='utf-8') as f:
    link_list = [line.strip() for line in f if line.strip()]  # Boş satırları atla

# 1. OTURUM (SESSION) OLUŞTURUYORUZ
# impersonate ayarını session'a veriyoruz, böylece tüm istekler Chrome gibi davranır
session = requests.Session(impersonate="chrome")

# 2. ANA SAYFAYA İLK İSTEĞİ AT (Buraya asıl giriş yaptığın/session aldığın linki yaz)
ana_sayfa_url = "https://dijital.gib.gov.tr" 
print("Ana sayfaya bağlanıp session (çerez) alınıyor...")


try:
    session.get(ana_sayfa_url)
    print("Session başarıyla oluşturuldu!")
except Exception as e:
    print(f"Ana sayfaya bağlanırken hata: {e}")

# Döngü başlıyor
for index, link in enumerate(link_list, start=1):
    sira = (index + 1) // 2
    print(f"{index}. PDF indiriliyor (Sıra: {sira}): {link}")
    
    name_extension = "belge" # Linkte iki kelime de geçmezse varsayılan bir ad olsun
    if "SGKTAHAKKUKGORUNTULE" in link:
        name_extension = "sgk_tahakkuk"
    elif "SGKHIZMETGORUNTULE" in link:
        name_extension = "sgk_hizmet"
    
    try:
        # 3. DİKKAT: Artık 'requests.get' değil, oluşturduğumuz 'session.get' kullanıyoruz!
        response = session.get(link)
        
        if response.status_code == 200:
            dosya_adi = f"indirilen_pdfler/{name_extension}_{sira}.pdf"
            
            with open(dosya_adi, 'wb') as dosya:
                dosya.write(response.content)
                
            print(f"Başarılı! Kaydedildi: {dosya_adi}")
        else:
            print(f"Hata: {response.status_code} kodu döndü -> {link}")
            
    except Exception as e:
        print(f"Bir hata oluştu: {e}")
        
    # 4. Her istekten sonra 1 saniye bekle (sunucuyu yormamak ve ban yememek için)
    time.sleep(1)