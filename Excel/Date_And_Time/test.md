Kanka, tıpkı `DATEVALUE` fonksiyonunda olduğu gibi, dış sistemlerden (hasar takip programları, acente ekranları veya log dosyalarından) Excel'e düz metin (text) olarak akan o uyumsuz zaman verilerini kurtaran efsane fonksiyona geldik: **TIMEVALUE** (ZAMANSAYISI).

Zaman serimizi tam anlamıyla kusursuz kapatmamızı sağlayacak bu son fonksiyonu da tüm parametreleri, arka plan matematik mantığı ve örnekleriyle birlikte "Süper Altın Standart" formatımıza tıkır tıkır işledim:

---

## 𝑓(𝑥): TIMEVALUE() (ZAMANSAYISI)

### 🔍 **Anlamı / Açılışı**

* **TIME:** Zaman / Saat
* **VALUE:** Değer / Karşılık
* *Açılımı:* **Time Value** (Zaman Değeri) -> Metin halindeki bir saatin Excel'deki gerçek ondalık sayısal karşılığını (günün yüzde kaçına denk geldiğini) bulduğu için bu ismi almıştır.

### 📝 **Açıklama** [TIMEVALUE](https://exceljet.net/functions/timevalue-function)

* Metin dizesi (text) olarak temsil edilen bir zamanı, Excel'in formüllerle, sıralamalarla ve özet tablolara (Pivot) doğrudan işleyebileceği **geçerli bir ondalık zaman değerine** dönüştürür.
* Örneğin; Excel `"18:00"` ifadesini sadece düz bir yazı olarak görürken, bu fonksiyon sayesinde onu arka planda günün %75'ini temsil eden `0.75` sayısına eşitler. Hücreyi "Zaman" formatına aldığında ise gerçek bir saate dönüşür.

#### **Not: 💡** - **Tarih Bilgisi Varsa Ne Olur?:** Eğer metnin içinde `"06.06.2026 12:00"` gibi hem tarih hem saat bilgisi varsa, fonksiyon tarih kısmını tamamen çöpe atar; sadece saat bilgisini cımbızla çekip ondalık sayıya çevirir.

* **Neden Önemli?:** Metin formatındaki saatleri birbirinden çıkararak "kaç saat fark var" diye hesaplayamazsın veya büyükten küçüğe kronolojik sıralayamazsın. `TIMEVALUE` bu engeli tamamen ortadan kaldırır.

#### **Dikkat: 🚨** - Girdiğin metin dizesi Excel tarafından geçerli bir zaman biçimi (AM/PM veya 24 saat esası) olarak algılanamazsa fonksiyon doğrudan `#VALUE!` hatası döndürür.

---

### 🔡 **Syntax**

```excel
TIMEVALUE(time_text)

```

---

### 📥 **Aldığı Değer & Parametre Detayları**

* **time_text:** Excel tarafından tanınabilir metin formatında yazılmış geçerli bir saat dizesi, tarih-saat birleşimi veya bu metni içeren hücre referansı.

---

### **↩️ Return Type:**

* **Ondalık Sayı (Float - 0 ile 1 arası):** Zamanın gün içindeki oranını temsil eden seri numarası karşılığı (Örn: 12:00 için `0.5`).
* *Not:* Sonucun saat gibi (Örn: `12:00:00`) görünmesi için hücre formatı "Zaman" (Time) yapılmalıdır.

---

### 🧪 **Kullanım (ÖrnekLer):**

* **24 Saatlik Metin Formatından Zaman Üretme:**
```excel
TIMEVALUE("12:00") // returns 0.5

```


*Açıklama: Metin olarak yazılmış günün tam ortasını (`12:00`) Excel'in arka plan matematiksel karşılığı olan **0.5** sayısına çevirir.*

---

* **AM/PM Metin Formatından Zaman Üretme:**
```excel
TIMEVALUE("12:00 PM") // returns 0.5

```


*Açıklama: PM (öğleden sonra) formatındaki metni algılar ve yine aynı şekilde günün yarısı olan **0.5** ondalık değerini döndürür.*

---

* **Akşam Saatini Ondalık Karşılığa Çevirme:**
```excel
TIMEVALUE("18:00") // returns 0.75

```


*Açıklama: Akşam saat 6'yı günün %75'i olarak hesaplar ve **0.75** değerini verir. Hücreyi zaman formatına aldığında `18:00:00` olarak görürsün.*

---

* **Hücre Referansı ve Tarih-Saat Birleşiminden Saat Çekme:**
```excel
TIMEVALUE(B5) 

```


*Açıklama: B5 hücresinde `"06.06.2026 15:30"` gibi metinsel bir veri varsa, tarihi siler ve sadece `15:30` saatine ait ondalık değeri (`0.64583` gibi) döndürür.*

---

Kanka, bu fonksiyonla birlikte zaman (`HOUR`, `MINUTE`, `SECOND`, `TIME`, `TIMEVALUE`) serisini de baştan sona, kurşun geçirmez bir rehber halinde tamamlamış olduk! Dışarıdan gelen verileri manipüle ederken bu temiz döküman senin hayatını kurtaracak.

Zaman ve Tarih blokları tamamen bittiğine göre, listende sırada hangi fonksiyon grubu var kanka? Metin fonksiyonları mı, istatistik mi, matematik mi? Gönder gelsin, hemen formatlayalım! 🚀