import glob
import os
import re
import pdfplumber

import polars as pl

# Çıktı dosyasını sıfırdan oluşturup başlıkları yazıyoruz
with open("pdf_verileri.txt", "w", encoding="utf-8") as dosya:
    dosya.write("Dosya\tSicil\tKanundan Doğan Prim İndirimi\tNet Prim Tutarı\tİşsizlik Tutarı\tYıl/Ay\n")

pdf_dosyalari = glob.glob("indirilen_pdfler/*sgk_tahakkuk*.pdf")
hatali_dosyalar = []
veri_listesi = []
for dosya_yolu in pdf_dosyalari:
    dosya_adi = os.path.basename(dosya_yolu)
    
    try:
        tum_metin = ""
        
        # PDF'i pdfplumber ile aç ve metinleri topla
        with pdfplumber.open(dosya_yolu) as pdf:
            for sayfa in pdf.pages:
                sayfa_metni = sayfa.extract_text(layout=True)
                if sayfa_metni:
                    tum_metin += sayfa_metni + "\n"
        
        # Metin boş geldiyse (taranmış resim veya boş PDF durumu)
        if not tum_metin.strip():
            raise ValueError("PDF'ten metin çıkarılamadı (dosya boş veya taranmış resim formatında).")

        # Regex eşleşmeleri
        sicil_eslesme = re.search(r"Sicil.*?:\s*([0-9\s\-/]+)", tum_metin, re.IGNORECASE)
        yil_ay_eslesme = re.search(r"AİT OLDUĞU YIL / AY\s*:\s*(\d{4}/\d{2})", tum_metin)
        net_prim_eslesme = re.search(r"NET PRİM TUTARI\s*:?\s*([\d.,]+)", tum_metin, re.IGNORECASE)
        issizlik_net_eslesme = re.search(r"İŞSİZLİK TUTARI\s*:?\s*([\d.,]+)", tum_metin, re.IGNORECASE)
        indirim_eslesme = re.search(r"KANUNDAN DOĞAN PRİM İNDİRİMİ\s*%\d+\s*:?\s*([\d.,]+)", tum_metin, re.IGNORECASE)

        # Değer atamaları (None kontrolleri ile)
        sicil = sicil_eslesme.group(1).strip() if sicil_eslesme else "BULUNAMADI"
        yil_ay = yil_ay_eslesme.group(1).strip() if yil_ay_eslesme else "BULUNAMADI"
        net_prim = net_prim_eslesme.group(1).strip() if net_prim_eslesme else "BULUNAMADI"
        issizlik_net = issizlik_net_eslesme.group(1).strip() if issizlik_net_eslesme else "BULUNAMADI"
        kanundan_dogan_indirim = indirim_eslesme.group(1).strip() if indirim_eslesme else "YOK/0"

        # Konsola bilgi bas
        print(f"İşlendi: {dosya_adi}")
        print(f"  Sicil: {sicil}")
        print(f"  Kanundan Doğan Prim İndirimi: {kanundan_dogan_indirim}")
        print(f"  Net Prim Tutarı: {net_prim}")
        print(f"  İşsizlik Tutarı: {issizlik_net}")
        print(f"  Yıl/Ay: {yil_ay}\n")

        veri_listesi.append({
        "Dosya Adı": dosya_adi,
        "Sicil No": sicil,
        "Kanundan Doğan İndirim": kanundan_dogan_indirim,
        "Net Prim": net_prim,
        "İşsizlik Net": issizlik_net,
        "Yıl/Ay": yil_ay
    })

        # Dosyaya ekle
        with open("pdf_verileri.txt", "a", encoding="utf-8") as dosya:
            dosya.write(f"{dosya_adi}\t{sicil}\t{kanundan_dogan_indirim}\t{net_prim}\t{issizlik_net}\t{yil_ay}\n")

    except Exception as hata:
        # Hata alan dosyayı ve hata sebebini listeye kaydet
        hatali_dosyalar.append((dosya_adi, str(hata)))
        print(f"[HATA] {dosya_adi} işlenirken hata oluştu: {hata}\n")

# Döngü bittikten sonra hata alan dosyaların dökümü
print("-" * 60)

# 3. Döngü bittikten sonra DataFrame'e çevir ve Excel'e yazdır
if veri_listesi:
    df = pl.DataFrame(veri_listesi)
    df.write_excel("pdf_verileri.xlsx")
    print(f"Toplam {len(df)} kayıt başarıyla Excel'e aktarıldı.")

if hatali_dosyalar:
    print(f"Toplam {len(hatali_dosyalar)} dosyada hata alındı:\n")
    for dosya, hata_mesaji in hatali_dosyalar:
        print(f"- {dosya} -> Hata: {hata_mesaji}")


else:
    print("Tüm PDF'ler başarıyla işlendi, hiçbir dosyada hata alınmadı.")
print("=" * 60)