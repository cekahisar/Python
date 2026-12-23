-- Şirket bazında mhs kırılımını verir. Mhs=0 ise ack, 1 ise mkk, 2 ise skk olarak döner.

SELECT
    COALESCE(sirket_adi, 'GENEL TOPLAM') AS sirket_adi,
    acik,
    mkk,
    skk,
    -- tanimsiz,
    toplam
FROM (
    SELECT
        sirket_adi,
        SUM(CASE WHEN mhs = 0 THEN 1 ELSE 0 END) AS acik,
        SUM(CASE WHEN mhs = 1 THEN 1 ELSE 0 END) AS mkk,
        SUM(CASE WHEN mhs = 2 THEN 1 ELSE 0 END) AS skk,
        -- SUM(CASE WHEN mhs NOT IN (0, 1, 2) OR mhs IS NULL THEN 1 ELSE 0 END) AS tanimsiz,
        COUNT(*) AS toplam
    FROM dbs002.police p
    WHERE yil = YEAR(CURRENT_DATE())
      AND ay = MONTH(CURRENT_DATE())
      AND p.net_prim > 0
      -- AND (anabrans = 4 OR anabrans = 9)
    GROUP BY 1 WITH ROLLUP
) t
ORDER BY
    (sirket_adi IS NULL) ASC, -- GENEL TOPLAM satırını en alta sabitler
    acik DESC;         -- Açık adede göre sıralamak istersen acik_adet DESC yapabilirsin

-- Acik olan poliçeler biligilerini doner. Mhs=0 ise ack, 1 ise mkk, 2 ise skk olarak döner.

select p.sirket_adi ,p.police_no ,P.zeyl_no ,
a.anabransadi ,
a2.arabransaciklama ,
p.p_b ,h.mtipi ,p.brut_tutar ,p.tl_odenen ,round((p.tl_odenen / p.brut_tutar )*100,2) "odenen_%"
from dbs002.police p
left join dbs002.anabranslistesi a on a.id=p.anabrans
left join dbs002.hesapkart h on p.hes_kod =h.hes_kod
left join dbs002.arabrans a2 on a2.arabranskodu=p.arabrans
where true
-- and p.sirket_adi ='HDI SÝGORTA A.Þ.'
and  yil = year(current_date())
AND ay = month(current_date())
AND mhs = 0
AND p.net_prim > 0
group by 1,2,3

---


/*
 * Bir poli_id de üzerine birden fazla bodro nosu olabilir. poli_di ve bodro no üzerinden excel de tekilleştirmek gerek.(birden fazla tahsilrt var ama hepsi bir bodror da olabiliyor.)
 * Borç Kapama İptalin'de ki odemeleri gösterir.
 * Eğer odeme kumulatif ise. tahsilde kumulu verir. mahsup da münferid odeme çıkar.
 * iskonto odemelerini borç kapama iptalden yapıyoruz.Evrak no poliçe no olarak geçiyor.
 * 
 */

select 
case  p.tahsil_sekli 
when 1 then 'Nakit'
	WHEN 2 THEN 'Havale'
   WHEN 3 THEN 'Cek'
   WHEN 4 THEN 'Senet'
   WHEN 5 THEN 'Kredi Karti (POS)'
   WHEN 6 THEN 'Kredi Karti (M.ORD)'		   
   WHEN 9 THEN 'Iptal Police'		   
   WHEN 48 THEN 'Prim'	   
   WHEN 19 THEN 'Iskonto'		   
   WHEN 20 THEN 'Exchange'		   
   WHEN 91 THEN 'Devir'		   
   WHEN 93 THEN 'Mahsup Fisi'		   
   WHEN 94 THEN 'Gider Fisi'	
else p.tahsil_sekli  end tah_method,p.id ,
m.bordro_no ,
p.tl_tahsil,
p.tl_mahsup ,
p.tahsil_evrak evrak_no,m.tarih ,p.tahsil_aciklama 
from  dbs002.mahsup p
left join dbs002.mtahsilat m on p.tahsilat_id  = m.id 
where true -- and m.bordro_no is not null and m.evrak_no is not null
-- and m.yer = 7 # bazı kayıtlar gelmiyor mahsup fişi gelmedi.
and  p.poli_id ='3742243'


