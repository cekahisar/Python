import smtplib
from datetime import date, datetime
from email.message import EmailMessage


import polars as pl
from utils import get_db_conn_dwh, gmail_smtp


# Polars ekran ayarları
pl.Config.set_tbl_cols(-1)
pl.Config.set_tbl_hide_column_data_types(True)
pl.Config.set_tbl_width_chars(153)
pl.Config.set_fmt_str_lengths(500)


SMTP_SERVER, SMTP_PORT, GMAIL_USER, GMAIL_APP_PASS = gmail_smtp()
# YONETIM_MAIL = "celalettin.karakoc@hisarsigorta.com"  # Canlıya alırken raporlama yazarsın
YONETIM_MAIL = "raporlama@hisarsigorta.com"  # Canlıya alırken raporlama yazarsın.

QUERY_DWH = """
    SELECT
        status          AS "Status",
        pbs_tipi        AS "PBS Tipi",
        sube            AS "Şube",
        policeno        AS "PoliçeNo",
        zeylno          AS "Zeyil",
        yenilemeno      AS "Tecdit",
        anabrans        AS "AnaBranş",
        sirket_adi      AS "Şirket",
        hes_kod         AS "HesKod",
        LEFT(unvan, 21) AS "Ünvan",
        kullanici_adi   AS "Kullanıcı",
        tali_adi        AS "TaliAdı",
        aciklama        AS "Tutar",
        kaynak          AS "Kaynak",
        tarih           AS "Tarih",
        update_time
    FROM reporting.dash_pbs_police dpp
    WHERE dpp.tarih = '{rapor_tarihi}'
      AND kaynak = 'Şube'
"""

QUERY_SUBE_INFO = """
    SELECT sube,  email -- 'celalettin.karakoc@hisarsigorta.com'
    FROM upload.sube_info si
    WHERE kaynak = 'Şube'
      AND email <> ''
      AND email IS NOT NULL
"""

TEST_MODE=False  # True: test modu, False: canlı mod

def send_mail(mail: str, subject: str, send_text: str, cc: str | None = None) -> None:
    if TEST_MODE:
        print(f"[TEST MODU] Mail gönderimi atlandı: {mail} | Konu: {subject}")
        return
    else:
        msg = EmailMessage()
        msg["From"] = GMAIL_USER
        msg["To"] = mail.replace(";", ",")
        if cc:
            msg["Cc"] = cc.replace(";", ",")
        msg["Subject"] = subject

        msg.set_content("Bu e-postayı görüntülemek için HTML görünümünü etkinleştirin.")
        msg.add_alternative(send_text, subtype="html")

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.login(GMAIL_USER, GMAIL_APP_PASS)
            smtp.send_message(msg)

def df_to_html(df: pl.DataFrame) -> str:
    th_style = "background:#f2f4f7;color:#111;padding:7px 12px;border:1px solid #d0d7de;text-align:left;font-weight:600;"
    headers = "".join(f"<th style='{th_style}'>{col}</th>" for col in df.columns)

    rows = []
    for i, row in enumerate(df.iter_rows(named=True)):
        bg = "#f9fafb" if i % 2 == 1 else "#ffffff"
        cells = []
        for val in row.values():
            if val is None:
                text, align = "-", "left"
            elif isinstance(val, float):
                text = f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                align = "right"
            elif isinstance(val, int):
                text = f"{val:,}".replace(",", ".")
                align = "right"
            else:
                text, align = str(val), "left"

            td_style = f"padding:6px 12px;border:1px solid #d0d7de;text-align:{align};"
            cells.append(f"<td style='{td_style}'>{text}</td>")
        rows.append(f"<tr style='background:{bg};'>{''.join(cells)}</tr>")

    return (
        "<table style='border-collapse:collapse;font-family:Arial,sans-serif;font-size:13px;color:#222;'>"
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )



