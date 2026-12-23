from bs4 import BeautifulSoup

# 1. Dosyayı oku
with open(r'C:\Users\celalettin.karakoc\Documents\DataScienceG\Python\taahkuk_dowloand\source.xml', 'r', encoding='utf-8') as file:
    xml_data = file.read()

# 2. bs4 ile parse et (parser olarak 'xml' belirtmen önemli)
soup = BeautifulSoup(xml_data, 'xml')


# print(soup.prettify())  

TOKEN=soup.find('TOKEN').text
pdf_codes=test=soup.find('form').find_all('table')[1].find_all('tr')[1].find_all('td')[1].find('img').attrs['onclick']


pdf_codes=pdf_codes=pdf_codes.replace('sgkTopluTahakkukGoruntule(',"")
pdf_codes=pdf_codes.rsplit(',',2)[0]

beyannameOid=pdf_codes.split(",",1)[0].replace("'", "").strip()
pdf_codes=pdf_codes.split(",",1)[1].replace("'", "").strip()
sgkTahakkukOids=pdf_codes=pdf_codes.split(";")
print("Beyanname OID: " + beyannameOid)
# print("PDF Codes: " + pdf_codes)
# print("SGK Tahakkuk OIDs: " , sgkTahakkukOids)
# print("SGK Tahakkuk OIDs: " , len(sgkTahakkukOids))

link_list=[]
for sgkTahakkukOid in sgkTahakkukOids:
    sol=f"https://ebeyanname.gib.gov.tr/dispatch?cmd=IMAJ&subcmd=SGKTAHAKKUKGORUNTULE&TOKEN={TOKEN}&beyannameOid={beyannameOid}&sgkTahakkukOid={sgkTahakkukOid}&inline=true"
    sağ=f"https://ebeyanname.gib.gov.tr/dispatch?cmd=IMAJ&subcmd=SGKHIZMETGORUNTULE&TOKEN={TOKEN}&beyannameOid={beyannameOid}&sgkTahakkukOid={sgkTahakkukOid}&inline=true"
    link_list.extend([sol, sağ])


# print("Link List: ", link_list)
print("Link List Length: ", len(link_list))

input_type=input("Linkler Toplandı... Üzerinemi yazılısn yoksa temizleyip mi yazsın? \nEğer üzerine yazsın istiyorsan 'y' tuşuna bas, temizleyip yazsın istiyorsan 't' tuşuna bas: ")



if input_type.lower() == 'y':
    with open(r'link_list.txt', 'a', encoding='utf-8') as f:
        for link in link_list:
            f.write(link + '\n') 
elif input_type.lower() == 't':   
    with open(r'link_list.txt', 'w', encoding='utf-8') as f:
        for link in link_list:
            f.write(link + '\n')


print("Linkler link_list.txt dosyasına yazıldı.")