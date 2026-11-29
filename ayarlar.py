# SSD takip ayarları. Değiştirmek istediğin her şey burada.

# Sınıfa göre bütçe (TL). Fiyat bunun altına inerse "BÜTÇENE UYGUN" bildirimi gelir.
# 30.11.2026 denetim raporundaki sınıf bütçeleri; senin isteğinle 2 TB'da hiçbiri 18.000 TL'yi geçmez.
BUTCELER = {
    "A5": {1: 12_000, 2: 18_000},   # A sınıfı Gen5 (yeni nesil, serin)
    "A4": {1: 11_500, 2: 18_000},   # A sınıfı Gen4
    "B":  {1: 9_500,  2: 16_000},   # DRAM'siz kaliteli TLC
    "C":  {1: 7_500,  2: 12_500},   # QLC oyun deposu
}
KAPASITELER = (1, 2)   # TB

# Hiçbir bildirim bu fiyatı aşmaz ("gerçek indirim" dahil). 2 TB için 18.000 TL.
EN_FAZLA = {2: 18_000}

# "Büyük indirim" bildirimi: fiyat son 30 günün ortanca fiyatından en az bu oranda düşükse
# ve son 30 günün en düşüğüyse. Bütçeyi biraz aşsa bile haber verir (bütçe x BUYUK_INDIRIM_TAVAN, en fazla EN_FAZLA).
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
# 30.11.2026'da "SSD ve Kasa Listesi Denetimi" raporuna göre temizlendi: üretimi biten (Crucial),
# arıza şikayetli (InnoGrit IG5236), ısınan 1. nesil Gen5 (Phison E26) ve stoksuz modeller çıkarıldı.
# A = DRAM önbellekli, TLC, uzun ömürlü; en sağlam sınıf. (Gen5 olanlar yeni nesil, serin çalışan kontrolcüler.)
# B = DRAM'siz ama kaliteli TLC; oyun ve günlük kullanım için çok iyi.
# C = QLC, ucuz oyun deposu; ana disk için önerilmez.
# SanDisk Optimus = WD'nin 2026'daki yeni adı (aynı disk), ikisi birlikte aranır.
MODELLER = [
    # --- A sınıfı, Gen5 (verimli yeni nesil) ---
    ("Kioxia Exceria PRO G2",       r"Exceria PRO G2",                          "A", 5, 14900),
    ("Kingston Fury Renegade G5",   r"Renegade G5|Renegade(?=.*(Gen ?5|PCIe 5))", "A", 5, 14700),
    ("Samsung 9100 PRO",            r"Samsung 9100 PRO",                        "A", 5, 14700),
    ("MSI Spatium M571 DLP",        r"Spatium M571",                            "A", 5, 14500),
    ("WD Black SN8100 / Optimus GX PRO 8100", r"SN8100|Optimus GX Pro 8100",    "A", 5, 14900),
    ("Lexar NM1090 PRO",            r"NM1090 ?PRO",                             "A", 5, 14000),
    ("XPG Mars 980 Blade",          r"Mars 980 Blade",                          "A", 5, 14000),
    # --- A sınıfı, Gen4 ---
    ("Samsung 990 PRO",             r"Samsung 990 PRO",                         "A", 4, 7450),
    ("MSI Spatium M480 Pro",        r"Spatium M480 Pro",                        "A", 4, 7400),
    ("Kingston KC3000",             r"KC3000",                                  "A", 4, 7000),
    ("Kingston Fury Renegade",      r"^(?!.*(G5|Gen ?5|PCIe 5)).*Kingston.*Renegade", "A", 4, 7300),
    ("Corsair MP600 PRO NH",        r"MP600 PRO NH",                            "A", 4, 7000),
    ("Kioxia Exceria PRO",          r"Exceria PRO(?! G2)",                      "A", 4, 7300),
    ("WD Black SN850X / Optimus GX PRO 850X", r"SN850X|Optimus GX Pro 850X",    "A", 4, 7300),
    # --- B sınıfı (DRAM'siz, kaliteli TLC) ---
    ("Kioxia Exceria Plus G3",      r"Exceria Plus G3",                         "B", 4, 5000),
    ("WD Blue SN5000",              r"SN5000\b",                                "B", 4, 5150),
    ("Kioxia Exceria Plus G4",      r"Exceria Plus G4",                         "B", 5, 10000),
    ("MSI Spatium M560",            r"Spatium M560",                            "B", 5, 10300),
    ("Lexar NM790",                 r"NM790",                                   "B", 4, 7400),
    ("Lexar NM990",                 r"NM990",                                   "B", 5, 14000),
    ("Patriot Viper VP4300 Lite",   r"VP4300 ?Lite|VP4300L",                    "B", 4, 7400),
    ("Samsung 990 EVO Plus",        r"990 Evo Plus",                            "B", 4, 7250),
    ("Samsung 990",                 r"Samsung 990 (MZ-V9V|(?!PRO|EVO))",        "B", 4, 7250),
    ("WD Black SN7100 / Optimus GX 7100", r"SN7100|Optimus GX 7100",            "B", 4, 7250),
    # --- C sınıfı (QLC, ucuz oyun deposu; ana disk için önerilmez) ---
    ("Kioxia Exceria Basic",        r"Exceria Basic",                           "C", 4, 7300),
    ("WD Blue SN5100 / Optimus 5100", r"SN5100|Optimus 5100",                   "C", 4, 7100),
    ("Kioxia Exceria G3",           r"Exceria G3\b",                            "C", 5, 10000),
    ("Lexar NQ790",                 r"NQ790",                                   "C", 4, 7000),
    ("Kingston NV3",                r"Kingston NV3",                            "C", 4, 6000),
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
    "Lian Li Lancool 207": r"^(?!.*Digital).*Lancool 207",
    "Antec FLUX Rear": r"Flux Rear",
    "Corsair Frame 4000D RS": r"^(?!.*LCD).*Frame 4000D RS",
    "Lian Li Lancool 217": r"^(?!.*INF).*Lancool 217",
    "Asus TUF Gaming GT302": r"GT302",
    "Lian Li Lancool 216": r"Lancool 216",
    "Phanteks XT Pro Ultra": r"XT Pro Ultra",
    "Montech Air 903 Max": r"Air 903 Max",
}