def sube_rapor_gonder(df: pl.DataFrame, sube_mail_map: dict[str, str], rapor_tarihi: date) -> dict[str, str]:
    """Maili tanımlı tüm şubelere rapor gönderir; kaydı olmayan şubelere boş tablo gider."""
    mail_durum_map: dict[str, str] = {}

    for sube_adi, alici_mail in sorted(sube_mail_map.items()):
        df_sube_detay = df.filter(pl.col("Şube") == sube_adi).sort("Kullanıcı")
        adet = df_sube_detay.height
        tutar = round(float(df_sube_detay["Tutar"].sum() or 0.0), 2)

        print("*" * 75)
        try:
            if df_sube_detay.is_empty():
                df_kullanici_ozet = pl.DataFrame(
                    schema={
                        "Kullanıcı": pl.String,
                        "Üretim Adet": pl.Int64,
                        "Üretim Tutar": pl.Float64,
                        "İptal Adet": pl.Int64,
                        "İptal Tutar": pl.Float64,
                    }
                )
            else:
                df_kullanici_ozet = (
                    df_sube_detay
                    .group_by("Kullanıcı")
                    .agg([
                        (pl.col("PBS Tipi") == "Normal").sum().alias("Üretim Adet"),
                        pl.col("Tutar").filter(pl.col("PBS Tipi") == "Normal").sum().fill_null(0.0).round(2).alias("Üretim Tutar"),
                        (pl.col("PBS Tipi") == "İptal").sum().alias("İptal Adet"),
                        pl.col("Tutar").filter(pl.col("PBS Tipi") == "İptal").sum().fill_null(0.0).round(2).alias("İptal Tutar"),
                    ])
                    .sort("Üretim Tutar", descending=True)
                )

                df_kullanici_toplam = pl.DataFrame([{
                    "Kullanıcı": "TOPLAM",
                    "Üretim Adet": df_kullanici_ozet["Üretim Adet"].sum(),
                    "Üretim Tutar": round(float(df_kullanici_ozet["Üretim Tutar"].sum() or 0.0), 2),
                    "İptal Adet": df_kullanici_ozet["İptal Adet"].sum(),
                    "İptal Tutar": round(float(df_kullanici_ozet["İptal Tutar"].sum() or 0.0), 2),
                }])

                df_kullanici_ozet = pl.concat([df_kullanici_ozet, df_kullanici_toplam], how="vertical_relaxed")
            # print(df_sube_detay.head(5))
            mail_icerik = f"""
            <p style="font-family:Arial,sans-serif;font-size:13px;">Merhaba, <b>{sube_adi}</b> günlük PBS raporu aşağıdadır.</p>
            <h4 style="font-family:Arial,sans-serif;">Kullanıcı Bazlı Özet</h4>
            {df_to_html(df_kullanici_ozet)}
            <h4 style="font-family:Arial,sans-serif;margin-top:20px;">PBS Detay Listesi</h4>
            {df_to_html(df_sube_detay)}
            """

            send_mail(
                mail=alici_mail,
                subject=f"PBS Listesi - ({rapor_tarihi:%d.%m.%Y})",
                send_text=mail_icerik,
            )
            mail_durum = "+"
            print(f"[BAŞARILI]  {sube_adi:<25} | {adet:>3} adet | Tutar: {tutar:,.2f} | Alıcı: {alici_mail}")
        except Exception as e:
            mail_durum = f"- (Hata: {e})"
            print(f"[BAŞARISIZ] {sube_adi:<25} | {adet:>3} adet | Hata: {e}")

        mail_durum_map[sube_adi] = mail_durum

    print("*" * 75)
    return mail_durum_map


