# 📐 EXCEL REFERANS VE TABLO BAŞVURULARI REHBERİ

## 📊 BÖLÜM 1: DINAMIK TABLO REFERANSLARI (`Table[]` Mantığı)

- Excel'de dinamik tablolarla (`Ctrl + T`) çalışırken standart `A1:B10` başvuruları yerine **Yapılandırılmış Başvurular** kullanılır. Yazım kuralları formülün tablonun **içinde** veya **dışında** olmasına göre ikiye ayrılır.

### 🗺️ TABLO 1: Tablo Dışından veya Başka Sayfadan Veri Çekme (Dizi Mantığı)

> 💡 **Not:** Tablo dışından yapılan bu başvurular genellikle tek bir hücreyi değil, komple bir aralığı yani bir **"Dizi (Array)"** döndürür.

| Senaryo / Amaç | Yazım Kuralı (Sözdizimi) | Açıklama | Dönüş Tipi (Return) |
| --- | --- | --- | --- |
| **Tablo Başlıklarını Seçme** | `table1[#Headers]` | Tablodaki sadece kolon (sütun) adlarını seçer. | Dizi (Tek Satır) |
| **Sadece Veri Satırlarını Seçme** | `table1[#Data]` | Başlık ve toplam satırı hariç, tablodaki tüm ham veriyi seçer. | Dizi (Çok Satır) |
| **Tüm Tabloyu Seçme** | `table1[#All]` | Başlık satırı + Veri satırları + En alttaki Toplam satırını bir bütün olarak seçer. | Dizi (Tüm Tablo) |
| **Belirli Sütunun Sadece Verisi** | `table1[[#Data],[net_prim]]` | `net_prim` sütununda başlık ve toplam hariç sadece veri hücrelerini seçer. | Dizi (Tek Sütun) |
| **Tüm Sütunu Seçme (Varsayılan)** | `table1[net_prim]` | `net_prim` sütunundaki tüm veri satırlarını seçer. (En çok kullanılan pratik yöntemdir). | Dizi (Tek Sütun) |
| **Birden Fazla Sütunu Seçme** | `table1[[anabrans]:[arabrans]]` | `anabrans` sütunu ile `arabrans` sütunu arasında kalan tüm sütunları blok olarak seçer. | Dizi (Çok Sütun) |
| **Belirli Sütunun Başlığı** | `table1[[#Headers],[net_prim]]` | `net_prim` sütununun sadece en üstteki başlık hüresini seçer. | Tek Değer / Metin |
| **Toplam Satırını Seçme** | `table1[#Totals]` | Tablonun altındaki toplam satırını seçer (Eğer *Total Row* özelliği açıksa). | Dizi (Tek Satır) |
| **Sütunun Toplam Hücresi** | `table1[[#Totals],[net_prim]]` | `net_prim` sütununun altındaki toplam değerini veren tek hücreyi seçer. | Tek Değer / Sayı |

---

### 📥 TABLO 2: Tablo İçinde Formül Yazarken (Satır Bazlı Bağlam)

> 💡 **Not:** `@` işareti her zaman **"Bu Satır (This Row)"** demektir ve sadece tablonun kendi satır mekanizması içinde çalışır. Tablo dışına çıkıldığında "hangi satır?" bilinemeyeceği için `@` işareti hata verir.

| Senaryo / Amaç | Yazım Kuralı (Sözdizimi) | Açıklama | Dönüş Tipi (Return) |
| --- | --- | --- | --- |
| **O Satırdaki Tek Hücreyi Seçme** | `[@net_prim]` | Formülü yazdığın satırdaki `net_prim` değerini seçer. | Tek Değer |
| **O Satırdaki Başka Sütunu Seçme** | `[@sirket_adi]` | Formülün bulunduğu satır hizasındaki `sirket_adi` değerini çeker. | Tek Değer |
| **O Satırın Tamamını Seçme** | `table1[@]` | Formülün yazıldığı satırdaki tüm sütun hücrelerini yatay bir şerit olarak seçer. | Dizi (Tek Satır) |
| **O Satırda Birden Fazla Sütun** | `table1[@[anabrans]:[arabrans]]` | Bulunulan satırda, belirtilen iki sütun aralığındaki hücreleri seçer. | Dizi (Yatay Kesit) |
| **Dizi Yerine Tek Değere Zorlama** | `@table1[net_prim]` | Eski Excel mantığında, tüm sütun dizisini bulunulan satıra indirger. | Tek Değer |
| **Belirli Sütunun Başlığını Getirme** | `table1[[#Headers],[net_prim]]` | Satır içinde çalışırken bile en üstteki başlık hüresini sabit referans olarak verir. | Tek Değer |
| **Belirli Sütunun Toplamını Getirme** | `table1[[#Totals],[net_prim]]` | Satır içinde çalışırken bile en alttaki toplam hüresini sabit referans olarak verir. | Tek Değer |

