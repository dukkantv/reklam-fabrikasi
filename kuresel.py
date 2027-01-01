"""Küresel (yalnız YouTube, İngilizce) kanalların günlük üretimi — 30 Kas 2026.

Kanallar:
  historymaps → "Gizli Tarih | History Maps"  (harita/harita.py + harita/plan.py)
  ringout     → "Ring Out Race"               (marble/yaris.py, marble/turnuva.py)

Haftalık düzen (Levent'in sistemi): Pazar 30 dk uzun · Salı/Perşembe 8–10 dk · diğer günler Shorts.
Her gün kanal başına 1 video üretilir ve yt_kuyruk.ekle ile otomatik yayın sırasına girer.
Kanalın YouTube izni (tokens/<kanal>.enc) yoksa üretim yapılmaz (boşa dakika harcanmaz).

Kullanım: python3 kuresel.py <historymaps|ringout> [--tur kisa|orta|uzun] [--deneme]
  --deneme: durum ilerlemez, kuyruğa eklenmez; video /tmp/kuresel/ altında kalır.
"""
import json
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "harita"))
sys.path.insert(0, os.path.join(KOK, "marble"))
CIKTI = "/tmp/kuresel"

HARITA_ETIKET = ["history", "map animation", "every year", "historical map", "borders", "empires", "world history",
                 "history maps", "timeline", "geography"]
YARIS_ETIKET = ["marble race", "country marbles", "countryballs race", "ring escape", "satisfying", "simulation",
                "flags", "marble run", "country battle", "elimination race"]

# Ring Out Race kısa yarış temaları (sırayla döner; her gün farklı ülkeler ve farklı oyun modu)
TEMALAR = [
    ("WORLD", "world", None),
    ("EUROPE", "europe", ["de", "fr", "it", "es", "gb", "nl", "pt", "pl", "se", "no", "fi", "dk", "be", "ch", "at",
                          "gr", "ie", "cz", "hu", "ro", "hr", "rs"]),
    ("ASIA", "asia", ["jp", "kr", "cn", "in", "id", "th", "vn", "ph", "my", "sg", "pk", "bd", "kz", "uz", "mn",
                      "np", "lk", "tr"]),
    ("AMERICAS", "americas", ["us", "ca", "mx", "br", "ar", "cl", "co", "pe", "uy", "ec", "ve", "bo", "py", "cr",
                              "pa", "cu", "do", "jm", "gt", "hn"]),
    ("AFRICA", "africa", ["ng", "eg", "za", "ma", "ke", "gh", "sn", "dz", "tn", "et", "ci", "cm", "tz", "ug", "zw",
                          "ao"]),
    ("WORLD CUP NATIONS", "football", ["br", "ar", "fr", "de", "es", "gb", "it", "pt", "nl", "be", "hr", "uy", "mx",
                                       "us", "jp", "kr", "ma", "sn", "tr", "co"]),
    # 26 Ara 2026 haftalık görev: bayrak özelliğine göre gruplar (rakipte "If Your Flag Has Green..." kalıbı 2 günde
    # 70 bin; izleyici kendi bayrağını arıyor). Listeler bugünkü bayraklara göre elle kontrol edildi.
    ("STAR ON THE FLAG", "star", ["au", "ba", "br", "cl", "cm", "cn", "cu", "dz", "gh", "hn", "jo", "ma", "my", "nz",
                                  "pa", "ph", "pk", "sg", "sn", "tr", "tn", "us", "uz", "ve", "vn", "zw", "et", "ao"]),
    ("GREEN IN THE FLAG", "green", ["br", "mx", "it", "ng", "pk", "sa", "za", "ke", "gh", "sn", "cm", "et", "ie", "pt",
                                    "bd", "dz", "ma", "bo", "ci", "lt", "bg", "hu", "ae", "om", "kw", "jo", "tz", "zw",
                                    "jm", "lk"]),
]
TEMA_SONEK = {"STAR ON THE FLAG": "With a Star on the Flag", "GREEN IN THE FLAG": "With Green in the Flag"}


def durum_oku(yol):
    try:
        return json.load(open(yol, encoding="utf-8"))
    except Exception:
        return {"kisa": 0, "orta": 0, "uzun": 0}


def durum_yaz(yol, d):
    json.dump(d, open(yol, "w", encoding="utf-8"), indent=1)


def yil_en(yil):
    return f"{-yil} BC" if yil < 0 else str(yil)


def kare_al(video, oran):
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 video], capture_output=True, text=True).stdout)
    png = video + ".kare.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sure * oran:.1f}", "-i", video, "-frames:v", "1", png],
                   check=True)
    return Image.open(png).convert("RGB"), sure


