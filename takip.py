"""SSD fiyat takipçisi: Akakçe'deki tüm mağaza fiyatlarına (ve Sinerji, İtopya, Vatan'a) bakar, gerçek indirimde Telegram'a yazar.

Çalıştırma:
  python takip.py           -> normal tarama (bildirimleri gönderir)
  python takip.py --kuru    -> Telegram'a göndermez, mesajları ekrana yazar
  python takip.py --ozet    -> günlük özeti hemen gönderir
"""
import json
import os
import re
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

import requests
from bs4 import BeautifulSoup

import ayarlar

KOK = Path(__file__).resolve().parent
VERI = KOK / "veri"
GECMIS_DOSYA = VERI / "gecmis.json"
DURUM_DOSYA = VERI / "durum.json"
TR = timezone(timedelta(hours=3))
SITE = "https://www.akakce.com"
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept-Language": "tr-TR,tr;q=0.9",
}
KURU = "--kuru" in sys.argv
KASA_ARA_DK = 15   # kasalar kaç dakikada bir taransın
OTURUM = requests.Session()
OTURUM.headers.update(UA)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ---------- yardımcılar ----------

def simdi():
    return datetime.now(TR)


def oku(dosya, bos):
    try:
        return json.loads(dosya.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return bos


def yaz(dosya, veri):
    """Önce geçici dosyaya yazar, sonra yerine koyar: yazarken kesilirse eski dosya bozulmaz."""
    VERI.mkdir(exist_ok=True)
    gecici = dosya.with_suffix(".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(gecici, dosya)


def bag(url, metin):
    """Telegram için güvenli bağlantı."""
    if not str(url).startswith(("http://", "https://")):
        return escape(metin)
    return f'<a href="{escape(url, quote=True)}">{escape(metin)}</a>'


def tl(x):
    return f"{x:,.0f}".replace(",", ".") + " TL"


def fiyat_coz(metin):
    """'25.312 ,67 TL +22 FİYAT' -> 25312.67"""
    m = re.search(r"(\d{1,3}(?:\.\d{3})*|\d+)\s*,\s*(\d{2})", metin or "")
    if not m:
        return None
    return float(m.group(1).replace(".", "") + "." + m.group(2))


def getir(url, deneme=3, yonlendir=False):
    """Sayfayı getirir. Sayfa yoksa (yonlendir=False iken yönlendirme = liste bitti) None.
    3 denemede de alınamazsa RuntimeError."""
    for i in range(deneme):
        bekle = 3 * (i + 1)
        try:
            r = OTURUM.get(url, timeout=25, allow_redirects=yonlendir)
            if r.status_code == 200:
                return BeautifulSoup(r.content, "html.parser")
            if r.status_code in (301, 302, 404, 410):
                return None
            print(f"  uyarı: {url} -> {r.status_code}")
            if r.status_code == 429:   # "çok hızlı geliyorsun": daha uzun bekle
                bekle = 20 * (i + 1)
        except requests.RequestException as e:
            print(f"  uyarı: {url} -> {e}")
        time.sleep(bekle)
    raise RuntimeError(f"Sayfa alınamadı: {url}")


def model_bul(ad):
    for isim, desen, sinif, gen, hiz in ayarlar.MODELLER:
        if sinif == "B" and not ayarlar.B_SINIFI_DAHIL:
            continue
        if sinif == "C" and not ayarlar.C_SINIFI_DAHIL:
            continue
        if re.search(desen, ad, re.IGNORECASE):
            return {"model": isim, "sinif": sinif, "gen": gen, "hiz": hiz}
    return None


# ---------- tarama ----------

def kategori_tara():
    """1 TB ve 2 TB SSD listelerini sayfa sayfa gezer, listedeki modelleri döndürür."""
    bulunan = {}
    toplam = 0
    for tb in ayarlar.KAPASITELER:
        for sayfa in range(1, 40):
            url = f"{SITE}/ssd/{tb}-tb.html" if sayfa == 1 else f"{SITE}/ssd/{tb}-tb,{sayfa}.html"
            soup = getir(url)
            if soup is None:
                break
            satirlar = soup.select("li[data-pr]")
            if not satirlar:
                break
            for li in satirlar:
                toplam += 1
                a = li.find("a", title=True)
                fiyat_el = li.select_one(".pt_v9, .pt_v8")
                if not a or not fiyat_el:
                    continue
                ad = a["title"]
                # sadece Akakçe'nin resmi ürün kartları (tüm mağazaları toplayanlar)
                if "PCI-Express" not in ad or not re.search(rf"\b{tb} TB\b", ad):
                    continue
                m = model_bul(ad)
                fiyat = fiyat_coz(fiyat_el.get_text(" ", strip=True))
                if not m or not fiyat:
                    continue
                href = a["href"]
                bulunan[li["data-pr"]] = {
                    "ad": ad, "tb": tb, "fiyat": fiyat,
                    "url": href if href.startswith("http") else SITE + href, **m,
                }
            time.sleep(1.5)
    print(f"Taranan ürün: {toplam}, listedeki sağlam SSD: {len(bulunan)}")
    return bulunan, toplam


def urun_detay(url):
    """Ürün sayfasındaki mağazaları (ucuzdan pahalıya) döndürür."""
    soup = getir(url, yonlendir=True)
    if soup is None:
        return []
    saticilar = []
    for li in soup.select("ul#PL > li"):
        f = fiyat_coz((li.select_one(".pt_v8") or li).get_text(" ", strip=True))
        kutu = li.select_one(".v_v8")
        img = kutu.find("img") if kutu else None
        b = kutu.find("b") if kutu else None
        if img:   # pazaryeri logosu + "/satıcı adı"
            magaza = img.get("alt", "?")
            ek = "".join(t for t in kutu.find_all(string=True, recursive=False)).strip().lstrip("/").strip()
            if ek and ek.lower() != magaza.lower():
                magaza = f"{magaza} / {ek}"
        elif b:   # kendi sitesi olan mağaza
            magaza = b.get_text(strip=True)
            puan = kutu.select_one(".r_v8")
            if puan:
                magaza += f" (puan {puan.get_text(strip=True)})"
        else:
            magaza = kutu.get_text(" ", strip=True) if kutu else "?"
        stok = li.select_one(".stock_v8")
        st = stok.get_text(" ").lower() if stok else "stokta"
        stokta = "stokta" in st and not re.search(r"yok|değil|tükendi", st)
        if f and stokta:
            saticilar.append((f, magaza))
    saticilar.sort()
    return saticilar


# ---------- karar ----------

def son_gunler(fiyatlar, gun):
    sinir = (simdi() - timedelta(days=gun)).strftime("%Y-%m-%d")
    bugun = simdi().strftime("%Y-%m-%d")
    return [v for k, v in fiyatlar.items() if sinir <= k < bugun]


def sinif_anahtari(u):
    return f"A{u['gen']}" if u["sinif"] == "A" else u["sinif"]


def butce(u):
    return ayarlar.BUTCELER[sinif_anahtari(u)][u["tb"]]


def tavan(u):
    """Gerçek indirim bildiriminin üst sınırı: bütçenin %25 üstü, ama EN_FAZLA'yı geçmez."""
    return min(butce(u) * ayarlar.BUYUK_INDIRIM_TAVAN, ayarlar.EN_FAZLA.get(u["tb"], float("inf")))


SINIF_ADI = {
    "A": "A sınıfı (DRAM'li, en sağlam)",
    "B": "B sınıfı (önbelleksiz, kaliteli)",
    "C": "C sınıfı (ucuz, oyun deposu için)",
}


def degerlendir(pid, u, gecmis):
    """Fırsat varsa (tur, ortanca) döndürür."""
    butce_ = butce(u)
    eski = son_gunler(gecmis.get(pid, {}).get("f", {}), 30)
    ortanca = statistics.median(eski) if eski else None
    if u["fiyat"] <= butce_:
        return "butce", ortanca
    if (len(eski) >= ayarlar.EN_AZ_GECMIS_GUN
            and u["fiyat"] <= ortanca * (1 - ayarlar.BUYUK_INDIRIM_ORAN)
            and u["fiyat"] <= min(eski)
            and u["fiyat"] <= tavan(u)):
        return "dusus", ortanca
    return None, ortanca


def bildirilsin_mi(pid, fiyat, durum, tekrar_saat=None):
    once = durum["bildirilen"].get(pid)
    if not once:
        return True
    gecen = simdi() - datetime.fromisoformat(once["zaman"])
    saat = tekrar_saat or ayarlar.TEKRAR_SAAT
    return fiyat <= once["fiyat"] * (1 - ayarlar.TEKRAR_DUSUS) or gecen >= timedelta(hours=saat)


# ---------- kasa ----------

def kasa_sinir(model):
    """(hedef, üst sınır): pahalı kasalar için ayarlar.KASA_SINIR, diğerleri için genel değerler."""
    return ayarlar.KASA_SINIR.get(model, (ayarlar.KASA_HEDEF, ayarlar.KASA_TAVAN))


def kasa_tara(gecmis, durum, bugun):
    """Listedeki kasaların ürün sayfalarına bakar, fırsat varsa bildirir. Özet için en ucuzları döndürür."""
    sonuc = []
    for model, notu, urunler in ayarlar.KASALAR:
        for pid, ad, yol in urunler:
            url = SITE + yol
            try:
                saticilar = urun_detay(url)
            except RuntimeError as e:
                print("  kasa atlandı:", e)
                continue
            time.sleep(2.5)
            if not saticilar:
                continue
            fiyat, magaza = saticilar[0]
            sonuc.append({"model": model, "ad": ad, "fiyat": fiyat, "url": url})

            eski = son_gunler(gecmis.get(pid, {}).get("f", {}), 30)
            ortanca = statistics.median(eski) if eski else None
            tur = None
            hedef, ust = kasa_sinir(model)
            if fiyat <= hedef:
                tur = "hedef"
            elif (len(eski) >= ayarlar.EN_AZ_GECMIS_GUN and fiyat <= ust
                  and fiyat <= ortanca * (1 - ayarlar.KASA_INDIRIM_ORAN) and fiyat <= min(eski)):
                tur = "dusus"
            # kasada hatırlatma seyrek: sadece fiyat %2 daha düşerse ya da 7 gün geçerse
            if tur and bildirilsin_mi(pid, fiyat, durum, tekrar_saat=24 * 7):
                print(f"KASA FIRSAT: {ad} {tl(fiyat)}")
                if telegram(mesaj_kasa(model, notu, ad, url, tur, ortanca, saticilar)):
                    durum["bildirilen"][pid] = {"fiyat": fiyat, "zaman": simdi().isoformat()}

            kaydet(gecmis, pid, bugun, fiyat, ad=ad, model=model, tur="kasa", url=url)
    print(f"Taranan kasa: {len(sonuc)}")
    return sonuc


def mesaj_kasa(model, notu, ad, url, tur, ortanca, saticilar):
    baslik = "🎯 <b>KASA HEDEF FİYATTA</b>" if tur == "hedef" else "📉 <b>KASADA GERÇEK İNDİRİM</b>"
    satirlar = [baslik, f"<b>{escape(ad)}</b>", f"ℹ️ {escape(notu)}", "",
                f"💰 <b>{tl(saticilar[0][0])}</b> · {escape(saticilar[0][1])}"]
    if len(saticilar) > 1:
        satirlar.append(f"Sonraki en ucuz: {tl(saticilar[1][0])} ({escape(saticilar[1][1])}), "
                        f"{tl(saticilar[1][0] - saticilar[0][0])} daha pahalı")
    hedef, ust = kasa_sinir(model)
    satirlar.append(f"Hedef: {tl(hedef)} · Üst sınır: {tl(ust)}")
    if ortanca:
        oran = (1 - saticilar[0][0] / ortanca) * 100
        satirlar.append(f"Son 30 gün ortanca fiyat: {tl(ortanca)} (şu an %{oran:.0f} "
                        f"{'düşük' if oran >= 0 else 'yüksek'})")
    satirlar += ["", "🔗 " + bag(url, "Tüm mağazaları gör (Akakçe)")]
    return "\n".join(satirlar)


def mesaj_firsat(u, tur, ortanca, saticilar):
    baslik = "🎯 <b>BÜTÇENE UYGUN SSD</b>" if tur == "butce" else "📉 <b>GERÇEK İNDİRİM</b>"
    satirlar = [
        baslik,
        f"<b>{escape(u['model'])} {u['tb']} TB</b>",
        f"Gen{u['gen']} · {u['hiz']:,} MB/s".replace(",", ".") + f" · {SINIF_ADI[u['sinif']]}",
    ]
    if u["sinif"] == "C":
        satirlar.append("ℹ️ Oyun deposu için iyi, ana disk (Windows) için önerilmez.")
    satirlar += [
        "",
        f"💰 <b>{tl(u['fiyat'])}</b> · {escape(saticilar[0][1]) if saticilar else 'Akakçe'}",
    ]
    if len(saticilar) > 1:
        fark = saticilar[1][0] - saticilar[0][0]
        satirlar.append(f"Sonraki en ucuz: {tl(saticilar[1][0])} ({escape(saticilar[1][1])}), "
                        f"{tl(fark)} daha pahalı")
    satirlar.append(f"Bütçen: {tl(butce(u))}")
    if ortanca:
        oran = (1 - u["fiyat"] / ortanca) * 100
        satirlar.append(f"Son 30 gün ortanca fiyat: {tl(ortanca)} (şu an %{oran:.0f} "
                        f"{'düşük' if oran >= 0 else 'yüksek'})")
        if u["fiyat"] < ortanca * 0.6:
            satirlar.append("⚠️ Fiyat şüpheli derecede düşük. Satıcının puanına ve yorumlarına bak.")
    satirlar += ["", "🔗 " + bag(u["url"], "Tüm mağazaları gör (Akakçe)")]
    return "\n".join(satirlar)


def saglik_satiri(durum):
    zamanlar = sorted(datetime.fromisoformat(t) for t in durum.get("taramalar", []))
    if not zamanlar:
        return None
    noktalar = [simdi() - timedelta(hours=24)] + zamanlar
    bosluk = max((b - a).total_seconds() / 60 for a, b in zip(noktalar, noktalar[1:]))
    return f"Son 24 saatte {len(zamanlar)} tarama, en uzun ara {bosluk:.0f} dk"


def mesaj_ozet(urunler, gecmis, kasalar=(), durum=None):
    satirlar = ["📊 <b>Günlük özet</b>", f"Takip edilen SSD: {len(urunler)} · kasa: {len(kasalar)}"]
    if durum:
        if saglik_satiri(durum):
            satirlar.append("🩺 " + saglik_satiri(durum))
        kalici = sorted(m for m, k in durum.get("magaza_engel", {}).items() if k["sayi"] >= ENGEL_SINIRI)
        if kalici:
            satirlar.append("🚫 Buluttan bakılamayan mağazalar: " + ", ".join(kalici))
    B = ayarlar.BUTCELER
    for tb in ayarlar.KAPASITELER:
        for siniflar, adet, baslik, butce_yazi in (
                ("A", 3, "En sağlam (A)", f"Gen5 {tl(B['A5'][tb])}, Gen4 {tl(B['A4'][tb])}"),
                ("B", 3, "Kaliteli (B)", tl(B["B"][tb])),
                ("C", 2, "Ucuz (C)", tl(B["C"][tb]))):
            liste = sorted((u for u in urunler.values() if u["tb"] == tb and u["sinif"] in siniflar),
                           key=lambda u: u["fiyat"])
            if siniflar == "C" and not ayarlar.C_SINIFI_DAHIL:
                continue
            satirlar += ["", f"<b>{tb} TB {baslik}</b>, bütçe {butce_yazi}:"]
            for u in liste[:adet]:
                yer = f" ({escape(u['magaza'])})" if u.get("magaza") else ""
                satirlar.append(f"• {bag(u['url'], u['model'])} [{u['sinif']}]{yer}: {tl(u['fiyat'])}")
            if not liste:
                satirlar.append("• (bulunamadı)")
    if kasalar:
        satirlar += ["", f"<b>Kasalar</b> (hedef {tl(ayarlar.KASA_HEDEF)}), her modelin en ucuzu:"]
        enucuz = {}
        for k in kasalar:
            if k["model"] not in enucuz or k["fiyat"] < enucuz[k["model"]]["fiyat"]:
                enucuz[k["model"]] = k
        for k in sorted(enucuz.values(), key=lambda k: k["fiyat"]):
            satirlar.append(f"• {bag(k['url'], k['ad'])}: {tl(k['fiyat'])}")
    return "\n".join(satirlar)


# ---------- Akakçe'de olmayan mağazalar (Sinerji, İtopya, Vatan) ----------

KAPASITE = re.compile(r"\b(\d+(?:[.,]\d+)?)\s?(TB|GB)\b", re.IGNORECASE)


def kapasite_bul(ad):
    """'Samsung 1TB 990 PRO' -> 1, '2048GB' -> 2. Bulamazsa None."""
    for sayi, birim in KAPASITE.findall(ad):
        gb = float(sayi.replace(",", ".")) * (1000 if birim.upper() == "TB" else 1)
        for tb in (1, 2):
            if tb * 950 <= gb <= tb * 1100:
                return tb
    return None


def sade_ad(ad):
    """Kapasite yazılarını çıkarır, model desenleri mağaza adlarında da tutsun."""
    return re.sub(r"\s+", " ", KAPASITE.sub(" ", ad)).strip()


def magaza_karar(pid, fiyat, gecmis, hedef, tavan, oran, akakce_min):
    """Mağaza ürünü için fırsat türü ve ortanca. Akakçe'deki en ucuzdan pahalıysa fırsat sayılmaz."""
    eski = son_gunler(gecmis.get(pid, {}).get("f", {}), 30)
    ortanca = statistics.median(eski) if eski else None
    if akakce_min and fiyat >= akakce_min:
        return None, ortanca
    if fiyat <= hedef:
        return "butce", ortanca
    if (len(eski) >= ayarlar.EN_AZ_GECMIS_GUN and fiyat <= tavan
            and fiyat <= ortanca * (1 - oran) and fiyat <= min(eski)):
        return "dusus", ortanca
    return None, ortanca


def mesaj_magaza(baslik, ad, bilgi, x, akakce_min, hedef_yazi, ortanca):
    satirlar = [baslik, f"<b>{escape(ad)}</b>", *bilgi, "",
                f"💰 <b>{tl(x['fiyat'])}</b> · {escape(x['magaza'])} (Akakçe'de yok)"]
    if akakce_min:
        satirlar.append(f"Akakçe'deki en ucuz: {tl(akakce_min)}, buradan {tl(akakce_min - x['fiyat'])} daha pahalı")
    satirlar.append(hedef_yazi)
    if ortanca:
        o = (1 - x["fiyat"] / ortanca) * 100
        satirlar.append(f"Son 30 gün ortanca fiyat: {tl(ortanca)} (şu an %{o:.0f} {'düşük' if o >= 0 else 'yüksek'})")
    satirlar += ["", "🔗 " + bag(x["url"], f"Ürün sayfası ({x['magaza']})"),
                 f"Mağaza sitedeki ad: {escape(x['ad'])}"]
    return "\n".join(satirlar)


def kaydet(gecmis, pid, bugun, fiyat, **bilgi):
    kayit = gecmis.setdefault(pid, {"f": {}})
    kayit.update(bilgi)
    kayit["f"][bugun] = min(fiyat, kayit["f"].get(bugun, fiyat))


MAGAZA_OTURUM = None
ENGEL_SINIRI = 3        # art arda bu kadar turda engellenen mağaza...
ENGEL_ARA_DK = 60       # ...ancak saatte bir yeniden denenir


def magaza_engel_kontrol(durum, engelli, denenen):
    """Engel sayaçlarını günceller. Engel başlayınca bir kez, kalkınca bir kez haber verir (her gün değil)."""
    kayit = durum.setdefault("magaza_engel", {})
    acilan = []
    for m in denenen:
        k = kayit.setdefault(m, {"sayi": 0, "son": ""})
        k["son"] = simdi().isoformat()
        if m in engelli:
            k["sayi"] += 1
        else:
            if k["sayi"] >= ENGEL_SINIRI:
                acilan.append(m)
            k["sayi"] = 0
    kalici = sorted(m for m, k in kayit.items() if k["sayi"] >= ENGEL_SINIRI)
    bildirilen = set(durum.get("magaza_uyari_liste", []))
    if durum.pop("magaza_uyari", None):   # eski sürüm uyarıyı zaten göndermişti
        bildirilen |= set(kalici)
    yeni = [m for m in kalici if m not in bildirilen]
    if yeni and telegram("⚠️ Şu mağazalar bulut sunucusunu engelliyor, oralara bakamıyorum: " + ", ".join(yeni)
                         + ".\nAkakçe taraması normal devam ediyor. Saatte bir sessizce yeniden deneyeceğim, "
                           "açılırsa haber veririm."):
        bildirilen |= set(yeni)
    if acilan and telegram("✅ Şu mağazalara yeniden bakabiliyorum: " + ", ".join(sorted(acilan)) + "."):
        bildirilen -= set(acilan)
    durum["magaza_uyari_liste"] = sorted(bildirilen)


def magaza_atlanacak(durum):
    """Sürekli engelleyen ve son denemesinden beri 1 saat geçmemiş mağazalar."""
    atla = set()
    for m, k in durum.get("magaza_engel", {}).items():
        if k["sayi"] >= ENGEL_SINIRI and k["son"]:
            if simdi() - datetime.fromisoformat(k["son"]) < timedelta(minutes=ENGEL_ARA_DK):
                atla.add(m)
    return atla


def magaza_tara(urunler, kasalar, gecmis, durum, bugun, kasa_da=True):
    """Sinerji, İtopya ve Vatan'daki listedeki SSD ve kasaları bulur, fırsat varsa bildirir."""
    global MAGAZA_OTURUM
    import magazalar
    if MAGAZA_OTURUM is None:
        MAGAZA_OTURUM = magazalar.oturum_ac(OTURUM)
    ek_ssd, ek_kasa = [], []
    atla = magaza_atlanacak(durum)
    denenen = [m for m in magazalar.MAGAZALAR if m not in atla]
    if atla:
        print("  engelli olduğu için bu tur atlanan mağazalar:", ", ".join(sorted(atla)))

    # --- SSD ---
    akakce_ssd = {}
    for u in urunler.values():
        k = (u["model"], u["tb"])
        akakce_ssd[k] = min(u["fiyat"], akakce_ssd.get(k, u["fiyat"]))
    liste, engelli = magazalar.tara(MAGAZA_OTURUM, "ssd", atla)
    for x in liste:
        tb = kapasite_bul(x["ad"])
        m = model_bul(sade_ad(x["ad"])) if tb in ayarlar.KAPASITELER else None
        if not m:
            continue
        u = {"ad": x["ad"], "tb": tb, "fiyat": x["fiyat"], "url": x["url"], **m}
        pid = "m:" + x["url"]
        ek_ssd.append({**u, "magaza": x["magaza"]})
        akakce_min = akakce_ssd.get((m["model"], tb))
        b = butce(u)
        tur, ortanca = magaza_karar(pid, x["fiyat"], gecmis, b, tavan(u),
                                    ayarlar.BUYUK_INDIRIM_ORAN, akakce_min)
        if tur and bildirilsin_mi(pid, x["fiyat"], durum):
            print(f"MAĞAZA FIRSAT: {x['magaza']} {x['ad']} {tl(x['fiyat'])}")
            baslik = "🎯 <b>BÜTÇENE UYGUN SSD</b>" if tur == "butce" else "📉 <b>GERÇEK İNDİRİM</b>"
            bilgi = [f"{escape(m['model'])} {tb} TB · Gen{m['gen']} · "
                     + f"{m['hiz']:,} MB/s".replace(",", ".") + f" · {SINIF_ADI[m['sinif']]}"]
            if m["sinif"] == "C":
                bilgi.append("ℹ️ Oyun deposu için iyi, ana disk (Windows) için önerilmez.")
            if telegram(mesaj_magaza(baslik, f"{m['model']} {tb} TB", bilgi, x, akakce_min,
                                     f"Bütçen: {tl(b)}", ortanca)):
                durum["bildirilen"][pid] = {"fiyat": x["fiyat"], "zaman": simdi().isoformat()}
        kaydet(gecmis, pid, bugun, x["fiyat"], ad=x["ad"], model=m["model"], tb=tb, url=x["url"],
               magaza=x["magaza"])

    # --- kasa ---
    notlar = {model: notu for model, notu, _ in ayarlar.KASALAR}
    akakce_kasa = {}
    for k in kasalar:
        akakce_kasa[k["model"]] = min(k["fiyat"], akakce_kasa.get(k["model"], k["fiyat"]))
    liste, engelli2 = magazalar.tara(MAGAZA_OTURUM, "kasa", atla | engelli) if kasa_da else ([], set())
    engelli |= engelli2
    for x in liste:
        if re.search(r"\b\d{3,4}\s?W\b", x["ad"], re.IGNORECASE):   # güç kaynaklı paketleri atla
            continue
        model = next((md for md, desen in ayarlar.KASA_DESEN.items()
                      if re.search(desen, x["ad"], re.IGNORECASE)), None)
        if not model:
            continue
        pid = "m:" + x["url"]
        ek_kasa.append({"model": model, "ad": f"{x['ad']} ({x['magaza']})", "fiyat": x["fiyat"], "url": x["url"]})
        akakce_min = akakce_kasa.get(model)
        hedef, ust = kasa_sinir(model)
        tur, ortanca = magaza_karar(pid, x["fiyat"], gecmis, hedef, ust,
                                    ayarlar.KASA_INDIRIM_ORAN, akakce_min)
        if tur and bildirilsin_mi(pid, x["fiyat"], durum, tekrar_saat=24 * 7):
            print(f"MAĞAZA KASA FIRSAT: {x['magaza']} {x['ad']} {tl(x['fiyat'])}")
            baslik = "🎯 <b>KASA HEDEF FİYATTA</b>" if tur == "butce" else "📉 <b>KASADA GERÇEK İNDİRİM</b>"
            if telegram(mesaj_magaza(baslik, model, [f"ℹ️ {escape(notlar.get(model, ''))}"], x, akakce_min,
                                     f"Hedef: {tl(hedef)} · Üst sınır: {tl(ust)}",
                                     ortanca)):
                durum["bildirilen"][pid] = {"fiyat": x["fiyat"], "zaman": simdi().isoformat()}
        kaydet(gecmis, pid, bugun, x["fiyat"], ad=x["ad"], model=model, tur="kasa", url=x["url"],
               magaza=x["magaza"])

    magaza_engel_kontrol(durum, engelli, denenen)
    print(f"Mağazalarda listedeki SSD: {len(ek_ssd)}, kasa: {len(ek_kasa)}"
          + (f" (engelleyen: {', '.join(sorted(engelli))})" if engelli else ""))
    return ek_ssd, ek_kasa


# ---------- telegram ----------

def tg_bilgi():
    yerel = oku(KOK / "gizli.json", {})   # bilgisayarda çalışırken kurulum.py'nin kaydettiği bilgiler
    return (os.environ.get("TELEGRAM_TOKEN") or yerel.get("TELEGRAM_TOKEN"),
            os.environ.get("TELEGRAM_CHAT_ID") or yerel.get("TELEGRAM_CHAT_ID"))


def telegram(metin):
    token, sohbet = tg_bilgi()
    if KURU or not token or not sohbet:
        print("----- (gönderilmedi, sadece ekrana) -----\n" + re.sub(r"<[^>]+>", "", metin) + "\n")
        return True
    for deneme in range(2):
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=20, data={
                "chat_id": sohbet, "text": metin, "parse_mode": "HTML", "disable_web_page_preview": "true",
            })
            if r.ok:
                return True
            print("Telegram hatası:", r.status_code, r.text[:200])
        except requests.RequestException as e:
            print("Telegram bağlantı hatası:", str(e).replace(token, "***"))
        time.sleep(5)
    return False


# ---------- Telegram'dan gelen komutlar (/firsat, /ozet) ----------

SON = {}          # son taramanın sonuçları: komutlara cevap verirken kullanılır
TG_OFFSET = None  # Telegram'da okunan son mesajın sırası
KOMUT_ESKI_DK = 30   # bundan eski mesajlara cevap verme (bot kapalıyken yazılanlar)

YARDIM = ("🤖 <b>Komutlar</b>\n"
          "/firsat · şu anki fırsatlar: bütçe altındakiler ve son 30 güne göre en çok düşenler\n"
          "/ozet · günlük özetin aynısı, hemen\n"
          "Bot 5 dakikada bir tarar; cevap genelde birkaç saniyede, tarama sürerken 1-3 dakikada gelir.")


def mesaj_firsatlar(urunler, gecmis, kasalar, zaman):
    satirlar = [f"🔥 <b>Anlık fırsatlar</b> (son tarama {zaman:%H:%M})"]
    alt = sorted((u for u in urunler.values() if u["sinif"] != "C" and u["fiyat"] <= butce(u)),
                 key=lambda u: (u["sinif"], u["tb"], u["fiyat"]))
    kasa_alt = {}
    for k in kasalar:
        if k["fiyat"] <= kasa_sinir(k["model"])[0] and (k["model"] not in kasa_alt
                                                        or k["fiyat"] < kasa_alt[k["model"]]["fiyat"]):
            kasa_alt[k["model"]] = k
    satirlar += ["", "<b>✅ Bütçenin altında</b>"]
    for u in alt:
        yer = f" ({escape(u['magaza'])})" if u.get("magaza") else ""
        satirlar.append(f"• {bag(u['url'], u['model'])} {u['tb']} TB [{u['sinif']}]{yer}: <b>{tl(u['fiyat'])}</b> "
                        f"(bütçe {tl(butce(u))})")
    for k in sorted(kasa_alt.values(), key=lambda k: k["fiyat"]):
        satirlar.append(f"• Kasa: {bag(k['url'], k['ad'])}: <b>{tl(k['fiyat'])}</b> "
                        f"(hedef {tl(kasa_sinir(k['model'])[0])})")
    if not alt and not kasa_alt:
        satirlar.append("• Şu an bütçenin altında ürün yok.")

    # son 30 günün ortancasına göre en çok düşenler (en az 5 günlük kayıt)
    dusen = []
    for pid, u in urunler.items():
        if u["sinif"] == "C" or pid.startswith("m:"):
            continue
        eski = son_gunler(gecmis.get(pid, {}).get("f", {}), 30)
        if len(eski) >= ayarlar.EN_AZ_GECMIS_GUN:
            ortanca = statistics.median(eski)
            oran = 1 - u["fiyat"] / ortanca
            if oran >= 0.05:
                dusen.append((oran, u, ortanca))
    satirlar += ["", "<b>📉 Son 30 güne göre en çok düşenler</b>"]
    for oran, u, ortanca in sorted(dusen, key=lambda x: -x[0])[:6]:
        satirlar.append(f"• {bag(u['url'], u['model'])} {u['tb']} TB [{u['sinif']}]: {tl(u['fiyat'])} "
                        f"(normalde {tl(ortanca)}, %{oran * 100:.0f} düşük)")
    if not dusen:
        satirlar.append("• %5'ten fazla düşen yok (yeni eklenen modellerin 5 günlük kaydı birikmeli).")
    satirlar += ["", "Tam liste: /ozet"]
    return "\n".join(satirlar)


def komutlari_dinle(bitis):
    """bitis zamanına kadar Telegram'a gelen komutları bekler ve cevaplar (taramalar arasındaki boşlukta)."""
    global TG_OFFSET
    token, sohbet = tg_bilgi()
    if KURU or not token or not sohbet:
        time.sleep(max(0, bitis - time.time()))
        return
    api = f"https://api.telegram.org/bot{token}"
    if TG_OFFSET is None:   # iş başında bir kez: komut menüsünü kur
        try:
            requests.post(f"{api}/setMyCommands", timeout=20, json={"commands": [
                {"command": "firsat", "description": "Şu anki fırsatlar"},
                {"command": "ozet", "description": "Özet, hemen"},
                {"command": "yardim", "description": "Komutlar"}]})
        except requests.RequestException:
            pass
    while True:
        kalan = bitis - time.time()
        bekle = int(min(25, kalan))
        sor = time.time()
        try:
            r = requests.get(f"{api}/getUpdates", timeout=bekle + 15, params={
                "timeout": max(0, bekle), "offset": TG_OFFSET, "allowed_updates": '["message"]'})
            if not r.ok:
                print("Telegram dinleme hatası:", r.status_code, r.text[:150])
            guncel = r.json().get("result", []) if r.ok else []
        except (requests.RequestException, ValueError) as e:
            print("Telegram dinleme hatası:", str(e).replace(token, "***"))
            guncel = []
        # Telegram beklemeden boş döndüyse (hata vb.) onu sürekli sormamak için biraz dur
        if not guncel and bekle > 0 and time.time() - sor < bekle - 2:
            time.sleep(min(10, max(0, bitis - time.time())))
        for g in guncel:
            TG_OFFSET = g["update_id"] + 1
            m = g.get("message") or {}
            if str(m.get("chat", {}).get("id")) != str(sohbet):   # sadece senin sohbetin
                continue
            if time.time() - m.get("date", 0) > KOMUT_ESKI_DK * 60:
                continue
            metin = (m.get("text") or "").lower().split("@")[0].strip()
            if not SON:
                cevap = "⏳ İlk tarama daha bitmedi, 1-2 dakika sonra tekrar yaz."
            elif metin.startswith("/firsat") or "fırsat" in metin or "firsat" in metin:
                cevap = mesaj_firsatlar(SON["urunler"], SON["gecmis"], SON["kasalar"], SON["zaman"])
            elif metin.startswith("/ozet") or "özet" in metin or "ozet" in metin:
                cevap = mesaj_ozet(SON["urunler"], SON["gecmis"], SON["kasalar"], SON["durum"])
            else:
                cevap = YARDIM
            print("Komut:", metin[:30])
            telegram(cevap)
        if bekle <= 0:
            return


# ---------- ana akış ----------

def main():
    gecmis = oku(GECMIS_DOSYA, {})
    durum = oku(DURUM_DOSYA, {"bildirilen": {}, "son_ozet": "", "son_hata": ""})
    bugun = simdi().strftime("%Y-%m-%d")

    try:
        urunler, toplam = kategori_tara()
        if toplam == 0 or not urunler:
            raise RuntimeError("Akakçe sayfası boş geldi (site değişmiş ya da engellemiş olabilir).")
    except Exception as e:
        print("HATA:", e)
        if durum.get("son_hata") != bugun and not KURU:
            if telegram(f"⚠️ SSD botu bugün Akakçe'yi tarayamadı.\n{escape(str(e))[:300]}"):
                durum["son_hata"] = bugun
            yaz(DURUM_DOSYA, durum)
        return False

    for pid, u in urunler.items():
        tur, ortanca = degerlendir(pid, u, gecmis)
        if tur and bildirilsin_mi(pid, u["fiyat"], durum):
            try:
                saticilar = urun_detay(u["url"])
            except RuntimeError as e:   # sayfa açılmadıysa liste fiyatıyla devam et
                print("  ürün sayfası alınamadı:", e)
                saticilar = None
            time.sleep(1.5)
            if saticilar == []:          # sayfa açıldı ama stokta satıcı yok
                tur = None
            elif saticilar:
                u["fiyat"] = saticilar[0][0]   # güncel ve stokta olan en ucuz fiyat
                tur, ortanca = degerlendir(pid, u, gecmis)
                if tur and not bildirilsin_mi(pid, u["fiyat"], durum):
                    tur = None
            if tur:
                print(f"FIRSAT: {u['ad']} {tl(u['fiyat'])}")
                if telegram(mesaj_firsat(u, tur, ortanca, saticilar or [])):
                    durum["bildirilen"][pid] = {"fiyat": u["fiyat"], "zaman": simdi().isoformat()}

        kaydet(gecmis, pid, bugun, u["fiyat"], ad=u["ad"], model=u["model"], tb=u["tb"], url=u["url"])

    # kasalar 15 dakikada bir (fiyatları dakikada tükenmez, Akakçe'yi de yormayalım)
    kasa_zamani = ("--ozet" in sys.argv or not durum.get("son_kasa")
                   or simdi() - datetime.fromisoformat(durum["son_kasa"]) >= timedelta(minutes=KASA_ARA_DK - 1))
    if getattr(ayarlar, "KASALAR", None) and kasa_zamani:
        kasalar = kasa_tara(gecmis, durum, bugun)
        durum["son_kasa"] = simdi().isoformat()
        durum["kasa_son_liste"] = kasalar
    else:
        kasalar = durum.get("kasa_son_liste", [])

    ozet_urunler = dict(urunler)
    if getattr(ayarlar, "MAGAZA_TARA", False):
        try:
            ek_ssd, ek_kasa = magaza_tara(urunler, kasalar, gecmis, durum, bugun, kasa_da=kasa_zamani)
            ozet_urunler.update({"m:" + u["url"]: u for u in ek_ssd})
            kasalar = kasalar + ek_kasa
        except Exception as e:   # mağaza sitesi bozulursa Akakçe taraması yine de kaydedilsin
            print("Mağaza taraması hatası:", e)

    # 120 günden eski fiyatları, boş kalan ürünleri ve 30 günden eski bildirim kayıtlarını sil
    sinir = (simdi() - timedelta(days=120)).strftime("%Y-%m-%d")
    for pid in list(gecmis):
        gecmis[pid]["f"] = {k: v for k, v in gecmis[pid]["f"].items() if k >= sinir}
        if not gecmis[pid]["f"]:
            del gecmis[pid]
    eski = simdi() - timedelta(days=30)
    durum["bildirilen"] = {k: v for k, v in durum["bildirilen"].items()
                           if datetime.fromisoformat(v["zaman"]) >= eski}

    # bot sağlığı: son 24 saatteki taramalar
    gun_once = simdi() - timedelta(hours=24)
    durum["taramalar"] = [t for t in durum.get("taramalar", []) if datetime.fromisoformat(t) >= gun_once]
    durum["taramalar"].append(simdi().isoformat())

    SON.update(urunler=ozet_urunler, gecmis=gecmis, kasalar=kasalar, durum=durum, zaman=simdi())

    if "--ozet" in sys.argv or (simdi().hour >= ayarlar.GUNLUK_OZET_SAATI and durum.get("son_ozet") != bugun):
        if telegram(mesaj_ozet(ozet_urunler, gecmis, kasalar, durum)):
            durum["son_ozet"] = bugun

    if not KURU:   # deneme çalıştırması kayıtları değiştirmesin
        yaz(GECMIS_DOSYA, gecmis)
        yaz(DURUM_DOSYA, durum)
    return True


def dongu(dakika_toplam, aralik_dk):
    """Sunucuda: dakika_toplam boyunca her aralik_dk dakikada bir tarar."""
    bitis = time.time() + dakika_toplam * 60
    basarili = False
    while True:
        bas = time.time()
        print(f"\n=== Tarama {simdi():%H:%M} ===")
        try:
            basarili = main() or basarili
        except Exception as e:   # tek bir tarama hatası döngüyü durdurmasın
            print("Beklenmeyen hata:", e)
        sonraki = bas + aralik_dk * 60
        if sonraki >= bitis:
            komutlari_dinle(time.time())   # okunan mesajları onayla, sonraki iş tekrar cevaplamasın
            return basarili
        komutlari_dinle(sonraki)


if __name__ == "__main__":
    if "--dongu" in sys.argv:
        # --dongu 55 5  -> 55 dakika boyunca 5 dakikada bir
        i = sys.argv.index("--dongu")
        sure, aralik = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        sys.exit(0 if dongu(sure, aralik) else 1)
    sys.exit(0 if main() else 1)