# (model, kısa not, [(akakçe no, ürün adı, akakçe yolu), ...])
# 30.11.2026 denetimi: H7 Flow 2024 (sadece 3 ön fan), Montech HS01 Pro (önde fan yok) ve
# Antec Flux (5 fan, 7.900 TL) çıkarıldı; Antec FLUX Rear eklendi.
KASALAR = [
    ("Lian Li Lancool 207", "1. tercih: testlerde en serin/sessiz, 4 fan (2x140 + 2x120); arka fan ve ön toz filtresi yok", [
        ("1016590311", "Lancool 207 ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-207-argb-fanli-atx-oyuncu-kasasi-fiyati,1016590311.html"),
        ("835130082", "Lancool 207RW ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-207-argb-4-fanli-beyaz-atx-oyuncu-kasasi-fiyati,835130082.html"),
    ]),
    ("Antec FLUX Rear", "207'nin rakibi: 5 PWM fan (arka egzoz dahil), 170 mm PSU, 400 mm ekran kartı; bağımsız termal testi az", [
        ("1671497192", "FLUX Rear ARGB", "/bilgisayar-kasasi/en-ucuz-antec-flux-rear-argb-fanli-atx-oyuncu-kasasi-fiyati,1671497192.html"),
    ]),
    ("Corsair Frame 4000D RS", "GamersNexus 2025 orta seviye ödülü: 3 ön fan, testte 43/45 °C; güç kaynağı altta", [
        ("1428324475", "Frame 4000D RS", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-fanli-e-atx-oyuncu-kasasi-fiyati,1428324475.html"),
        ("1428331569", "Frame 4000D RS (beyaz)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011313-ww-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1428331569.html"),
        ("1071042083", "Frame 4000D RS ARGB", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-argb-fanli-e-atx-oyuncu-kasasi-fiyati,1071042083.html"),
        ("1354106676", "Frame 4000D RS ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011296-ww-argb-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1354106676.html"),
        ("1354106856", "Frame 4000D RS ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-corsair-frame-4000d-rs-cc-9011297-ww-argb-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1354106856.html"),
    ]),
    ("Lian Li Lancool 217", "GamersNexus 2025 VRM/RAM soğutma lideri: 5 fan + fan çoklayıcı, toz filtreli; beyazı daha ucuz", [
        ("1133311101", "Lancool 217", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-fanli-e-atx-oyuncu-kasasi-fiyati,1133311101.html"),
        ("1133311113", "Lancool 217 (siyah)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-g99-lan217x-00-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1133311113.html"),
        ("1133311112", "Lancool 217 (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-217-g99-lan217w-00-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,1133311112.html"),
    ]),
    ("Asus TUF Gaming GT302", "4 adet 140 mm fan, hava akışı çok iyi, güç kaynağı altta; fan sesi BIOS'tan ayar ister", [
        ("658996563", "TUF GT302 ARGB", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-4-fanli-e-atx-oyuncu-kasasi-fiyati,658996563.html"),
        ("1016724632", "TUF GT302 ARGB (siyah)", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-fanli-siyah-e-atx-oyuncu-kasasi-fiyati,1016724632.html"),
        ("699779820", "TUF GT302 ARGB (beyaz)", "/bilgisayar-kasasi/en-ucuz-asus-tuf-gaming-gt302-argb-4-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,699779820.html"),
    ]),
    ("Lian Li Lancool 216", "bonus: 3 fan, güç kaynağı altta; ancak 6.000 TL altına inerse 217'den mantıklı", [
        ("1016607943", "Lancool 216 ARGB", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-216-argb-fanli-e-atx-oyuncu-kasasi-fiyati,1016607943.html"),
        ("327856014", "Lancool 216RW (beyaz)", "/bilgisayar-kasasi/en-ucuz-lian-li-lancool-216-3-fanli-beyaz-e-atx-oyuncu-kasasi-fiyati,327856014.html"),
    ]),
    # Stok avcıları: Akakçe'de şu an sayfaları yok; sadece doğrudan mağaza taramasında aranır.
    ("Phanteks XT Pro Ultra", "stok avcısı: 4x140 mm PWM fan, mesh; 4.000-4.500 TL'ye gelirse kaçırma", []),
    ("Montech Air 903 Max", "stok avcısı: 4x140 mm fan, USB-C, mesh; 4.000-4.800 TL'ye gelirse kaçırma", []),
]
