"""SSD fiyat takipçisi: Akakçe'deki tüm mağaza fiyatlarına bakar, gerçek indirimde Telegram'a yazar.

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
    VERI.mkdir(exist_ok=True)
    dosya.write_text(json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def tl(x):
    return f"{x:,.0f}".replace(",", ".") + " TL"


def fiyat_coz(metin):
    """'25.312 ,67 TL +22 FİYAT' -> 25312.67"""
    m = re.search(r"(\d{1,3}(?:\.\d{3})*|\d+)\s*,\s*(\d{2})", metin or "")
    if not m:
        return None
    return float(m.group(1).replace(".", "") + "." + m.group(2))


def getir(url, deneme=3):
    """Sayfayı getirir. Yönlendirme (sayfa bitti) ya da hata olursa None."""
    for i in range(deneme):
        try:
            r = OTURUM.get(url, timeout=25, allow_redirects=False)
            if r.status_code == 200:
                return BeautifulSoup(r.content, "html.parser")
            if r.status_code in (301, 302, 404):
                return None
            print(f"  uyarı: {url} -> {r.status_code}")
        except requests.RequestException as e:
            print(f"  uyarı: {url} -> {e}")
        time.sleep(3 * (i + 1))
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
    for tb in sorted(ayarlar.BUTCE):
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
    soup = getir(url)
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
        stokta = stok is None or "stokta" in stok.get_text().lower()
        if f and stokta:
            saticilar.append((f, magaza))
    saticilar.sort()
    return saticilar


# ---------- karar ----------

def son_gunler(fiyatlar, gun):
    sinir = (simdi() - timedelta(days=gun)).strftime("%Y-%m-%d")
    bugun = simdi().strftime("%Y-%m-%d")
    return [v for k, v in fiyatlar.items() if sinir <= k < bugun]


def butce(u):
    return (ayarlar.BUTCE_C if u["sinif"] == "C" else ayarlar.BUTCE)[u["tb"]]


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
            and u["fiyat"] <= butce_ * ayarlar.BUYUK_INDIRIM_TAVAN):
        return "dusus", ortanca
    return None, ortanca


def bildirilsin_mi(pid, fiyat, durum):
    once = durum["bildirilen"].get(pid)
    if not once:
        return True
    gecen = simdi() - datetime.fromisoformat(once["zaman"])
    return fiyat <= once["fiyat"] * (1 - ayarlar.TEKRAR_DUSUS) or gecen >= timedelta(hours=ayarlar.TEKRAR_SAAT)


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
    satirlar += ["", f"🔗 <a href=\"{u['url']}\">Tüm mağazaları gör (Akakçe)</a>"]
    return "\n".join(satirlar)


def mesaj_ozet(urunler, gecmis):
    satirlar = ["📊 <b>Günlük SSD özeti</b>", f"Takip edilen ürün: {len(urunler)}"]
    for tb in sorted(ayarlar.BUTCE):
        for siniflar, adet, baslik, butceler in (("AB", 4, "Sağlam (A/B)", ayarlar.BUTCE),
                                                  ("C", 2, "Ucuz (C)", ayarlar.BUTCE_C)):
            liste = sorted((u for u in urunler.values() if u["tb"] == tb and u["sinif"] in siniflar),
                           key=lambda u: u["fiyat"])
            if siniflar == "C" and not ayarlar.C_SINIFI_DAHIL:
                continue
            satirlar += ["", f"<b>{tb} TB {baslik}</b>, bütçe {tl(butceler[tb])}:"]
            for u in liste[:adet]:
                satirlar.append(f"• <a href=\"{u['url']}\">{escape(u['model'])}</a> [{u['sinif']}]: {tl(u['fiyat'])}")
            if not liste:
                satirlar.append("• (bulunamadı)")
    return "\n".join(satirlar)


# ---------- telegram ----------

def telegram(metin):
    yerel = oku(KOK / "gizli.json", {})   # bilgisayarda çalışırken kurulum.py'nin kaydettiği bilgiler
    token = os.environ.get("TELEGRAM_TOKEN") or yerel.get("TELEGRAM_TOKEN")
    sohbet = os.environ.get("TELEGRAM_CHAT_ID") or yerel.get("TELEGRAM_CHAT_ID")
    if KURU or not token or not sohbet:
        print("----- (gönderilmedi, sadece ekrana) -----\n" + re.sub(r"<[^>]+>", "", metin) + "\n")
        return
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=20, data={
        "chat_id": sohbet, "text": metin, "parse_mode": "HTML", "disable_web_page_preview": "true",
    })
    if not r.ok:
        print("Telegram hatası:", r.status_code, r.text[:200])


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
        if durum.get("son_hata") != bugun:
            telegram(f"⚠️ SSD botu bugün Akakçe'yi tarayamadı.\n{escape(str(e))[:300]}")
            durum["son_hata"] = bugun
            yaz(DURUM_DOSYA, durum)
        return False

    for pid, u in urunler.items():
        tur, ortanca = degerlendir(pid, u, gecmis)
        if tur and bildirilsin_mi(pid, u["fiyat"], durum):
            saticilar = urun_detay(u["url"])
            time.sleep(1.5)
            if saticilar:
                u["fiyat"] = saticilar[0][0]   # güncel ve stokta olan en ucuz fiyat
                tur, ortanca = degerlendir(pid, u, gecmis)
            if tur:
                print(f"FIRSAT: {u['ad']} {tl(u['fiyat'])}")
                telegram(mesaj_firsat(u, tur, ortanca, saticilar))
                durum["bildirilen"][pid] = {"fiyat": u["fiyat"], "zaman": simdi().isoformat()}

        kayit = gecmis.setdefault(pid, {"f": {}})
        kayit.update({"ad": u["ad"], "model": u["model"], "tb": u["tb"], "url": u["url"]})
        kayit["f"][bugun] = min(u["fiyat"], kayit["f"].get(bugun, u["fiyat"]))

    # 120 günden eski kayıtları sil
    sinir = (simdi() - timedelta(days=120)).strftime("%Y-%m-%d")
    for kayit in gecmis.values():
        kayit["f"] = {k: v for k, v in kayit["f"].items() if k >= sinir}

    if "--ozet" in sys.argv or (simdi().hour >= ayarlar.GUNLUK_OZET_SAATI and durum.get("son_ozet") != bugun):
        telegram(mesaj_ozet(urunler, gecmis))
        durum["son_ozet"] = bugun

    yaz(GECMIS_DOSYA, gecmis)
    if not KURU:   # deneme çalıştırması "bildirildi" sayılmasın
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
            return basarili
        time.sleep(max(0, sonraki - time.time()))


if __name__ == "__main__":
    if "--dongu" in sys.argv:
        # --dongu 55 5  -> 55 dakika boyunca 5 dakikada bir
        i = sys.argv.index("--dongu")
        sure, aralik = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        sys.exit(0 if dongu(sure, aralik) else 1)
    sys.exit(0 if main() else 1)
