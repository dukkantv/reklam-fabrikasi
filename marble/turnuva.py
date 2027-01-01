"""Ring Out Race turnuvası — uzun videolar (yatay 1920x1080).

orta (8-10 dk): 32 ülke → 4 grup (ilk 2) → 2 yarı final (ilk 2) → final (4 ülke, 1 kazanan)
uzun (~33 dk, 11 Ara 2026'dan beri): 100 ülke → 10 grup (ilk 5) → 5 grup (ilk 4) → 4 grup (ilk 2) → 2 yarı final → final

Her yarış dikey olarak yaris.py ile çizilir, ortaya yerleştirilir; solda tur bilgisi,
sağda turnuva tablosu (geçenler) durur. Turlar arasında 4 sn'lik ara kartı var.

Kullanım: python3 marble/turnuva.py <orta|uzun> <cikti.mp4> [tohum]
"""
import json
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yaris  # noqa: E402
from yaris import ADLAR, MODLAR, font, yazi, bayrak  # noqa: E402

GW, GH = 1920, 1080
ALTIN = (255, 204, 51)
KOYU = (14, 16, 34)

DUZEN = {
    # tur adı, grup sayısı, gruptaki ülke, kalacak, hedef yarış süresi (sn)
    # (ölçüm: gerçek süre ≈ hedef × 0,9 + 8 sn giriş/çıkış) → orta ≈ 9 dk, uzun ≈ 30 dk
    "orta": {"ulke": 32, "turlar": [("GROUP STAGE", 4, 8, 2, 80), ("SEMI-FINALS", 2, 4, 2, 58),
                                    ("GRAND FINAL", 1, 4, 1, 100)]},
    # 11 Ara 2026 (Levent onayı): Pazar büyük turnuvası 100 ülke (rakipte "100 Countries Marble Race" 11,9 mn).
    # 100 → 10×10 (ilk 5) → 50 → 5×10 (ilk 4) → 20 → 4×5 (ilk 2) → 8 → 2×4 (ilk 2) → 4 → final ≈ 33 dk
    "uzun": {"ulke": 100, "turlar": [("ROUND 1", 10, 10, 5, 88), ("ROUND 2", 5, 10, 4, 100),
                                     ("QUARTER-FINALS", 4, 5, 2, 70), ("SEMI-FINALS", 2, 4, 2, 80),
                                     ("GRAND FINAL", 1, 4, 1, 200)]},
    # 1 Oca 2027: kanal telefonla doğrulanana kadar Pazar turnuvası (YouTube 15 dk'dan uzununu kabul etmiyor): 48 ülke ≈ 13 dk
    "uzun15": {"ulke": 48, "turlar": [("GROUP STAGE", 6, 8, 4, 58), ("QUARTER-FINALS", 4, 6, 2, 52),
                                      ("SEMI-FINALS", 2, 4, 2, 52), ("GRAND FINAL", 1, 4, 1, 90)]},
}


def ad(k):
    return ADLAR.get(k, k.upper())


