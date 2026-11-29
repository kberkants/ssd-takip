# SSD fiyat takipçisi

Akakçe'deki bütün mağaza fiyatlarına 5 dakikada bir bakar. Bunlar arasında Amazon, Hepsiburada, Trendyol, MediaMarkt, n11, idefix ve incehesap gibi mağazalar var.
Akakçe'de olmayan **Sinerji, İtopya ve Vatan**'ı da kendi sitelerinden tarar. Oradaki fiyat ancak Akakçe'deki en ucuzdan
da ucuzsa fırsat sayılır. (incehesap, Tebilon, Gaming.gen.tr zaten Akakçe'de var.)

Sadece `ayarlar.py`'deki sağlam SSD'lere (30.11.2026 denetim raporuyla temizlenmiş liste) ve 1 TB ile 2 TB boyutlarına bakar. Gerçek bir indirim olunca Telegram'a yazar.

## Ne zaman mesaj gelir
- 🎯 **Bütçene uygun:** en ucuz mağaza fiyatı sınıfın bütçesinin altına inerse:
  - A sınıfı Gen5: 1 TB 12.000 TL, 2 TB 18.000 TL · A sınıfı Gen4: 1 TB 11.500 TL, 2 TB 18.000 TL
  - B sınıfı (DRAM'siz kaliteli TLC): 1 TB 9.500 TL, 2 TB 16.000 TL
  - C sınıfı (QLC oyun deposu): 1 TB 7.500 TL, 2 TB 12.500 TL
  - 2 TB'da hiçbir bildirim 18.000 TL'yi geçmez.
- 🖥️ **Kasalar** (`ayarlar.py` içindeki KASALAR listesi, 28.11.2026 kasa raporunun kriterleri): 15 dakikada bir bakılır. Fiyat 4.000 TL'ye inerse,
  ya da 6.500 TL altındaki bir kasa 30 günlük ortancadan %10 düşerse mesaj gelir. Aynı kasa için en fazla haftada bir hatırlatır.
- 📉 **Gerçek indirim:** fiyat son 30 günün ortanca fiyatından en az %12 düşük ve 30 günün en düşüğü olursa.
  En az 5 günlük kayıt gerekir. Bütçeyi en fazla %25 aşan fırsatlarda da haber verir.
- 📊 **Günlük özet:** her sabah 10'dan sonraki ilk taramada gelir. Son 24 saatte kaç tarama yapıldığını da yazar.
- ⚠️ Bir mağaza bulut sunucusunu sürekli engellerse günde bir kez haber verir, o mağazayı saatte bir yeniden dener.
- Aynı fırsat için ancak fiyat %2 daha düşerse ya da 48 saat geçerse tekrar mesaj gelir.

## Telegram komutları

Bota yazabilirsin (sadece senin sohbetine cevap verir):
- **/firsat** (ya da içinde "fırsat" geçen herhangi bir mesaj): bütçenin altındaki SSD ve kasalar, son 30 güne göre en çok düşenler.
- **/ozet**: günlük özetin aynısı, hemen.
- Başka bir şey yazarsan komut listesini gönderir.

Bot taramalar arasındaki boşlukta mesajları dinler. Cevap genelde birkaç saniyede gelir; tarama sürüyorsa ya da
iş yeni başlıyorsa 1-3 dakika sürebilir. 30 dakikadan eski mesajlara cevap vermez.

## Dosyalar
- `ayarlar.py`: bütçe, oranlar, model listesi.
- `magazalar.py`: Sinerji, İtopya, Vatan tarayıcısı.
- `takip.py`: tarayıcı. `python takip.py --kuru` Telegram'a göndermeden dener.
- `kurulum.py`: Telegram botunu bağlar.
- `veri/`: fiyat geçmişi (sunucu her taramada günceller).

## Nasıl çalışıyor
GitHub Actions'ta her iş yaklaşık 1 saat sürer ve 5 dakikada bir tarar. İş bitince bir sonrakini kendisi başlatır.
Saat başı (dakika 17 ve 47) başlatma sadece yedektir, çünkü GitHub zamanlanmış başlatmaları sık sık atlar.
Botu durdurmak için Actions sayfasında çalışan işi elle iptal et (zincir durur).
