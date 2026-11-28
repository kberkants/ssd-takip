"""Akakçe'de olmayan mağazaları (Sinerji, İtopya, Vatan) doğrudan tarar.

Her mağaza için SSD ve kasa kategorisini sayfa sayfa gezer, (ad, fiyat, bağlantı) listesi döndürür.
Hangi ürünün takip listesinde olduğuna takip.py karar verir.
"""
import re
import time

from bs4 import BeautifulSoup

class Engel(Exception):
    """Site bizi engelledi (403/429)."""


def oturum_ac(yedek):
    """Tarayıcı gibi görünen oturum (bazı siteler sunucu isteklerini engelliyor). Yoksa normal oturum."""
    try:
        from curl_cffi import requests as creq
        return creq.Session(impersonate="chrome")
    except Exception:
        return yedek


STOK_YOK = re.compile(r"t[üu]kendi|stokta yok|stok yok|gelince haber", re.IGNORECASE)


def _fiyat(metin):
    """'16.023', '8.143,20 TL', '₺ 4.654' -> float"""
    m = re.search(r"\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d+(?:,\d{1,2})?", (metin or "").replace("\xa0", " "))
    if not m:
        return None
    return float(m.group(0).replace(".", "").replace(",", "."))


def _gez(oturum, ilk_url, sayfa_url, ayikla, en_fazla=25):
    """Sayfa sayfa gezer; yeni ürün gelmeyince durur."""
    gorulen, sonuc = set(), []
    for n in range(1, en_fazla + 1):
        if n > 1 and not sayfa_url:   # tek sayfada hepsi geliyor
            break
        url = ilk_url if n == 1 else sayfa_url.format(n=n)
        try:
            r = oturum.get(url, timeout=25)
        except Exception as e:  # ağ hatası: bu mağazayı bu tur atla
            print(f"  uyarı: {url} -> {e}")
            break
        if r.status_code != 200:
            if n == 1:
                print(f"  uyarı: {url} -> {r.status_code}")
                if r.status_code in (403, 429, 503):
                    raise Engel(r.status_code)
            break
        yeni = 0
        for ad, fiyat, link, stokta in ayikla(BeautifulSoup(r.content, "html.parser")):
            if link in gorulen:
                continue
            gorulen.add(link)
            yeni += 1
            if fiyat and stokta:
                sonuc.append({"ad": ad, "fiyat": fiyat, "url": link})
        if yeni == 0:
            break
        time.sleep(1.0)
    return sonuc


# ---------- Sinerji ----------

def _sinerji(soup):
    for art in soup.select("article.product"):
        a = art.select_one(".title a")
        f = art.select_one(".price")
        if not a:
            continue
        stokta = not STOK_YOK.search(art.get_text(" ")) and art.select_one("button.addToCart") is not None
        yield a.get_text(" ", strip=True), _fiyat(f.get_text(" ", strip=True) if f else ""), \
            "https://www.sinerji.gen.tr" + a["href"], stokta


# ---------- İtopya ----------

def _itopya(soup):
    for p in soup.select("div.product[data-urun-id]"):
        a = p.select_one("a.title")
        f = p.select_one(".product-price")
        if not a:
            continue
        stokta = not STOK_YOK.search(p.get_text(" "))
        href = a["href"]
        yield a.get_text(" ", strip=True), _fiyat(f.get_text(" ", strip=True) if f else ""), \
            href if href.startswith("http") else "https://www.itopya.com" + href, stokta


# ---------- Vatan ----------

def _vatan(soup):
    for p in soup.select("div.product-list"):
        ad = p.select_one(".product-list__product-name")
        f = p.select_one(".product-list__price")
        a = p.select_one("a.product-list-link") or p.find("a", href=True)
        if not ad or not a:
            continue
        stokta = not STOK_YOK.search(p.get_text(" "))
        href = a["href"]
        yield ad.get_text(" ", strip=True), _fiyat(f.get_text(" ", strip=True) if f else ""), \
            href if href.startswith("http") else "https://www.vatanbilgisayar.com" + href, stokta


MAGAZALAR = {
    "Sinerji": {
        "ssd": ("https://www.sinerji.gen.tr/ssd-disk-c-2147", "https://www.sinerji.gen.tr/ssd-disk-c-2147?px={n}"),
        "kasa": ("https://www.sinerji.gen.tr/bilgisayar-kasasi-c-2027",
                 "https://www.sinerji.gen.tr/bilgisayar-kasasi-c-2027?px={n}"),
        "ayikla": _sinerji,
    },
    "İtopya": {
        # İtopya'da ?pg=N ilk N sayfayı birden getiriyor; pg=40 ile hepsi tek seferde gelir
        "ssd": ("https://www.itopya.com/ssd_k20?pg=40", None),
        "kasa": ("https://www.itopya.com/bilgisayar-kasalari_k16?pg=40", None),
        "ayikla": _itopya,
    },
    "Vatan": {
        "ssd": ("https://www.vatanbilgisayar.com/solid-state-disk/",
                "https://www.vatanbilgisayar.com/solid-state-disk/?page={n}"),
        "kasa": ("https://www.vatanbilgisayar.com/bilgisayar-kasasi/",
                 "https://www.vatanbilgisayar.com/bilgisayar-kasasi/?page={n}"),
        "ayikla": _vatan,
    },
}


def tara(oturum, tur, atla=()):
    """tur: 'ssd' ya da 'kasa'. ([{'magaza','ad','fiyat','url'}, ...], {engelleyen mağazalar}) döndürür."""
    hepsi, engelli = [], set()
    for magaza, ay in MAGAZALAR.items():
        if magaza in atla:
            continue
        ilk, sonraki = ay[tur]
        try:
            liste = _gez(oturum, ilk, sonraki, ay["ayikla"])
        except Engel:
            engelli.add(magaza)
            liste = []
        except Exception as e:  # bir mağaza bozulursa diğerleri yine taransın
            print(f"  {magaza} {tur} taranamadı: {e}")
            liste = []
        for x in liste:
            x["magaza"] = magaza
        print(f"  {magaza} {tur}: {len(liste)} stokta ürün")
        hepsi += liste
    return hepsi, engelli
