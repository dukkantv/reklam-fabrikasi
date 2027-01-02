"""Gizli Tarih | History Maps — haftalık üretim planı.

Düzen (Levent, 30 Kas 2026): Pazar ~30 dk uzun video, Salı + Perşembe 8–10 dk, diğer günler Shorts.
Her tür için sıralı bir liste var; durum.json hangisinde kalındığını tutar. Aynı videoyu iki kez yapmaz;
liste biterse haftalık araştırma görevi yenilerini ekler (biterse en baştan farklı bölge/kırpımla döner).

  python3 harita/plan.py gunun_turu            → kisa | orta | uzun (Türkiye saatiyle bugüne göre)
  python3 harita/plan.py sonraki <tur> <çıktı.json>   → sıradaki videonun seri dosyasını yazar, durumu ilerletir
"""
import datetime as dt
import json
import os
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
SERI = os.path.join(KOK, "seriler")
DURUM = os.path.join(KOK, "durum.json")
TR = dt.timezone(dt.timedelta(hours=3))

YILLAR = [-2000, -1500, -1000, -700, -500, -400, -323, -300, -200, -100, -1, 100, 200, 300, 400, 500, 600, 700,
          800, 900, 1000, 1100, 1200, 1279, 1300, 1400, 1492, 1500, 1530, 1600, 1650, 1700, 1715, 1783, 1800,
          1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000, 2010]
KUNYE = "Borders approximate · Data: historical-basemaps (aourednik)"

# Bölgeler: (Türkçe ad, İngilizce ad, [lon0, lon1, lat0, lat1])
BOLGE = {
    "anadolu": ("Anadolu", "Anatolia", [24, 46, 34, 43.5]),
    "balkanlar": ("Balkanlar", "The Balkans", [13, 30, 36, 47.5]),
    "ortadogu": ("Orta Doğu", "The Middle East", [25, 62, 12, 42]),
    "ortaasya": ("Orta Asya · Türk Yurdu", "Central Asia", [46, 92, 32, 55]),
    "avrupa": ("Avrupa", "Europe", [-12, 42, 34, 62]),
    "akdeniz": ("Akdeniz Dünyası", "The Mediterranean", [-8, 38, 28, 47]),
    "iber": ("İber Yarımadası", "Iberia", [-10, 4.5, 35.5, 44]),
    "italya": ("İtalya", "Italy", [6, 19, 36.5, 47.2]),
    "kuzeyafrika": ("Kuzey Afrika", "North Africa", [-12, 36, 18, 38]),
    "hindistan": ("Hindistan", "India", [66, 92, 6, 36]),
    "cin": ("Çin", "China", [96, 126, 18, 46]),
    "kafkasya": ("Kafkasya", "The Caucasus", [37, 51, 38, 45]),
    "asya": ("Asya", "Asia", [40, 150, 0, 60]),
    "afrika": ("Afrika", "Africa", [-20, 52, -36, 38]),
    "amerika": ("Amerika Kıtası", "The Americas", [-130, -32, -56, 62]),
    "avrasya": ("Avrasya", "Eurasia", [-12, 145, 5, 70]),
}

# Sıralar (her tür kendi listesinde ilerler). "imp:" = tek imparatorluk serisi (seriler/<ad>.json),
# "bolge:" = bölgenin MÖ 2000 → 2010 haritası (dünya modu, her devlet kendi renginde).
# 11 Ara 2026 (Levent onayı): History Maps yalnız Shorts; 25–30 sn, tek imparatorluğun yükselişi/çöküşü öne.
# (Rakip veri: 20–27 sn tek imparatorluk videoları kendi ortalamasının 17–31 katı; bizim 58 sn'lik videolarda
#  izleyici ortalama 24–30 sn kalıyordu.) Uzun ve orta videolar şimdilik üretilmez.
# 19 Ara 2026 haftalık görev: bekleyen imparatorluk kalmadı → fransa + pers, durum'daki sıranın hemen ilerisine (8, 9) eklendi.
# 24 Ara 2026: tek imparatorluk videoları 2.100–2.700 izleniyor → babur + isvec + qing sıradaki yere (12, 13, 14) eklendi. Denenip bırakılanlar:
#   Emevi/Abbasi (veri setinin 700 haritası İran'ı hâlâ Sasani gösteriyor), Hollanda (sömürgeler dikey ekranda çok küçük kalıyor).
# 26 Ara 2026 haftalık görev: bekleyen imparatorluk kalmadı → portekiz + habsburg sıradaki yere (15, 16) eklendi.
# 1 Oca 2027: bölge videoları 300'ün altında, imparatorluklar 1.000–2.700 izleniyor → han + kartaca + lehistan sıradaki yere (21, 22, 23); ortadogu çıkarıldı.
# 2 Oca 2027 haftalık görev: kartaca + lehistan'dan sonra bekleyen imparatorluk kalmıyordu → kutsalroma + safevi (24, 25), bölgelerden önce.
SIRA = {
    "kisa": ["imp:mogol", "imp:bizans", "imp:rusya", "imp:ispanya", "imp:ingiliz", "imp:osmanli", "imp:roma",
             "bolge:balkanlar", "imp:fransa", "imp:pers", "bolge:anadolu", "bolge:kafkasya",
             "imp:babur", "imp:isvec", "imp:qing", "imp:portekiz", "imp:habsburg", "bolge:ortaasya", "bolge:iber", "bolge:italya",
             "bolge:kuzeyafrika", "imp:han", "imp:kartaca", "imp:lehistan", "imp:kutsalroma", "imp:safevi", "bolge:cin", "bolge:hindistan"],
    "orta": ["imp:osmanli_uzun", "bolge:avrupa", "bolge:ortadogu", "imp:roma_uzun", "bolge:asya",
             "bolge:akdeniz", "bolge:afrika", "bolge:amerika"],
    "uzun": ["imp:dunya", "bolge:avrasya", "bolge:akdeniz", "bolge:avrupa"],
}
SURE = {"kisa": 28, "orta": 540, "uzun": 1800}
KISA_OLAY = 5   # 28 sn'de en fazla 5 duraklama


