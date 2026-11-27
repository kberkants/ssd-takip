# SSD takip ayarları. Değiştirmek istediğin her şey burada.

# Kapasiteye göre bütçe (TL). Fiyat bunun altına inerse "BÜTÇENE UYGUN" bildirimi gelir.
BUTCE = {
    1: 10_000,   # 1 TB
    2: 18_000,   # 2 TB
}

# C sınıfı (ucuz, oyun deposu için) modellerin ayrı bütçesi.
BUTCE_C = {
    1: 6_500,    # 1 TB
    2: 12_000,   # 2 TB
}

# "Büyük indirim" bildirimi: fiyat son 30 günün ortanca fiyatından en az bu oranda düşükse
# ve son 30 günün en düşüğüyse. Bütçeyi biraz aşsa bile haber verir (BUTCE x BUYUK_INDIRIM_TAVAN).
BUYUK_INDIRIM_ORAN = 0.12        # %12
BUYUK_INDIRIM_TAVAN = 1.25       # bütçenin en fazla %25 üstü
EN_AZ_GECMIS_GUN = 5             # büyük indirim kararı için en az kaç günlük kayıt gerekir

# Aynı ürün için tekrar bildirim: fiyat %2 daha düşerse ya da 48 saat geçtiyse.
TEKRAR_DUSUS = 0.02
TEKRAR_SAAT = 48

# Her gün bu saatte (Türkiye saati) kısa bir özet gelir: "bot çalışıyor, en ucuzlar şunlar".
GUNLUK_OZET_SAATI = 10

# B sınıfı (önbelleksiz ama üst seviye) modeller de takip edilsin mi?
B_SINIFI_DAHIL = True
# C sınıfı (DRAM'siz, çoğu QLC; ucuz ve hızlı ama büyük kopyalamada yavaşlar, ömrü daha kısa) takip edilsin mi?
C_SINIFI_DAHIL = True

# Takip edilen modeller. Akakçe'deki resmi ürün adına göre eşleşir (büyük/küçük harf fark etmez).
# A = DRAM önbellekli, TLC, uzun ömürlü; en sağlam sınıf.
# B = DRAM'siz ama kaliteli TLC, 7000+ MB/s; oyun ve günlük kullanım için çok iyi.
MODELLER = [
    # --- Gen4, A sınıfı ---
    ("Samsung 990 PRO",            r"Samsung 990 PRO",                 "A", 4, 7450),
    ("Samsung 980 PRO",            r"Samsung 980 PRO",                 "A", 4, 7000),
    ("WD Black SN850X",            r"SN850X",                          "A", 4, 7300),
    ("WD Black SN850P",            r"SN850P|Optimus GX Pro 850",       "A", 4, 7300),
    ("Kingston KC3000",            r"KC3000",                          "A", 4, 7000),
    ("Kingston Fury Renegade",     r"Kingston (Fury )?Renegade (?!G5)SRNG[SD]", "A", 4, 7300),
    ("Crucial T500",               r"Crucial T500",                    "A", 4, 7300),
    ("Crucial P5 Plus",            r"Crucial P5 Plus",                 "A", 4, 6600),
    ("XPG Gammix S70 Blade",       r"S70 Blade",                       "A", 4, 7400),
    ("MSI Spatium M480 / M480 Pro",r"Spatium M480",                    "A", 4, 7000),
    ("Corsair MP600 PRO",          r"MP600 PRO",                       "A", 4, 7000),
    ("Lexar NM800 Pro",            r"NM800 ?PRO",                      "A", 4, 7450),
    ("Seagate FireCuda 530",       r"Firecuda 530",                    "A", 4, 7300),
    ("SK Hynix Platinum P41",      r"Platinum P41",                    "A", 4, 7000),
    ("Solidigm P44 Pro",           r"P44 Pro",                         "A", 4, 7000),
    ("Patriot Viper VP4300",       r"^(?!.*Lite).*VP4300",         "A", 4, 7400),
    ("Kioxia Exceria PRO",         r"Exceria PRO",                     "A", 4, 7300),
    ("Gigabyte Aorus Gen4 7000s",  r"Aorus.*7000",                     "A", 4, 7000),
    ("TeamGroup Cardea A440 Pro",  r"A440",                            "A", 4, 7400),
    # --- Gen5, A sınıfı ---
    ("Samsung 9100 PRO",           r"Samsung 9100 PRO",                "A", 5, 14700),
    ("WD Black SN8100",            r"SN8100|Optimus GX Pro 8100",      "A", 5, 14900),
    ("Crucial T700 / T705 / T710", r"Crucial T7(00|05|10)\b",          "A", 5, 12400),
    ("Kingston Fury Renegade G5",  r"Renegade G5",                     "A", 5, 14700),
    ("Corsair MP700 PRO",          r"MP700 PRO",                       "A", 5, 12400),
    ("Seagate FireCuda 540",       r"Firecuda 540",                    "A", 5, 10000),
    ("MSI Spatium M570 Pro",       r"Spatium M570",                    "A", 5, 14100),
    ("Lexar NM1090",               r"NM1090",                          "A", 5, 14000),
    ("XPG Mars 980 Blade",         r"Mars 980 Blade",                  "A", 5, 14000),
    ("Gigabyte Aorus Gen5",        r"Aorus.*(10000|12000|14000)",      "A", 5, 12000),
    # --- B sınıfı (önbelleksiz, kaliteli) ---
    ("Lexar NM790",                r"NM790",                           "B", 4, 7400),
    ("WD Black SN7100",            r"SN7100",                          "B", 4, 7250),
    ("Samsung 990 EVO Plus",       r"990 Evo Plus",                    "B", 4, 7250),
    ("Samsung 990",                r"Samsung 990 MZ-V9V",              "B", 4, 7250),
    # --- C sınıfı (ucuz, oyun deposu için; ana disk için önerilmez) ---
    ("Kioxia Exceria G3",          r"Exceria G3\b",                    "C", 5, 10000),
    ("Kioxia Exceria Plus G4",     r"Exceria Plus G4",                 "C", 5, 10000),
    ("MSI Spatium M560",           r"Spatium M560",                    "C", 5, 10000),
    ("Crucial P510",               r"Crucial P510",                    "C", 5, 11000),
    ("Crucial P310",               r"Crucial P310",                    "C", 4, 7100),
    ("Lexar NQ790",                r"NQ790",                           "C", 4, 7000),
    ("WD Blue SN5100",             r"SN5100",                          "C", 4, 7100),
    ("Kingston NV3",               r"Kingston NV3",                    "C", 4, 6000),
]