-- bir üstdeki sorgunun  gruplanmış hali.açıkalamsında var.
SELECT 
    p.poli_id,
    GROUP_CONCAT(DISTINCT m.bordro_no ORDER BY m.tarih SEPARATOR ', ') AS bordro_no,
    GROUP_CONCAT(DISTINCT
        CASE p.tahsil_sekli 
            WHEN 1 THEN 'Nakit'
            WHEN 2 THEN 'Havale'
            WHEN 3 THEN 'Cek'
            WHEN 4 THEN 'Senet'
            WHEN 5 THEN 'Kredi Karti (POS)'
            WHEN 6 THEN 'Kredi Karti (M.ORD)'
            WHEN 9 THEN 'Iptal Police'
            WHEN 48 THEN 'Prim'
            WHEN 19 THEN 'Iskonto'
            WHEN 20 THEN 'Exchange'
            WHEN 91 THEN 'Devir'
            WHEN 93 THEN 'Mahsup Fisi'
            WHEN 94 THEN 'Gider Fisi'
            ELSE CAST(p.tahsil_sekli AS CHAR)
        END SEPARATOR ', '
    ) AS tah_method,
    COUNT(p.id) AS islem_adet,
    GROUP_CONCAT(p.tl_tahsil ORDER BY m.tarih SEPARATOR ' - ') AS tl_tahsil,
GROUP_CONCAT(p.tl_mahsup ORDER BY m.tarih SEPARATOR ' - ') AS tl_mahsup,
GROUP_CONCAT(DISTINCT p.tahsil_evrak ORDER BY m.tarih SEPARATOR ', ') AS evrak_no,
    MAX(m.tarih) AS tarih,
    GROUP_CONCAT(DISTINCT p.tahsil_aciklama SEPARATOR ' | ') AS tahsil_aciklama
FROM dbs002.mahsup p
LEFT JOIN dbs002.mtahsilat m ON p.tahsilat_id = m.id 
WHERE p.poli_id IN ('3795178')
GROUP BY p.poli_id;


-- polisoftdan çektipimiz data da bodro da ekledik.ABORT
-- Bordloları verir poli_id üzerinde

select p.poli_id ,p.police_no police_p,p.zeyl_no zeyl_p,p.tecditno tecdit_p,
p.sirket_adi  sirket_p,p.hes_kod, p.anabrans brans,p.arabrans ,
p.tarih tarih_p,p.brut_tutar tutar_p,p.tl_odenen,p.tl_kalan ,p.iptalkodu,
case 
    when p.MHS=0 then 'ack'
    when p.MHS=1 then 'mkk'
    when p.MHS=2 then 'skk'
    else p.MHS
end mhs_p,b.bordro_no
from dbs002.police p
left join (select p.poli_id, m.bordro_no  
from  dbs002.mahsup p
left join dbs002.mtahsilat m on p.tahsilat_id  = m.id 
where true -- and m.bordro_no is not null and m.evrak_no is not null
and m.yer = 7
and p.tahsil_sekli = 6
and p.donem ='07-2026'
group by 1 having count(*)=1) as b on b.poli_id = p.poli_id 
where true
and p.net_prim > 0
and p.donem='07-2026'




-- önceki sorgusu

    query = f"""select p.poli_id ,p.police_no police_p,p.zeyl_no zeyl_p,p.tecditno tecdit_p,
                    p.sirket_adi  sirket_p,p.hes_kod, p.anabrans brans,p.arabrans ,
                    p.tarih tarih_p,p.brut_tutar tutar_p,p.tl_odenen,p.tl_kalan ,p.iptalkodu,
                    case 
                        when p.MHS=0 then 'ack'
                        when p.MHS=1 then 'mkk'
                        when p.MHS=2 then 'skk'
                        else p.MHS
                    end mhs_p
                    from dbs002.police p
                    where true
                    and p.net_prim > 0
                    and donem in ({formatli_liste})"""