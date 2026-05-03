import sqlite3
import requests
import re
from datetime import datetime

db=sqlite3.connect("btk_final.db")
cursor=db.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS kayitlar(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        birim_adi TEXT,
        deger  REAL,
        islem_tarihi  TEXT
        )           
""")
db.commit()
print("tablo oluşturuldu")




url = "https://api.exchangerate-api.com/v4/latest/USD"
cevap = requests.get(url)

if cevap.status_code == 200:
    veri   = cevap.json()
    kurlar = veri["rates"]
    print("TRY:", kurlar["TRY"])
    print("EUR:", kurlar["EUR"])
    print("GBP:", kurlar["GBP"])
else:
    print("Hata! Kod:", cevap.status_code)
    


istenen_kurlar = ["TRY", "EUR", "GBP"]
temiz_kurlar   = {}

for birim in istenen_kurlar:
    ham_deger = str(kurlar[birim])        
    temiz     = re.sub(r"[^0-9.]", "", ham_deger)  
    temiz_kurlar[birim] = float(temiz)    

print(temiz_kurlar)

db = sqlite3.connect("btk_final.db")
cursor = db.cursor()

for birim, deger in temiz_kurlar.items():
    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO kayitlar (birim_adi, deger, islem_tarihi)
        VALUES (?, ?, ?)
    """, (birim, deger, tarih))
    print(f"{birim}: {deger} → {tarih}")
db.commit()
print("Veriler kaydedildi!")


db = sqlite3.connect("btk_final.db")
cursor = db.cursor()


print("\n=== Değeri 50'den Büyük Kurlar ===")
cursor.execute("""
    SELECT birim_adi, deger, islem_tarihi 
    FROM kayitlar 
    WHERE deger > 50
    """)
for satir in cursor.fetchall():
    print(f"{satir[0]}: {satir[1]} ({satir[2]})")


print("\n=== Her Kur İçin En Yüksek Değer ===")
cursor.execute("""
    SELECT birim_adi, MAX(deger) 
    FROM kayitlar 
    GROUP BY birim_adi
    """)
for satir in cursor.fetchall():
    print(f"{satir[0]}: {satir[1]}")

db.close()