def yonetim_rapor_gonder(
    df: pl.DataFrame,
    mail_durum_map: dict[str, str],
    yonetim_mail: str,
    rapor_tarihi: date,
    cc: str | None = None,
) -> None:
    """Tüm şubelerin Üretim/İptal özetini (0 olanlar dahil) ve detay listesini yönetime gönderir."""
    try:
        df_subeler = pl.DataFrame({
            "Şube": list(mail_durum_map.keys()),
            "Mail Durumu": list(mail_durum_map.values()),
        })

        df_ozet = (
            df
            .group_by("Şube")
            .agg([
                (pl.col("PBS Tipi") == "Normal").sum().alias("Üretim Adet"),
                pl.col("Tutar").filter(pl.col("PBS Tipi") == "Normal").sum().fill_null(0.0).round(2).alias("Üretim Tutar"),
                (pl.col("PBS Tipi") == "İptal").sum().alias("İptal Adet"),
                pl.col("Tutar").filter(pl.col("PBS Tipi") == "İptal").sum().fill_null(0.0).round(2).alias("İptal Tutar"),
            ])
        )

        df_yonetim = (
            df_subeler
            .join(df_ozet, on="Şube", how="full", coalesce=True)
            .with_columns([
                pl.col("Üretim Adet").fill_null(0),
                pl.col("Üretim Tutar").fill_null(0.0),
                pl.col("İptal Adet").fill_null(0),
                pl.col("İptal Tutar").fill_null(0.0),
                pl.col("Mail Durumu").fill_null("- (Mail Yok)"),
            ])
            .select(["Şube", "Üretim Adet", "Üretim Tutar", "İptal Adet", "İptal Tutar", "Mail Durumu"])
            .sort(["Üretim Adet", "Üretim Tutar", "Şube"], descending=[True, True, False])
        )

        basarili_sube = sum(1 for v in mail_durum_map.values() if v == "+")
        df_toplam = pl.DataFrame([{
            "Şube": "GENEL TOPLAM",
            "Üretim Adet": df_yonetim["Üretim Adet"].sum(),
            "Üretim Tutar": round(float(df_yonetim["Üretim Tutar"].sum() or 0.0), 2),
            "İptal Adet": df_yonetim["İptal Adet"].sum(),
            "İptal Tutar": round(float(df_yonetim["İptal Tutar"].sum() or 0.0), 2),
            "Mail Durumu": f"{basarili_sube} / {len(mail_durum_map)}",
        }])

        df_yonetim_final = pl.concat([df_yonetim, df_toplam], how="vertical_relaxed")
        df_tum_detay = df.sort(["Şube", "Kullanıcı"])

        yonetim_html = f"""
        <p style="font-family:Arial,sans-serif;font-size:13px;">
            Merhaba,<br><br>
            PBS şube bazlı üretim özetleri, e-posta gönderim durumları ve PBS kayıt listesi aşağıda yer almaktadır.
        </p>
        <h4 style="font-family:Arial,sans-serif;">Şube Bazlı Üretim / İptal Özeti</h4>
        {df_to_html(df_yonetim_final)}
        <h4 style="font-family:Arial,sans-serif;margin-top:20px;">Tüm PBS Detay Listesi</h4>
        {df_to_html(df_tum_detay)}
        """

        send_mail(
            mail=yonetim_mail,
            subject=f"PBS Raporu ({rapor_tarihi:%d.%m.%Y})",
            send_text=yonetim_html,
            cc=cc,
        )
        print(f"[BAŞARILI]  {'YÖNETİM ÖZETİ':<25} | {df.height:>3} adet | Alıcı: {yonetim_mail}")
    except Exception as e:
        print(f"[BAŞARISIZ] {'YÖNETİM ÖZETİ':<25} | {df.height:>3} adet | Hata: {e}")
from datetime import date, datetime, timedelta

def main(rapor_tarihi: date | None = None) -> None:
    if rapor_tarihi is None:
        rapor_tarihi = date.today() - timedelta(days=1)

    query = QUERY_DWH.format(rapor_tarihi=rapor_tarihi.isoformat())  # 'YYYY-MM-DD'

    try:
        dwh_uri = get_db_conn_dwh()
        df = pl.read_database_uri(query=query, uri=dwh_uri, engine="connectorx")
        df_sube = pl.read_database_uri(query=QUERY_SUBE_INFO, uri=dwh_uri, engine="connectorx")
    except Exception as e:
        print(f"HATA: Veritabanından veri çekilemedi -> {e}")
        raise SystemExit(1)

    if df.is_empty():
        print(f"HATA: {rapor_tarihi:%d.%m.%Y} tarihine ait veri bulunamadı, mail gönderimi iptal edildi.")
        raise SystemExit(1)

    son_guncelleme = df["update_time"].max()
    if not isinstance(son_guncelleme, datetime) or son_guncelleme.date() != date.today():
        print(f"HATA: Tablo bugün güncellenmemiş! Son güncelleme: {son_guncelleme}")
        raise SystemExit(1)

    df = df.drop("update_time")

    print("=" * 75)
    # print(f"ÇALIŞMA ZAMANI : {datetime.now():%d.%m.%Y %H:%M:%S}")
    print(f"RAPOR TARİHİ   : {rapor_tarihi:%d.%m.%Y} Tarihli Kayıtlar iletilecek.")
    print(f"TOPLAM VERİ    : {df.height} satır | {df['Şube'].n_unique()} şube")
    print("=" * 75)

    sube_mail_map = dict(df_sube.iter_rows())
    mail_durum_map = sube_rapor_gonder(df, sube_mail_map, rapor_tarihi)
    yonetim_rapor_gonder(df, mail_durum_map, yonetim_mail=YONETIM_MAIL, rapor_tarihi=rapor_tarihi)


if __name__ == "__main__":
    main()                          # Varsayılan: dün (current_date - 1)
    # main(date(2026, 11, 20))      # İstersen geçmiş bir günü tek satırda gönder