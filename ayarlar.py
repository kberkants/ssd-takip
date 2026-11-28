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
    ("Kingston Fury Renegade",     r"^(?!.*(G5|Gen ?5|PCIe 5)).*Kingston.*Renegade", "A", 4, 7300),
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
    ("Kioxia Exceria PRO",         r"Exceria PRO(?! G2)",              "A", 4, 7300),
    ("Gigabyte Aorus Gen4 7000s",  r"Aorus.*7000",                     "A", 4, 7000),
    ("TeamGroup Cardea A440 Pro",  r"^(?!.*Lite).*A440",               "A", 4, 7400),
    # --- Gen5, A sınıfı ---
    ("Samsung 9100 PRO",           r"Samsung 9100 PRO",                "A", 5, 14700),
    ("WD Black SN8100",            r"SN8100|Optimus GX Pro 8100",      "A", 5, 14900),
    ("Crucial T700 / T705 / T710", r"Crucial T7(00|05|10)\b",          "A", 5, 12400),
    ("Kingston Fury Renegade G5",  r"Renegade G5|Renegade(?=.*(Gen ?5|PCIe 5))", "A", 5, 14700),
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
    ("Samsung 990",                r"Samsung 990 (MZ-V9V|(?!PRO|EVO))", "B", 4, 7250),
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

# ================= KASA TAKİBİ =================
# Kriterler (28.11.2026 kasa raporu): ATX, önü file, iyi hava akışı ve kutudan iyi fanlar,
# 150 mm güç kaynağı (MSI A850GS) ve RX 6750 XT sığmalı, ileride AM5'e uygun.
KASA_HEDEF = 4_000    # fiyat bunun altına/eşitine inerse "HEDEF FİYAT" bildirimi
KASA_TAVAN = 6_500     # "gerçek indirim" bildirimi en fazla bu fiyata kadar
KASA_INDIRIM_ORAN = 0.10   # son 30 gün ortancasından %10 düşük ve 30 günün en düşüğü

# Akakçe'de olmayan mağazaları da doğrudan tara (Sinerji, İtopya, Vatan)
MAGAZA_TARA = True

# Mağaza sitelerinde kasa adını tanımak için desenler (büyük/küçük harf fark etmez)
KASA_DESEN = {
    "Lian Li Lancool 207": r"Lancool 207",
    "NZXT H7 Flow 2024": r"^(?!.*(2022|RGB)).*H7 Flow",
    "Corsair Frame 4000D RS": r"^(?!.*LCD).*Frame 4000D RS",
    "Montech HS01 Pro": r"HS01 Pro",
    "Lian Li Lancool 216": r"Lancool 216",
    "Asus TUF Gaming GT302": r"GT302",
    "Lian Li Lancool 217": r"^(?!.*INF).*Lancool 217",
    "Antec Flux": r"^(?!.*(Flux Pro|Flux M\b|Flux SE)).*Antec Flux",
}