def kapak(video, ust, alt, cikti, oran=0.75, kirp=None):
    """1280x720 kapak: videodan bir kare + büyük iki satır yazı (telefonda okunur)."""
    import yaris
    im, _ = kare_al(video, oran)
    if kirp:
        im = im.crop(kirp)
    im = im.resize((1280, 720), Image.LANCZOS)
    karanlik = Image.new("RGB", im.size, (0, 0, 0))
    im = Image.blend(im, karanlik, 0.25)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 470, 1280, 720], fill=(10, 12, 28))
    for metin, boy, y, renk in ((ust, 92, 548, (255, 204, 51)), (alt, 64, 650, (255, 255, 255))):
        while boy > 36 and d.textlength(metin, font=yaris.font(boy)) > 1220:
            boy -= 4
        yaris.yazi(d, (640, y), metin, yaris.font(boy), renk, 8)
    im.save(cikti, quality=92)
    return cikti


# ─────────────────────────── HISTORY MAPS ───────────────────────────
def history_maps(tur, deneme):
    import harita
    import plan
    os.makedirs(CIKTI, exist_ok=True)
    seri_yolu = os.path.join(CIKTI, "seri.json")
    seri = plan.sonraki(tur, seri_yolu, ilerlet=not deneme)
    en = seri.get("_baslik_en") or seri["baslik_en"].split(" · ")[0]
    bas, son = seri["yil_bas"], seri["yil_son"]
    aralik = f"{yil_en(bas)} – {yil_en(son)}"
    video = os.path.join(CIKTI, f"historymaps-{seri['_ad']}.mp4")
    harita.uret(seri_yolu, video)
    konu = en if en.lower().startswith("the ") or en.lower().startswith("world") else en
    if tur == "kisa" and seri.get("kisa_en"):   # 11 Ara 2026: tek imparatorluk → "Rise and Fall of ..."
        baslik = f"{seri['kisa_en']} ({aralik}) #shorts"
    elif tur == "kisa":
        baslik = f"{konu}: Every Year ({aralik}) #shorts"
    elif tur == "orta":
        baslik = f"History of {konu} Every Year ({aralik}) | Map Animation"
    else:
        baslik = f"History of {konu} Every Year ({aralik}) | 30 Minute Map"
    olaylar = "\n".join(f"{yil_en(o['yil'])} — {o.get('en', o.get('tr', ''))}"
                        for o in seri.get("olaylar", [])[:30])
    aciklama = (f"{konu} on the map, year by year from {aralik}. Watch how borders, empires and kingdoms rise "
                f"and fall.\n\nKey moments:\n{olaylar}\n\n"
                f"Which era should we map next? Tell us in the comments.\n\n"
                f"Borders are approximate. Map data: historical-basemaps by A. Ourednik (GPL-3.0). "
                f"Music: original, made for this channel.\n\n"
                f"#history #maps #historymaps #everyyear")
    etiket = [en.lower(), f"{en.lower()} map", f"history of {en.lower()}"] + HARITA_ETIKET
    kapak_yolu = ""
    if tur != "kisa":
        kapak_yolu = kapak(video, en.upper(), f"EVERY YEAR · {aralik}", video + ".jpg", 0.62)
    return video, baslik[:100], aciklama, ",".join(etiket), kapak_yolu, "27"   # 27 = Eğitim


# ─────────────────────────── RING OUT RACE ───────────────────────────
def dogrulanmis(kanal):
    """Kanal telefonla doğrulanmış mı (rapor/dagitim.json, "Kanal Ayar → dagitim" yazar). Bilinmiyorsa hayır: kısa turnuva her kanala yüklenir."""
    try:
        d = json.load(open(os.path.join(KOK, "rapor", "dagitim.json"), encoding="utf-8"))
        return d["kanallar"][kanal]["kanal_durumu"]["longUploadsStatus"] == "allowed"
    except Exception:
        return False