def panel(tur, grup_adi, mod_adi, gecenler, elenenler_say, toplam, sag_baslik="QUALIFIED"):
    """Yarışın arkasına konacak yatay arka plan (orta 608 px boş bırakılır)."""
    im = Image.new("RGB", (GW, GH), KOYU)
    d = ImageDraw.Draw(im)
    for y in range(GH):   # hafif dikey geçiş
        c = int(14 + 18 * y / GH)
        d.line([(0, y), (GW, y)], fill=(c, c + 2, c + 22))
    # sol: tur bilgisi
    yazi(d, (330, 140), "RING OUT RACE", font(56), ALTIN, 6)
    yazi(d, (330, 260), tur, font(64), kenar=6)
    yazi(d, (330, 350), grup_adi, font(52), (200, 210, 255), 5)
    yazi(d, (330, 440), mod_adi, font(40, "Bold"), (170, 180, 220), 4)
    yazi(d, (330, 620), f"{toplam - elenenler_say} / {toplam}", font(90), ALTIN, 7)
    yazi(d, (330, 710), "COUNTRIES STILL IN", font(36, "Bold"), (200, 210, 255), 4)
    yazi(d, (330, 950), "Pick your country in the comments!", font(32, "Bold"), (170, 180, 220), 4)
    # sağ: geçenler tablosu
    yazi(d, (1590, 110), sag_baslik, font(52), ALTIN, 6)
    sutun = 2 if len(gecenler) > 10 else 1
    for i, k in enumerate(gecenler[:32]):
        satir, s = (i // sutun, i % sutun)
        x = 1590 + (s - (sutun - 1) / 2) * 300
        y = 190 + satir * (52 if sutun == 2 else 70)
        b = bayrak(k, 20 if sutun == 2 else 26)
        im.paste(b, (int(x - 130), int(y - b.height // 2)), b)
        d.text((x - 130 + b.width + 14, y), ad(k), font=font(28 if sutun == 2 else 36, "Bold"), fill=(255, 255, 255), anchor="lm")
    if not gecenler:
        yazi(d, (1590, 200), "—", font(48), (120, 130, 170), 4)
    return im


def kart(satirlar, cikti, sure=4.0):
    im = Image.new("RGB", (GW, GH), KOYU)
    d = ImageDraw.Draw(im)
    y = GH / 2 - (len(satirlar) - 1) * 60
    for i, (s, boy, renk) in enumerate(satirlar):
        yazi(d, (GW / 2, y + i * 120), s, font(boy), renk, 7)
    png = cikti + ".png"
    im.save(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-f", "lavfi", "-i",
                    "anullsrc=r=44100:cl=stereo", "-t", str(sure), "-r", "30", "-c:v", "libx264", "-preset",
                    "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "44100", "-ac", "2", cikti], check=True)
    os.remove(png)


def yerlestir(dikey, arka, cikti):
    png = cikti + ".png"
    arka.save(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-i", dikey, "-filter_complex",
                    "[1:v]scale=608:1080[v];[0:v][v]overlay=656:0,format=yuv420p[o]", "-map", "[o]", "-map", "1:a",
                    "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "44100", "-ac", "2", cikti], check=True)
    os.remove(png)


def turnuva(tur_tipi, cikti, tohum=1):
    rnd = random.Random(tohum)
    duzen = DUZEN[tur_tipi]
    havuz = sorted(ADLAR)
    rnd.shuffle(havuz)
    kalan = havuz[:duzen["ulke"]]
    toplam = len(kalan)
    tmp = cikti + ".parca"
    os.makedirs(tmp, exist_ok=True)
    parcalar = []
    modlar = list(MODLAR)

    def p(ad_):
        yol = os.path.join(tmp, f"{len(parcalar):03d}_{ad_}.mp4")
        parcalar.append(yol)
        return yol

    kart([(f"{toplam} COUNTRIES", 120, ALTIN), ("ONE CHAMPION", 90, (255, 255, 255)),
          ("RING OUT RACE TOURNAMENT", 54, (200, 210, 255))], p("giris"), 4.5)
    sonuc = {"tur": tur_tipi, "tohum": tohum, "ulkeler": list(kalan), "turlar": []}
    for t_i, (tur_adi, grup_say, grup_boy, kalacak, hedef) in enumerate(duzen["turlar"]):
        rnd.shuffle(kalan)
        gruplar = [kalan[i * grup_boy:(i + 1) * grup_boy] for i in range(grup_say)]
        kart([(tur_adi, 120, ALTIN),
              (f"{grup_say} RACE{'S' if grup_say > 1 else ''} · {grup_boy} COUNTRIES EACH", 60, (255, 255, 255)),
              (("TOP %d QUALIFY" % kalacak) if kalacak > 1 else "LAST ONE STANDING WINS", 54, (200, 210, 255))],
             p(f"kart{t_i}"))
        gecenler = []
        for g_i, grup in enumerate(gruplar):
            mod = modlar[(t_i * 3 + g_i) % len(modlar)]
            grup_adi = f"GROUP {chr(65 + g_i)}" if grup_say > 1 else "FINAL"
            dikey = os.path.join(tmp, f"d_{t_i}_{g_i}.mp4")
            baslik = f"{tur_adi} · {grup_adi}" if grup_say > 1 else "GRAND FINAL"
            kalanlar, _ = yaris.yaris(grup, dikey, tohum * 100 + t_i * 10 + g_i, baslik=baslik, kalacak=kalacak,
                                      mod=mod, hedef=hedef)
            elenen_say = toplam - len(kalan) + sum(len(g) for g in gruplar[:g_i]) - len(gecenler)
            if grup_say == 1:
                arka = panel(tur_adi, grup_adi, MODLAR[mod]["ad"], grup, elenen_say, toplam, "FINALISTS")
            else:
                arka = panel(tur_adi, grup_adi, MODLAR[mod]["ad"], gecenler, elenen_say, toplam)
            yerlestir(dikey, arka, p(f"y{t_i}_{g_i}"))
            os.remove(dikey)
            gecenler += kalanlar
        sonuc["turlar"].append({"ad": tur_adi, "gecenler": list(gecenler)})
        kalan = gecenler
    sampiyon = kalan[0]
    sonuc["sampiyon"] = sampiyon
    kart([("CHAMPION", 130, ALTIN), (ad(sampiyon), 110, (255, 255, 255)),
          ("Which country should race next? Comment below!", 44, (200, 210, 255))], p("son"), 6.0)
    liste = os.path.join(tmp, "liste.txt")
    with open(liste, "w") as f:
        f.writelines(f"file '{os.path.abspath(x)}'\n" for x in parcalar)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy",
                    "-movflags", "+faststart", cikti], check=True)
    for x in parcalar + [liste]:
        os.remove(x)
    os.rmdir(tmp)
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 cikti], capture_output=True, text=True).stdout)
    sonuc["sure"] = round(sure, 1)
    print(json.dumps(sonuc, ensure_ascii=False))
    return sonuc


if __name__ == "__main__":
    turnuva(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
