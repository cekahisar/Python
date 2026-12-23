import pandas as pd
from sqlalchemy import create_engine
import os


# ### FONKSİYONLAR VE TANIMLAMALAR

skk = ['425669******4485', '547287******7669']
skk1 = ['42566950****4485', '54728700****7669']
skk2 = ['425669********85', '547287********69']
skk3 = ['4256********4485', '5472********7669']


def duzenleme(df1, sirket, kk):
    eksik_kolon = list(set(['hes_ad', 'zeyil_no', 'tarife', 'durum']) - set(df1.columns.to_list()))
    for kol in eksik_kolon:
        if kol == 'zeyil_no':
            df1[kol] = 0
        else:
            df1[kol] = ''
    df1['sirket_adi'] = sirket
    df1.police_no = df1.police_no.astype(str)
    df1.zeyil_no = df1.zeyil_no.astype(int)
    df1.tutar = df1.tutar.astype(float)
    df1['poli'] = df1.police_no + '-' + df1.zeyil_no.astype(str)
    df1['ktipi'] = 'MKK'
    df1.loc[df1.durum == 'Mail Order', 'ktipi'] = 'MO'
    df1.loc[df1.kk_no.isin(kk), 'ktipi'] = 'ŞKK'
    df1.tah_tarih = pd.to_datetime(df1.tah_tarih, dayfirst=True)
    df1 = df1[['hes_ad', 'sirket_adi', 'police_no', 'zeyil_no', 'poli', 'tarife', 'kk_no', 'ktipi', 'tah_tarih', 'tutar']]
    return df1


def vizyoneks(rapor, sirket, kk):
    df = pd.read_excel('kart_rapor/{}.xlsx'.format(rapor), usecols=['ACENTE', 'GİRİŞ TARİHİ', 'POLİÇE NO', 'KREDİ KARTI NO', 'TUTAR', 'DURUM', 'SİGORTALI ADI'],
                        dtype={'POLİÇE NO': str, 'TUTAR': float})
    df = df[pd.to_numeric(df['ACENTE'], errors='coerce').notnull()]
    df = df[(df.DURUM == 'Bloke') | (df.DURUM == 'Ödendi')]
    df.rename(columns={'GİRİŞ TARİHİ': 'tah_tarih', 'POLİÇE NO': 'police_no', 'KREDİ KARTI NO': 'kk_no', 'TUTAR': 'tutar', 
                         'DURUM': 'durum', 'SİGORTALI ADI': 'hes_ad', 'ZEYİL': 'zeyil_no'}, inplace=True)
    df1 = duzenleme(df, sirket, kk)
    return df1


def ada(rapor, sirket, kk):
    df = pd.read_excel('kart_rapor/{}.xlsx'.format(rapor), usecols=['Branş', 'Poliçe No', 'Zeyil No', 'İpt/Kay', 'Sigortalı Adı',
                                                                    'Sigortalı Soyadı', 'İşlem Tarihi', 'Tutar', 'Kart No'],
                        dtype={'Poliçe No': str})
    df['Zeyil No'].fillna(0, inplace=True)
    df = df[df['İpt/Kay'] == 'K']
    df['hes_ad'] = df['Sigortalı Adı'] + ' ' + df['Sigortalı Soyadı']
    df.rename(columns={'Branş': 'tarife', 'Poliçe No': 'police_no', 'Zeyil No': 'zeyil_no', 'İşlem Tarihi': 'tah_tarih', 
                       'Tutar': 'tutar', 'Kart No': 'kk_no'}, inplace=True)
    df.kk_no = df.kk_no.str.replace(' ', '')
    df.tutar = df.tutar.str.replace('.', '')
    df.tutar = df.tutar.str.replace(',', '.')

    df1 = duzenleme(df, sirket, kk)
    return df1


