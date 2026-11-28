# SSD fiyat takipçisi

Akakçe'deki bütün mağaza fiyatlarına 5 dakikada bir bakar. Bunlar arasında Amazon, Hepsiburada, Trendyol, Vatan, MediaMarkt, n11, idefix ve incehesap gibi mağazalar var.
Akakçe'de olmayan **Sinerji, İtopya ve Vatan**'ı da kendi sitelerinden tarar. Oradaki fiyat ancak Akakçe'deki en ucuzdan
da ucuzsa fırsat sayılır. (incehesap, Tebilon, Gaming.gen.tr zaten Akakçe'de var.)

Sadece `ayarlar.py`'deki sağlam SSD'lere (Gen4/Gen5, 6600+ MB/s) ve 1 TB ile 2 TB boyutlarına bakar. Gerçek bir indirim olunca Telegram'a yazar.

## Ne zaman mesaj gelir
- 🎯 **Bütçene uygun:** en ucuz mağaza fiyatı bütçenin altına inerse (1 TB: 10.000 TL, 2 TB: 18.000 TL).
- C sınıfı (ucuz, oyun deposu için; ör. Kioxia Exceria G3, Kingston NV3) ayrı bütçeyle: 1 TB 6.500 TL, 2 TB 12.000 TL.
- 🖥️ **Kasalar** (`ayarlar.py` içindeki KASALAR listesi, 28.11.2026 kasa raporunun kriterleri): fiyat 4.000 TL'ye inerse,
  ya da 6.500 TL altındaki bir kasa 30 günlük ortancadan %10 düşerse mesaj gelir. Aynı kasa için en fazla haftada bir hatırlatır.
- 📉 **Gerçek indirim:** fiyat son 30 günün ortanca fiyatından en az %12 düşük ve 30 günün en düşüğü olursa.
  En az 5 günlük kayıt gerekir. Bütçeyi en fazla %25 aşan fırsatlarda da haber verir.
- 📊 **Günlük özet:** her sabah 10'dan sonraki ilk taramada gelir. Botun çalıştığını gösterir.
- Aynı fırsat için ancak fiyat %2 daha düşerse ya da 48 saat geçerse tekrar mesaj gelir.

## Dosyalar
- `ayarlar.py`: bütçe, oranlar, model listesi.
- `magazalar.py`: Sinerji, İtopya, Vatan tarayıcısı.
- `takip.py`: tarayıcı. `python takip.py --kuru` Telegram'a göndermeden dener.
- `kurulum.py`: Telegram botunu bağlar.
- `veri/`: fiyat geçmişi (sunucu her taramada günceller).