> ⚠️ **Kritik Altın Kurallar:**
> * `table1[sütun]` ➔ **Dizi (Array)** üretir. Tablo yanında veya başka bir sayfada kullanıldığında hep koca bir aralık döndürür.
> * `[@sütun]` ➔ **Satır (Row)** bazlı çalışır, tek bir hücre getirir ve sadece tablo içinde çalışır.
> * Tablonun özel bölümlerine erişmek için `#Headers` (Başlıklar), `#Data` (Veriler) veya `#All` (Tümü) belirteçleri kullanılır.
> 
> 

---

---

## 🛠️ BÖLÜM 2: STANDART HÜCRE REFERANSLARI (A1 Mantığı ve F4 Sihri)

Standart Excel hücre referanslarında formülü sağa/sola veya aşağı/yukarı çekerken hücrenin kaymasını engellemek için **Dolar (`$`)** işareti kullanılır. `$` işareti Excel'de **"ÇİVİ"** demektir. Nereye çakılırsa orası kımıldayamaz. Klavyedeki `F4` tuşu bu çivileri otomatik çakar.

| Referans Tipi | Yazım Formu | F4 Kısayolu | Açıklama ve Davranış | Ne Zaman Kullanılır? |
| --- | --- | --- | --- | --- |
| **Göreli (Serbest)** | `A2` | Yok | Çivi yoktur. Formül sağa çekilirse `B2` olur, aşağı çekilirse `A3` olur. | Alt alta veya yan yana yapılan standart, bağımsız hesaplamalarda. |
| **Tam Mutlak (Sabit)** | `$A$2` | 1 Kez Bas | Hem sütuna hem satıra çivi çakılıdır. Formül nereye çekilirse çekilsin asla değişmez, hep `A2` hüresine bakar. | `VLOOKUP`/`XLOOKUP` arama aralıklarında veya sabit bir Döviz Kuru/KDV hücresiyle çalışırken. |
| **Satır Sabit (Karma)** | `A$2` | 2 Kez Bas | Sadece 2. satıra çivi çakılıdır. Formül aşağı çekilirse satır numarası değişmez (`2` kalır) ama sağa çekilirse `B$2`, `C$2` diye sütun kayar. | Ayların/Yılların yan yana dizildiği bir başlık satırını formüle dahil ederken. |
| **Sütun Sabit (Karma)** | `$A2` | 3 Kez Bas | Sadece A sütununa çivi çakılıdır. Formül sağa çekilirse sütun adı değişmez (`A` kalır) ama aşağı çekilirse `$A3`, `$A4` diye satır kayar. | İsimlerin veya kodların alt alta dizildiği bir sütunu, yandaki boş aylara doğru formül çekerken sabit tutmak için. |

---

## 🚀 BÖLÜM 3: SAYFALAR ARASI VE MODERN DİZİ REFERANSLARI

Aynı sayfayla sınırlı kalmayıp, sayfalar arası uzandığımız veya modern Excel motorunun gücünü kullandığımız özel senaryolar:

* **Başka Sayfadan Veri Çekme (`Sayfa2!A1`):** Sayfa adı ile hücre adresi arasına **ünlem (`!`)** işareti konur. `Sayfa2` içerisindeki `A1` hüresini temsil eder.
* **Boşluklu Sayfa İsimleri (`'Ham Veri'!A1`):** Eğer hedef sayfanın adında boşluk veya özel karakter varsa, Excel sayfa adını otomatik olarak **tek tırnak (`' '`)** içine alır.
* **Dinamik Dizi / Taşma Referansı (`C2#`):** Yeni nesil Excel'in zirvesidir. `C2` hüresinde yazan bir `FILTER`, `UNIQUE` veya `SORT` formülünün aşağıya doğru taşırdığı tüm verileri (`Spill aralığı`) tek seferde dinamik olarak seçmek için hücre adresinin sonuna **kare (`#`)** işareti konur.
* **3 Boyutlu (3D) Referans (`=SUM(Ocak:Aralık!A1)`):** *Pro Sigortacı Tüyosu.* "Ocak" sayfası ile "Aralık" sayfası arasında kalan (ve bu sayfalar dahil olan) tüm sekmelerin `A1` hücrelerindeki verileri tek seferde arkaya doğru delip geçerek toplar veya işler.

---