def sfs(rapor, kolon, sirket, kk):
    df = pd.read_excel('kart_rapor/{}'.format(rapor))
    df = df[df.loc[df[kolon] == 'Taksit'].index[0]:]
    df.rename(columns=df.iloc[0], inplace=True)
    df = df[pd.to_numeric(df['Taksit'], errors='coerce').notnull()]
    if rapor == 'gulf_pos.xls':
        df['Miktar'] = df.iloc[:, 12]
    elif rapor == 'ray_pos.xlsx':
        df['Miktar'] = df.iloc[:, 17]
        df['Z.'] = df.iloc[:, 37]
    elif rapor == 'nippon_pos.xls':
        df['Miktar'] = df.iloc[:, 14]
    df.rename(columns={'Kredi Kartı No': 'kk_no', 'Miktar': 'tutar', 'Müşteri Adı': 'hes_ad', 'Poliçe No': 'police_no',
                       'Giriş': 'tah_tarih', 'Giriş ': 'tah_tarih', 'Z.': 'zeyil_no', 'Ürün': 'tarife', 'Durum': 'durum'}, inplace=True)
    df.kk_no = df.kk_no.str.replace(' ', '')
    if rapor == 'ray_pos.xlsx':
        df.tutar = df.tutar.str.replace(',', '')
            
    df1 = duzenleme(df, sirket, kk)
    return df1


def ak_sigorta(rapor, kolon, tahsilat, sil, tarife, tip):
    df = pd.read_excel('kart_rapor/{}.xlsx'.format(rapor))
    df = df[df.loc[df[kolon] == 'Kredi Kart No'].index[0]:]
    df.rename(columns=df.iloc[0], inplace=True)
    df.drop(sil, axis=0, inplace=True)
    df = df[df[tahsilat].notna()]
    df.rename(columns={'Musteri Ad Soyad': 'hes_ad', 'Police': 'police_no', tarife: 'tarife', 
                       'Kredi Kart No': 'kk_no', tahsilat: 'tah_tarih', 'Tutar': 'tutar'}, inplace=True)
    df['zeyil_no'] = 0
    df['durum'] = tip

    ak_kk = duzenleme(df, 'AK SİGORTA', skk)
    return ak_kk


# ### AK SİGORTA

# Zeyl Numarası gelmiyor raporda. Mail order ve sanal pos raporu iki ayrı rapor. Bunlar birleştiriliyor.

ak_mo = ak_sigorta('ak_mo', 'Unnamed: 9', 'Tahsil Trh.', 3, 'Trf\nKod', 'Mail Order')
ak_pos = ak_sigorta('ak_pos', 'Unnamed: 8', 'Tahsil  Trh', 4, 'Trf Dm\nKod', 'MKK')
ak_kk = pd.concat([ak_mo, ak_pos], ignore_index=True)


# ### ALLIANZ SİGORTA

# Kart raporu önce masaüstüne kaydedilip sonra farklı kaydetme seçeneği ile nihai klasöre kaydediliyor.
# Poliçe numarası düzenlenmesi gerekiyor.
# Mail order detayı yok.

allianz_kk = pd.read_excel('kart_rapor/allianz_pos.xlsx', usecols=['ZEYİL', 'YENİ POLİÇE NO', 'SİGORTA ETTİREN', 
                                                                   'KREDİ KART NO', 'TUTAR', 'VADE TARİHİ'],
                            dtype={'TUTAR': float, 'YENİ POLİÇE NO': str})
allianz_kk.rename(columns={'ZEYİL': 'zeyil_no', 'YENİ POLİÇE NO': 'police_no', 'KREDİ KART NO': 'kk_no', 'VADE TARİHİ': 'tah_tarih',
                            'TUTAR': 'tutar', 'SİGORTA ETTİREN': 'hes_ad'}, inplace=True)
allianz_kk['zeyil_no'].fillna(0, inplace=True)
allianz_kk.police_no = allianz_kk.police_no.str[6:-1]

allianz_kk = duzenleme(allianz_kk, 'ALLIANZ SİGORTA', skk)


# ### ANADOLU SİGORTA

# Poliçe ve zeyil numaraları "Hesap Numarası" altında birleşik olarak geliyor.
# Mail order detayı var

anadolu_kk = pd.read_excel('kart_rapor/anadolu_pos.xlsx', usecols=['İşlem Tarihi', 'Hesap Numarası', 'Poliçe Türü', 'Müşteri Ad Soyad / Ünvan',
                                                                    'İşlem Tipi', 'Kredi Kartı Numarası', 'Tutar (TL)'],
                            dtype={'Hesap Numarası': str, 'Tutar (TL)': float})
anadolu_kk['police_no'] = anadolu_kk['Hesap Numarası'].str.split('/').str[0]
anadolu_kk['zeyil_no'] = anadolu_kk['Hesap Numarası'].str.split('/').str[2]
anadolu_kk.zeyil_no.fillna(0, inplace=True)
anadolu_kk['Kredi Kartı Numarası'] = anadolu_kk['Kredi Kartı Numarası'].str.replace(' ', '')
anadolu_kk.rename(columns={'İşlem Tarihi': 'tah_tarih', 'Poliçe Türü': 'tarife', 'Müşteri Ad Soyad / Ünvan': 'hes_ad', 
                            'Kredi Kartı Numarası': 'kk_no', 'Tutar (TL)': 'tutar', 'İşlem Tipi':'durum'}, inplace=True)