def ring_out(tur, deneme):
    import turnuva
    import yaris
    os.makedirs(CIKTI, exist_ok=True)
    dyol = os.path.join(KOK, "marble", "durum.json")
    d = durum_oku(dyol)
    sira = d.get(tur, 0)
    tohum = 1000 + sira * 7 + {"kisa": 0, "orta": 1, "uzun": 2}[tur]
    video = os.path.join(CIKTI, f"ringout-{tur}-{sira}.mp4")
    kapak_yolu = ""
    if tur == "kisa":
        ad, kod, liste = TEMALAR[sira % len(TEMALAR)]
        rnd = random.Random(tohum)
        havuz = liste or sorted(yaris.ADLAR)
        havuz = [k for k in havuz if k in yaris.ADLAR]
        n = rnd.choice([10, 12, 12, 14])
        secilen = rnd.sample(havuz, min(n, len(havuz)))
        mod = list(yaris.MODLAR)[sira % len(yaris.MODLAR)]
        ekran = f"{len(secilen)} COUNTRIES · ONLY 1 WINS" if ad == "WORLD" else f"{ad} · {len(secilen)} COUNTRIES"
        yaris.yaris(secilen, video, tohum, baslik=ekran, mod=mod, hedef=42)
        sifat = {"EUROPE": "European", "ASIA": "Asian", "AMERICAS": "American", "AFRICA": "African",
                 "WORLD CUP NATIONS": "World Cup"}.get(ad, "")
        # 11 Ara 2026: başlıkta oyunun kuralı (rakipte "Touch X and You're Deleted – Only 1 Survives" kalıbı tutuyor)
        ulke = f"{len(secilen)} {sifat + ' ' if sifat else ''}Countries"
        if ad in TEMA_SONEK:
            ulke += " " + TEMA_SONEK[ad]
        kural = {"kacis": f"Fall Out of the Ring and You're Eliminated – {ulke} 🏆 #shorts",
                 "cift_kapi": f"2 Exits, Only 1 Survivor – {ulke} in a Ring 🏆 #shorts",
                 "ters_dunya": f"Gravity Spins, Fall Out = Eliminated – {ulke} 🌀 #shorts"}
        baslik = kural.get(mod, f"{ulke} in a Ring – Only 1 Survives 🏆 #shorts")
        adlar = ", ".join(yaris.ADLAR[k].title() for k in secilen)
        aciklama = (f"{len(secilen)} countries race inside the ring — {yaris.MODLAR[mod]['ad'].title()} mode. "
                    f"Whoever escapes is out; the last one inside wins.\n\nCountries: {adlar}\n\n"
                    f"Did your country win? Which countries should race next? Comment below!\n\n"
                    f"Physics simulation — visuals and sounds are generated in code.\n"
                    f"#marblerace #countries #satisfying #shorts")
        etiket = YARIS_ETIKET + [f"{ad.lower()} countries", "flags race"]
    else:
        sonuc = turnuva.turnuva("uzun15" if tur == "uzun" and not dogrulanmis("ringout") else tur, video, tohum)
        n = len(sonuc["ulkeler"])
        dk = round(sonuc["sure"] / 60)
        baslik = (f"{n} Countries Marble Tournament – Only 1 Champion 🏆 ({dk} min)" if tur == "orta" else
                  # 19 Ara 2026 haftalık görev: Pazar turnuvasında da başlıkta kural (13 Ara "Only 1 Champion" başlığı analitiğe bile girmedi)
                  f"{n} Countries Tournament – Fall Out of the Ring and You're Eliminated 🏆 ({dk} min)")
        turlar = "\n".join(f"{t['ad'].title()}: {len(t['gecenler'])} advance" for t in sonuc["turlar"])
        adlar = ", ".join(yaris.ADLAR[k].title() for k in sorted(sonuc["ulkeler"], key=lambda k: yaris.ADLAR[k]))
        aciklama = (f"{n} countries, one ring, one champion. Group races with three game modes "
                    f"(Escape the Ring, Double Gate, Spinning Gravity) until only one country is left.\n\n"
                    f"{turlar}\n\nCountries: {adlar}\n\n"
                    f"Pick your country at the start and comment if it made it! Next tournament: which countries "
                    f"should join?\n\nPure physics simulation, generated in code.\n"
                    f"#marblerace #countries #tournament")
        etiket = YARIS_ETIKET + ["marble tournament", "country tournament", "marble race tournament"]
        kapak_yolu = kapak(video, f"{n} COUNTRIES", "ONLY 1 CHAMPION", video + ".jpg", 0.35)
    if not deneme:
        d[tur] = sira + 1
        durum_yaz(dyol, d)
    return video, baslik[:100], aciklama, ",".join(etiket), kapak_yolu, "20"   # 20 = Oyun


def main():
    kanal = sys.argv[1]
    deneme = "--deneme" in sys.argv
    if "--tur" in sys.argv:
        tur = sys.argv[sys.argv.index("--tur") + 1]
    else:
        import plan
        tur = plan.gunun_turu(kanal=kanal)
    if not deneme and not os.path.exists(os.path.join(KOK, "tokens", f"{kanal}.enc")):
        print(f"{kanal}: YouTube izni yok (tokens/{kanal}.enc) — üretim atlandı")
        return
    video, baslik, aciklama, etiket, kapak_yolu, kategori = (history_maps if kanal == "historymaps" else ring_out)(
        tur, deneme)
    print(json.dumps({"kanal": kanal, "tur": tur, "video": video, "baslik": baslik, "kapak": kapak_yolu},
                     ensure_ascii=False))
    if deneme:
        print(aciklama)
        return
    import yt_kuyruk
    yt_kuyruk.ekle(kanal, video, baslik, aciklama, etiket, kapak=kapak_yolu, kategori=kategori)


if __name__ == "__main__":
    main()