# (model, kısa not, [(akakçe no, ürün adı, akakçe yolu), ...])
KASALAR = [
    ("Lian Li Lancool 207", "1. tercih: testlerde en serin/sessiz, 4 iyi fan", [
        ("1016590311", "Lancool 207 ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-207-argb-fanli-atx-oyuncu-kasasi-fiyati,1016590311.html"),
        ("835130082", "Lancool 207RW ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-207-argb-4-fanli-beyaz-atx-oyuncu-kasasi-fiyati,835130082.html"),
        ("1132863225", "Lancool 207 Digital (ekranlı)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-207-digital-fanli-atx-oyuncu-kasasi-fiyati,1132863225.html"),
    ]),
    ("NZXT H7 Flow 2024", "2. tercih: güç kaynağı altta, kurulumu rahat; fanlar zayıf", [
        ("1020545874", "H7 Flow 2024", "/bilgisayar-kasasi/en-ucuz-nzxt-h7-flow-2024-fanli-e-atx-oyuncu-kasasi-fiyati,1020545874.html"),
        ("734060959", "H7 Flow 2024 (beyaz)", "/bilgisayar-kasasi/en-ucuz-nzxt-h7-flow-2024-cm-h72fw-01-beyaz-atx-oyuncu-kasasi-fiyati,734060959.html"),
        ("734057791", "H7 Flow 2024 (siyah)", "/bilgisayar-kasasi/en-ucuz-nzxt-h7-flow-2024-cm-h72fb-01-siyah-atx-oyuncu-kasasi-fiyati,734057791.html"),
    ]),
    ("Corsair Frame 4000D RS", "GamersNexus orta seviye ödülü; fan değeri bilinmiyor", [
        ("1428324475", "Frame 4000D RS", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-fanli-e-atx-oyuncu-kasasi-fiyati,1428324475.html"),
        ("1428331569", "Frame 4000D RS (beyaz)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011313-ww-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1428331569.html"),
        ("1071042083", "Frame 4000D RS ARGB", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-argb-fanli-e-atx-oyuncu-kasasi-fiyati,1071042083.html"),
        ("1354106676", "Frame 4000D RS ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011296-ww-argb-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1354106676.html"),
        ("1354106856", "Frame 4000D RS ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011297-ww-argb-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1354106856.html"),
    ]),
    ("Montech HS01 Pro", "5 fan + fan çoklayıcı; ekran kartı soğutması çok iyi", [
        ("1281873651", "HS01 Pro", "/bilgisayar-kasasi/en-ucuz-montech-hs01-pro-argb-fanli-atx-oyuncu-kasasi-fiyati,1281873651.html"),
        ("1306753543", "HS01 Pro (siyah)", "/bilgisayar-kasasi/en-ucuz-montech-hs01-pro-argb-fanli-siyah-atx-oyuncu-kasasi-fiyati,1306753543.html"),
        ("1306753536", "HS01 Pro (beyaz)", "/bilgisayar-kasasi/en-ucuz-montech-hs01-pro-argb-fanli-beyaz-atx-oyuncu-kasasi-fiyati,1306753536.html"),
    ]),
    ("Lian Li Lancool 216", "bonus: 207'nin büyük kardeşi, güç kaynağı altta; normalde ~7.500", [
        ("1016607943", "Lancool 216 ARGB", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-216-argb-fanli-e-atx-oyuncu-kasasi-fiyati,1016607943.html"),
        ("327856014", "Lancool 216RW (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-216-3-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,327856014.html"),
    ]),
    ("Asus TUF Gaming GT302", "4 adet 140 mm fan, testlerde hava akışı çok iyi; güç kaynağı altta", [
        ("658996563", "TUF GT302 ARGB", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-4-fanli-e-atx-oyuncu-kasasi-fiyati,658996563.html"),
        ("1016724632", "TUF GT302 ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1016724632.html"),
        ("699779820", "TUF GT302 ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-4-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,699779820.html"),
    ]),
    ("Lian Li Lancool 217", "önde 2 dev 170 mm fan, çok sessiz ve serin; normalde ~7.300", [
        ("1133311101", "Lancool 217", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-fanli-e-atx-oyuncu-kasasi-fiyati,1133311101.html"),
        ("1133311113", "Lancool 217 (siyah)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-g99-lan217x-00-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1133311113.html"),
        ("1133311112", "Lancool 217 (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-g99-lan217w-00-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1133311112.html"),
    ]),
    ("Antec Flux", "6 fan (ekran kartına alttan üfleyen dahil), testlerde serin; normalde ~7.900", [
        ("1453685878", "Antec Flux", "/bilgisayar-kasasi/en-ucuz-antec-flux-fanli-e-atx-oyuncu-kasasi-fiyati,1453685878.html"),
        ("1453686002", "Antec Flux (beyaz)", "/bilgisayar-kasasi/en-ucuz-antec-flux-beyaz-fanli-e-atx-oyuncu-kasasi-fiyati,1453686002.html"),
    ]),
]