anadolu_kk = duzenleme(anadolu_kk, 'ANADOLU SİGORTA A.Ş', skk1)


# ### ANKARA SİGORTA

# SFS sistemi
# Bir defa excel açılmazsa pandas okuyamıyor.
# Taksit kolonu rapordan rapora değişiklik gösterebiliyor.
# Miktar kolonu ile verisi bazen kayıyor, Böyle bir şey varsa düzeltilecek.
# Tutarların formatı düzgün değil o yüzden önce string yapıp sonra 100'e bölerek normalleştirdim.

ankara_kk = sfs('ankara_pos.xls', 'Unnamed: 28', 'ANKARA SİGORTA A.Ş.', skk2)


# ### GULF SİGORTA

gulf_kk = sfs('gulf_pos.xls', 'Unnamed: 25', 'GULF SİGORTA', skk)


# ### QUICK SİGORTA

quick_kk = sfs('quick_pos.xls', 'Unnamed: 27', 'QUİCK SİGORTA', skk2)


# ### RAY SİGORTA

ray_kk = sfs('ray_pos.xlsx', 'Unnamed: 41', 'RAY SİGORTA AŞ', skk)


# ### TÜRK NIPPON SİGORTA

nippon_kk = sfs('nippon_pos.xls', 'Unnamed: 27', 'TÜRK NİPPON SİGORTA', skk2)


# ### ATLAS SİGORTA

atlas_kk = vizyoneks('atlas_pos', 'ATLAS MUTUEL SİGORTA A.Ş', skk)


# ### AXA SİGORTA

# Sağlık ve elementer branşı için iki ayrı rapor alınıyor. Sağlık için alınan kart raporu sadece Excel 2013 ile açıldığı için uzak masa üstündeki excel ile farklı kaydederek tekrar kendi bilgisayarımıza alıyoruz.

axa_kk = pd.read_excel('kart_rapor/axa_pos.xls')
axa_kk = axa_kk[axa_kk.loc[axa_kk['Unnamed: 2'] == 'BÖLGE'].index[0]:]
axa_kk.rename(columns=axa_kk.iloc[0], inplace=True)
axa_kk.drop(2, axis=0, inplace=True)
axa_kk.rename(columns={' POLİÇE NO': 'police_no', 'ZEYL': 'zeyil_no', 'SİGORTALI ADI': 'hes_ad', 'İŞLM TAR.': 'tah_tarih',
                        'TAH .TUTAR (TL)': 'tutar', 'BELGE NO': 'kk_no'}, inplace=True)
axa_kk = axa_kk[pd.to_numeric(axa_kk['BÖLGE'], errors='coerce').notnull()]
axa_kk.kk_no = axa_kk.kk_no.str.replace('X', '*')

axa_kk = duzenleme(axa_kk, 'AXA SİGORTA', skk)

# SAĞLIK KART RAPORU

axa_saglik_kk = pd.read_excel('kart_rapor/axa_saglik_pos.xlsx')
axa_saglik_kk = axa_saglik_kk[axa_saglik_kk.loc[axa_saglik_kk['Unnamed: 6'] == 'YENİLEME NO'].index[0]:]
axa_saglik_kk.rename(columns=axa_saglik_kk.iloc[0], inplace=True)
axa_saglik_kk.drop(3, axis=0, inplace=True)
axa_saglik_kk.rename(columns={'POLİÇE NO': 'police_no', 'KART BİLGİSİ': 'kk_no', 'TUTAR TL': 'tutar', 'PROVİZYON TARİHİ': 'tah_tarih',
                                'ÜRÜN NO': 'tarife'}, inplace=True)
axa_saglik_kk = axa_saglik_kk[(axa_saglik_kk['PROVİZYON DURUMU'] == 'Provizyon alındı') | (axa_saglik_kk['PROVİZYON DURUMU'] == 'Kart provizyon işlemi başarılı')]
axa_saglik_kk['zeyil_no'] = 0
axa_saglik_kk.kk_no = axa_saglik_kk.kk_no.str.replace('X', '*')
axa_saglik_kk.kk_no = axa_saglik_kk.kk_no.str.replace(' ', '')
axa_saglik_kk.kk_no = axa_saglik_kk.kk_no.str[:16]

