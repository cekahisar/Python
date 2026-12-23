## İptal kapama süreci.
- sağ tık -Poliçeye kapanmamış tahsilatlar -
- açılan menude   kayıt şekli [İptal Poliçe]
- Kayıt tarihi tıklanır. ve bas ve  bit tar verilir.
- tl mahsup 0 olanlar kapatılır. 
- İlgili kaydın üzerine tıklanır. veşirketden karta iade denir.
- hesap tipi seçilmeyecek.



# Sfs

# Vizyoneks
- Vhv
- Şeker
- Referans
- Unico
- Neova
- Eureko



# Ada
- Doğa
- Koru






|sirket_kodu  |sirket_adi                 |
|-------------|---------------------------|
|320 000008   |AK SİGORTA                 |
|320 000010   |ALLIANZ SİGORTA            |
|320 000001   |ANADOLU SİGORTA A.Ş        |
|320.01.18.006|ANKARA SİGORTA A.Ş.        |
|320.01.18.025|ATLAS MUTUEL SİGORTA A.Ş   |
|320.01.29.004|AVEON GLOBAL SİGORTA A.Ş   |
|320 000024   |AXA SİGORTA                |
|320.01.29.008|CORPUS SİGORTA A.Ş         |
|320.01.18.002|DOĞA SİGORTA               |
|320 000102   |EUREKO SİGORTA A.Ş         |
|320 000006   |GIG SİGORTA                |
|320 000036   |HDI SİGORTA A.Ş.           |
|320.01.29.002|HEPİYİ SİGORTA A.Ş.        |
|320.01.18.019|KORU SİGORTA A.Ş.          |
|320.01.29.006|MAGDEBURGER SİGORTA A.Ş    |
|320 000026   |MAPFRE SİGORTA A.Ş         |
|320 000020   |NEOVA SİGORTA              |
|320.01.18.014|QUİCK SİGORTA              |
|320 000034   |RAY SİGORTA AŞ             |
|320.01.29.014|REFERANS SİGORTA A.Ş       |
|320 000018   |SOMPO JAPAN SİGORTA        |
|320.01.18.012|TÜRK NİPPON SİGORTA        |
|320 000016   |TÜRKİYE  SİGORTA           |
|320.01.29.012|TÜRKİYE KATILIM SİGORTA A.Ş|
|320.01.18.010|UNİCO SİGORTA              |
|320.01.18.008|VHV ALLGEMEINE SİGORTA A.Ş.|
|320.01.18.021|ZURİCH SİGORTA             |
|320.01.18.023|ŞEKER SİGORTA              |