def _dunya_olaylari():
    """Bölge videolarında kullanılacak olay havuzu (her seri dosyasındaki doğrulanmış olaylar)."""
    havuz = {}
    for ad in ("dunya.json", "osmanli_uzun.json", "roma_uzun.json"):
        yol = os.path.join(SERI, ad)
        if os.path.exists(yol):
            for o in json.load(open(yol, encoding="utf-8"))["olaylar"]:
                havuz[(o["yil"], o["tr"])] = o
    return sorted(havuz.values(), key=lambda o: o["yil"])


def bolge_serisi(anahtar, tur):
    tr, en, kutu = BOLGE[anahtar]
    lon0, lon1, lat0, lat1 = kutu
    olaylar = [o for o in _dunya_olaylari() if "lon" in o and lon0 <= o["lon"] <= lon1 and lat0 <= o["lat"] <= lat1]
    sinir = {"kisa": KISA_OLAY, "orta": 18, "uzun": 26}[tur]
    if len(olaylar) > sinir:   # zamana yayılmış seçim
        adim = len(olaylar) / sinir
        olaylar = [olaylar[int(i * adim)] for i in range(sinir)]
    return {
        "mod": "dunya", "boyut": [1080, 1920] if tur == "kisa" else [1920, 1080], "bolge": kutu,
        "baslik_tr": f"{tr} · 4000 Yıl" if tur == "kisa" else f"{tr} Tarihi Yıl Yıl · MÖ 2000 - 2010",
        "baslik_en": f"{en} · Every Year", "yil_bas": -2000, "yil_son": 2010, "sure_sn": SURE[tur],
        "yillar": YILLAR, "etiket_sayi": 8 if tur == "kisa" else 14, "kunye": KUNYE, "olaylar": olaylar,
        "_ad": f"{anahtar}-{tur}", "_baslik_tr": tr, "_baslik_en": en,
    }


def imp_serisi(ad, tur):
    s = json.load(open(os.path.join(SERI, f"{ad}.json"), encoding="utf-8"))
    s["_ad"] = f"{ad}-{tur}"
    return s


def durum():
    return json.load(open(DURUM, encoding="utf-8")) if os.path.exists(DURUM) else {"kisa": 0, "orta": 0, "uzun": 0}


def gunun_turu(gun=None, kanal=None):
    """11 Ara 2026 (Levent onayı): History Maps her gün Shorts; Ring Out Race her gün Shorts + Pazar 100 ülkelik
    büyük turnuva ("uzun"). 8–10 dk'lık "orta" videolar bırakıldı (30, 5, 13, 12 izlenme)."""
    gun = gun or dt.datetime.now(TR)
    if kanal == "historymaps":
        return "kisa"
    if kanal == "ringout":
        return "uzun" if gun.weekday() == 6 else "kisa"
    return {6: "uzun", 1: "orta", 3: "orta"}.get(gun.weekday(), "kisa")


def sonraki(tur, cikti, ilerlet=True):
    d = durum()
    liste = SIRA[tur]
    oge = liste[d[tur] % len(liste)]
    cesit, ad = oge.split(":")
    seri = bolge_serisi(ad, tur) if cesit == "bolge" else imp_serisi(ad, tur)
    seri["_tur"] = tur
    if tur == "kisa":
        seri["sure_sn"] = SURE["kisa"]
        ol = sorted(seri.get("olaylar", []), key=lambda o: o["yil"])
        if len(ol) > KISA_OLAY:   # zamana yayılmış seçim (ilk ve son olay kalır)
            ol = [ol[round(i * (len(ol) - 1) / (KISA_OLAY - 1))] for i in range(KISA_OLAY)]
        seri["olaylar"] = ol
    seri["_tekrar"] = d[tur] // len(liste)   # liste bittiyse kaçıncı tur (haftalık görev yenilerini eklemeli)
    json.dump(seri, open(cikti, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if ilerlet:
        d[tur] += 1
        json.dump(d, open(DURUM, "w", encoding="utf-8"), indent=1)
    return seri


if __name__ == "__main__":
    if sys.argv[1] == "gunun_turu":
        print(gunun_turu())
    elif sys.argv[1] == "sonraki":
        s = sonraki(sys.argv[2], sys.argv[3], ilerlet="--deneme" not in sys.argv)
        print(s["_ad"])