axa_saglik_kk = duzenleme(axa_saglik_kk, 'AXA SİGORTA', skk3)

axa_kk = pd.concat([axa_kk, axa_saglik_kk], ignore_index=True)


# ### DOĞA SİGORTA

# Tutar kolonu string olarak geliyor. Bu kolonun düzenlenmesi gerekiyor.
# İptal ve kayıt beraber geliyor. İptalleri filtrelemek gerekiyor.

doga_kk = ada('doga_pos', 'DOĞA SİGORTA', skk3)

# ### KORU SİGORTA

koru_kk = ada('koru_pos', 'KORU SİGORTA A.Ş.', skk3)


# ### DUBAI SİGORTA

dubai_kk = vizyoneks('dubai_pos', 'DUBAİ STAR SİGORTA A.Ş', skk)


# ### GROUPAMA SİGORTA

groupama_kk = vizyoneks('groupama_pos', 'GROUPAMA SİGORTA A.Ş.', skk)


# ### UNICO SİGORTA

unico_kk = vizyoneks('unico_pos', 'UNİCO SİGORTA', skk)


# ### MAPFRE SİGORTA

# CSV dosyası olarak indiriliyor, farklı kaydet seçilerek xlsx formata çevriliyor.
# Kredi kartı numarasının düzenlenmesi gerekiyor. Soldan 16 karakter seçilerek yapıldı

mapfre_kk = pd.read_excel('kart_rapor/mapfre_pos.xlsx')
mapfre_kk = mapfre_kk[mapfre_kk.loc[mapfre_kk['Unnamed: 4'] == 'TAHSİLAT/ÖDEME'].index[0]:]
mapfre_kk.rename(columns=mapfre_kk.iloc[0], inplace=True)
mapfre_kk = mapfre_kk[pd.to_numeric(mapfre_kk['TAHSİLAT/ÖDEME'], errors='coerce').notnull()]
mapfre_kk.rename(columns={'BELGE TUTARI TL': 'tutar', 'BELGE NO': 'kk_no', 'HAREKET TAR': 'tah_tarih', 'BRANŞ': 'tarife', 
                          'POLİÇE NO': 'police_no', 'ZEYİL NO': 'zeyil_no', 'SİGORTA ETTİREN ADI': 'hes_ad'}, inplace=True)
mapfre_kk.kk_no = mapfre_kk.kk_no.str[:16]

mapfre_kk = duzenleme(mapfre_kk, 'MAPFRE SİGORTA A.Ş', skk)


# ### NEOVA SİGORTA

# CSV dosyası olarak indiriliyor, farklı kaydet seçilerek xlsx formata çevriliyor.
# Vizyoneks ekranı ama kart raporu farklı, o yüzden vizyoneks fonksiyonu ile yürümüyor.

neova_kk = pd.read_excel('kart_rapor/neova_pos.xlsx', usecols=['CARI_POL_NO', 'TUTAR', 'SIGORTALI_AD_SOYAD', 'KART_NUMARASI', 'TARIH'],
                         dtype={'TUTAR': float, 'CARI_POL_NO': str})
neova_kk.rename(columns={'CARI_POL_NO': 'police_no', 'TUTAR': 'tutar', 'SIGORTALI_AD_SOYAD': 'hes_ad', 
                         'KART_NUMARASI': 'kk_no', 'TARIH': 'tah_tarih'}, inplace=True)

neova_kk = duzenleme(neova_kk, 'NEOVA SİGORTA', skk3)


# ### ŞEKER SİGORTA

seker_kk = pd.read_excel('kart_rapor/seker_pos.xls')
seker_kk = seker_kk[seker_kk.loc[seker_kk['Unnamed: 2'] == 'URUN KODU'].index[0]:]
seker_kk.rename(columns=seker_kk.iloc[0], inplace=True)
seker_kk = seker_kk[pd.to_numeric(seker_kk['URUN KODU'], errors='coerce').notnull()]
seker_kk.rename(columns={'POLICE NO': 'police_no', 'URUN KODU':'tarife', 'KART NO': 'kk_no', 'KART SAHİBİ': 'hes_ad', 
                         'TAHSIL TARIHI': 'tah_tarih', 'TUTAR': 'tutar'}, inplace=True)