(ts.sirket_adi = 'NEOVA SİGORTA' AND ts.police_no = mp.police_no AND ts.tutar = mp.brut_tutar)
        OR         
        (ts.sirket_adi = 'TÜRKİYE  SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
        or
        (ts.sirket_adi = 'SOMPO JAPAN SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
        or
        (ts.sirket_adi = 'ANKARA SİGORTA A.Ş.' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
        or
        (ts.sirket_adi = 'RAY SİGORTA AŞ' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
        or        
        (ts.sirket_adi = 'AXA SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no)
        or
        (ts.sirket_adi = 'QUİCK SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
   		or
   		(ts.sirket_adi='HEPİYİ SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
		or
		(ts.sirket_adi='TÜRKİYE KATILIM SİGORTA A.Ş' AND ts.police_no = mp.police_no  and ts.tarih=mp.tarih)
		or
		(ts.sirket_adi='CORPUS SİGORTA A.Ş' AND ts.police_no = mp.police_no  and ts.tarih=mp.tarih)
		or
		(ts.sirket_adi='ALLIANZ SİGORTA'  AND ts.police_no = mp.police_no  and ts.tutar=mp.brut_tutar)
		or
		(ts.sirket_adi='TÜRK NİPPON SİGORTA' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no AND ts.tecdit_no = mp.tecditno)
    	or
		(ts.sirket_adi='MAPFRE SİGORTA A.Ş' AND ts.police_no = mp.police_no AND ts.zeyl_no = mp.zeyl_no )
		)

![1793968543349](./.README/1793968543349.png)
---



--   Hisar pro daki ilekrin listesi
SELECT
    i.id AS issue_id,
    p.name AS proje_adi,
    t.name AS tip,
    s.name AS durum,
    e.name AS oncelik,
    i.subject AS konu,
    CONCAT(u_author.firstname, ' ', u_author.lastname) AS olusturan,
    CONCAT(u_assign.firstname, ' ', u_assign.lastname) AS atanan,
    i.created_on,
    i.closed_on
FROM issues i
INNER JOIN projects p ON p.id = i.project_id
INNER JOIN trackers t ON t.id = i.tracker_id
INNER JOIN issue_statuses s ON s.id = i.status_id
LEFT JOIN enumerations e ON e.id = i.priority_id AND e.type = 'IssuePriority'
LEFT JOIN users u_author ON u_author.id = i.author_id
LEFT JOIN users u_assign ON u_assign.id = i.assigned_to_id
WHERE  true 
-- and s.is_closed = TRUE
order by i.id DESC
-- Sadece açık işler (PostgreSQL'de FALSE)



-- ŞKK LİSTESİ VE DETAYI

WITH ozel_alanlar AS (
    SELECT
        cv.customized_id AS issue_id,
        MAX(CASE WHEN cv.custom_field_id = 1  THEN cv.value END) AS tc_vkn_pasaport,
        MAX(CASE WHEN cv.custom_field_id = 2  THEN cv.value END) AS sigorta_sirketi,
        MAX(CASE WHEN cv.custom_field_id = 5  THEN cv.value END) AS tutar,
        MAX(CASE WHEN cv.custom_field_id = 6  THEN cv.value END) AS odeme_sekli,
        MAX(CASE WHEN cv.custom_field_id = 7  THEN cv.value END) AS odeme_vadesi,
        MAX(CASE WHEN cv.custom_field_id = 8  THEN cv.value END) AS brans,
        MAX(CASE WHEN cv.custom_field_id = 10 THEN cv.value END) AS polisoft_kaydi,
        MAX(CASE WHEN cv.custom_field_id = 11 THEN cv.value END) AS teklif_no,
        MAX(CASE WHEN cv.custom_field_id = 12 THEN cv.value END) AS tahsilat_tamamlandi,
        MAX(CASE WHEN cv.custom_field_id = 15 THEN cv.value END) AS aciklama,
        MAX(CASE WHEN cv.custom_field_id = 94 THEN cv.value END) as police_no,
        MAX(CASE WHEN cv.custom_field_id = 95 THEN cv.value END) AS zeyil_no
    FROM public.custom_values cv
    WHERE cv.customized_type = 'Issue'
      -- AND cv.custom_field_id IN (1, 2, 5, 6, 7, 8, 10, 11, 12, 15, 94, 95)
    GROUP BY cv.customized_id
)
SELECT
    i.id AS issue_id,
    p.name AS proje_adi,
    t.name AS tip,
    s.name AS durum,
    e.name AS oncelik,
    i.subject AS konu,
    -- Özel alanlar
    oa.tc_vkn_pasaport,
    oa.sigorta_sirketi,
    oa.tutar,
    oa.odeme_sekli,
    oa.odeme_vadesi,
    oa.brans,
    oa.polisoft_kaydi,
    oa.teklif_no,
    CASE 
        WHEN oa.tahsilat_tamamlandi = '1' THEN 'Evet'
        WHEN oa.tahsilat_tamamlandi = '0' THEN 'Hayır'
        ELSE oa.tahsilat_tamamlandi 
    END AS tahsilat_tamamlandi_mi,
    oa.aciklama,
    oa.police_no,
    oa.zeyil_no,
    -- Kullanıcı ve tarih bilgileri
    CONCAT(u_author.firstname, ' ', u_author.lastname) AS olusturan,
    CONCAT(u_assign.firstname, ' ', u_assign.lastname) AS atanan,
    i.created_on,
    i.closed_on
FROM issues i
INNER JOIN projects p ON p.id = i.project_id
INNER JOIN trackers t ON t.id = i.tracker_id
INNER JOIN issue_statuses s ON s.id = i.status_id
LEFT JOIN enumerations e ON e.id = i.priority_id AND e.type = 'IssuePriority'
LEFT JOIN users u_author ON u_author.id = i.author_id
LEFT JOIN users u_assign ON u_assign.id = i.assigned_to_id
LEFT JOIN ozel_alanlar oa ON oa.issue_id = i.id
WHERE true
and t.name = 'ŞKK'
AND s.is_closed = true --SADECE ONAYLILARI VERİR
AND i.created_on >= date_trunc('month', current_date - interval '1 month')
AND i.created_on <  date_trunc('month', current_date)
ORDER BY i.id DESC;



