SELECT
    dp.id, -- Dış poliçe benzersiz kayıt ID (pysdonem.epid / pyshareket.epid ile eşleşir)
    dp.heskod, -- Müşteri / cari hesap kodu (raw.hesapkart.hes_kod)
    dp.anabrans, -- Ana branş kodu
    dp.arabrans, -- Ara branş kodu
    dp.epoliceno, -- Eski / dış poliçe numarası
    dp.eyenilemeno, -- Eski / dış poliçe yenileme numarası
    dp.esirketkodu, -- Eski sigorta şirketi kodu
    dp.esirket, -- Eski sigorta şirketi adı
    dp.tarih, -- Kayıt tarihi
    dp.etanzim, -- Dış poliçe tanzim tarihi
    dp.ebaslama, -- Dış poliçe vade başlangıç tarihi
    dp.ebitis, -- Dış poliçe vade bitiş tarihi
    dp.sitarih, -- Son işlem tarihi (incremental çekim için)
    dp.sube, -- Şube kodu
    dp.temsilci, -- Sorumlu temsilci / personel kodu
    dp.tali, -- Tali / prodüktör kodu
    dp.kullanici, -- Kaydı oluşturan kullanıcı
    dp.grupkodu, -- Müşteri / poliçe grup kodu
    dp.ebrut_tl, -- Dış poliçe brüt prim tutarı (TL)
    dp.ebrut_dvz, -- Dış poliçe brüt prim tutarı (Döviz)
    dp.epb, -- Para birimi (TL, USD, EUR vb.)
    dp.plaka, -- Araç plaka numarası
    dp.ispozisyonu, -- İş pozisyon / süreç durumu kodu
    dp.oyer,   -- Önceki kayıt yeri (0: İç, 1: Dış)
    dp.oid,    -- Önceki kayıt ID
    dp.distip, -- Dış poliçe tipi
    dp.kanal   -- Satış / geliş kanalı kodu
FROM dispolice dp
WHERE  dp.tarih > '2025-12-31'
ORDER BY dp.id DESC;