seker_kk.kk_no = seker_kk.kk_no.str[:6] + '******' + seker_kk.kk_no.str[-4:]
seker_kk['zeyil_no'] = seker_kk.police_no.str.split('/').str[2]
seker_kk.police_no = seker_kk.police_no.str.split('/').str[0]

seker_kk = duzenleme(seker_kk, 'ŞEKER SİGORTA', skk)


# ### SOMPO SİGORTA

sompo_kk = pd.read_excel('kart_rapor/sompo_pos.xlsx')
sompo_kk = sompo_kk[sompo_kk.loc[sompo_kk['Unnamed: 26'] == 'Zeyil No'].index[0]:]
sompo_kk.rename(columns=sompo_kk.iloc[0], inplace=True)
sompo_kk = sompo_kk[pd.to_numeric(sompo_kk['Zeyil No'], errors='coerce').notnull()]
sompo_kk.rename(columns={'Giriş Tarihi': 'tah_tarih', 'Kredi Kartı No': 'kk_no', 'Tutar': 'tutar', 'Ödeme Şekli': 'durum',
                         'Ürün': 'tarife', 'Poliçe No': 'police_no', 'Zeyil No': 'zeyil_no', 'Sigortalı Adı': 'hes_ad'}, inplace=True)
sompo_kk.kk_no = sompo_kk.kk_no.str[:6] + '******' + sompo_kk.kk_no.str[-4:]

sompo_kk = duzenleme(sompo_kk, 'SOMPO JAPAN SİGORTA', skk)


# ### ZURICH SİGORTA

zurich_kk = pd.read_excel('kart_rapor/zurich_pos.xlsx', usecols=['POLİÇE NO', 'ZEYL NO', 'KART NO', 'BORÇLU', 'İŞLEM TARİH', 'TUTAR'],
                          dtype={'POLİÇE NO': str, 'TUTAR': float})
zurich_kk.rename(columns={'POLİÇE NO': 'police_no', 'ZEYL NO': 'zeyil_no', 'KART NO': 'kk_no', 'BORÇLU': 'hes_ad', 'İŞLEM TARİH': 'tah_tarih', 'TUTAR': 'tutar'}, inplace=True)

zurich_kk = duzenleme(zurich_kk, 'ZURİCH SİGORTA', skk3)


# ### TÜRKİYE SİGORTA

turkiye_kk = pd.read_excel('kart_rapor/turkiye_pos.xls')
turkiye_kk = turkiye_kk[turkiye_kk.loc[turkiye_kk['Unnamed: 19'] == 'Zeyil No'].index[0]:]
turkiye_kk.rename(columns=turkiye_kk.iloc[0], inplace=True)
turkiye_kk = turkiye_kk[pd.to_numeric(turkiye_kk['Zeyil No'], errors='coerce').notnull()]
turkiye_kk.rename(columns={'Provizyon ': 'durum', 'Kredi Kartı No': 'kk_no', 'Çekim Tarihi': 'tah_tarih', 'Tutar': 'tutar', 'Sigortalı': 'hes_ad',
                            'Poliçe No': 'police_no', 'Zeyil No': 'zeyil_no'}, inplace=True)

turkiye_kk = duzenleme(turkiye_kk, 'TÜRKİYE  SİGORTA', skk)


# ### VERİYİ YÜKLEME

uid = os.environ['PGUID']
pwd = os.environ['PGPASS']
db = os.environ['F9DB']
server = os.environ['F9_RAPOR_SERVER']
port = 5432


def load_data(df, tbl):
    try:
        rows_imported = 0
        engine = create_engine(f"postgresql://{uid}:{pwd}@{server}:{port}/{db}")
        print(f'importing rows {rows_imported} to {rows_imported + len(df)}... for table {tbl}')
        df.to_sql(f'{tbl}', engine, if_exists='append', index=False)
        rows_imported += len(df)
        print("Data imported successful")
    except Exception as e:
        print("Data load error: " + str(e))


data = pd.concat([ak_kk, anadolu_kk, allianz_kk, ankara_kk, gulf_kk, quick_kk, ray_kk, nippon_kk, atlas_kk, axa_kk, doga_kk, 
                  dubai_kk, groupama_kk, koru_kk, mapfre_kk, neova_kk, seker_kk, sompo_kk, unico_kk, zurich_kk, turkiye_kk], ignore_index=True)
data.hes_ad = data.hes_ad.str[:40]
data.tarife = data.tarife.str[:30]


load_data(data, 'tahsilat_kontrol')

