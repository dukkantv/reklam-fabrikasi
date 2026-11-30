"""Marble Nations — sessiz, global ülke eleme yarışı (anlatım yok, dil gerektirmez).
İller Savaşı'nın fizik motoru (arena/motor.py) ile aynı mantık; toplarda ülke bayrakları var.
Bayraklar: lipis/flag-icons (MIT; bayraklar kamu malı). Ses ve müzik kodla üretilir (telif yok).

Kullanım: python3 marble/yaris.py <ülke kodları virgülle> <çıktı.mp4> [tohum] [başlık]
  ör.  python3 marble/yaris.py tr,br,us,de,fr,jp,gb,it,es,ar,mx,kr,in,ca,ng,eg /tmp/y.mp4 7
"""
import math
import os
import random
import subprocess
import sys
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(KOK), "arena"))
from motor import Ses  # noqa: E402  (kodla ses: blip, pop, kick, akor)

W, H, FPS, SUB = 1080, 1920, 30, 6
CX, CY, R = 540, 1000, 470
SR = 44100
FONT = os.path.join(os.path.dirname(KOK), "arena", "fonts", "InterDisplay-{}.otf")
BAYRAK_URL = "https://raw.githubusercontent.com/lipis/flag-icons/main/flags/1x1/{}.svg"
ALTIN = (255, 208, 70)
KIRMIZI = (255, 90, 90)

ADLAR = {
    "tr": "TÜRKİYE", "br": "BRAZIL", "us": "USA", "de": "GERMANY", "fr": "FRANCE", "jp": "JAPAN", "gb": "UK",
    "it": "ITALY", "es": "SPAIN", "ar": "ARGENTINA", "mx": "MEXICO", "kr": "SOUTH KOREA", "in": "INDIA",
    "ca": "CANADA", "ng": "NIGERIA", "eg": "EGYPT", "pt": "PORTUGAL", "nl": "NETHERLANDS", "se": "SWEDEN",
    "pl": "POLAND", "id": "INDONESIA", "pk": "PAKISTAN", "sa": "SAUDI ARABIA", "ma": "MOROCCO", "au": "AUSTRALIA",
    "za": "SOUTH AFRICA", "co": "COLOMBIA", "ph": "PHILIPPINES", "vn": "VIETNAM", "gr": "GREECE", "ch": "SWITZERLAND",
    "be": "BELGIUM", "no": "NORWAY", "dk": "DENMARK", "fi": "FINLAND", "ie": "IRELAND", "hr": "CROATIA",
    "rs": "SERBIA", "ro": "ROMANIA", "ua": "UKRAINE", "cl": "CHILE", "pe": "PERU", "uy": "URUGUAY", "jm": "JAMAICA",
    "dz": "ALGERIA", "tn": "TUNISIA", "ke": "KENYA", "gh": "GHANA", "sn": "SENEGAL", "th": "THAILAND",
    "my": "MALAYSIA", "bd": "BANGLADESH", "az": "AZERBAIJAN", "kz": "KAZAKHSTAN", "nz": "NEW ZEALAND",
}


def font(boy, agirlik="Black"):
    return ImageFont.truetype(FONT.format(agirlik), boy)


def yazi(d, xy, s, f, dolgu=(255, 255, 255), kenar=6):
    d.text(xy, s, font=f, fill=dolgu, anchor="mm", stroke_width=kenar, stroke_fill=(0, 0, 0))


def bayrak(kod, cap):
    """Ülke bayrağını yuvarlak top resmine çevirir (beyaz kenarlı)."""
    import cairosvg
    klasor = os.path.join(KOK, "bayraklar")
    os.makedirs(klasor, exist_ok=True)
    svg = os.path.join(klasor, f"{kod}.svg")
    if not os.path.exists(svg):
        urllib.request.urlretrieve(BAYRAK_URL.format(kod), svg)
    png = os.path.join("/tmp", f"bayrak_{kod}_{cap}.png")
    cairosvg.svg2png(url=svg, write_to=png, output_width=cap * 2, output_height=cap * 2)
    im = Image.open(png).convert("RGBA").resize((cap * 2, cap * 2), Image.LANCZOS)
    maske = Image.new("L", (cap * 2, cap * 2), 0)
    ImageDraw.Draw(maske).ellipse([0, 0, cap * 2 - 1, cap * 2 - 1], fill=255)
    top = Image.new("RGBA", (cap * 2, cap * 2), (0, 0, 0, 0))
    top.paste(im, (0, 0), maske)
    ImageDraw.Draw(top).ellipse([1, 1, cap * 2 - 2, cap * 2 - 2], outline=(255, 255, 255, 255), width=max(3, cap // 12))
    # hafif parlaklık (cam bilye etkisi)
    parlak = Image.new("RGBA", (cap * 2, cap * 2), (0, 0, 0, 0))
    ImageDraw.Draw(parlak).ellipse([cap * 0.45, cap * 0.3, cap * 1.05, cap * 0.75], fill=(255, 255, 255, 70))
    return Image.alpha_composite(top, parlak)


def arka_plan(rnd):
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(10 + 14 * k), int(12 + 10 * k), int(30 + 26 * k)))
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(55, 65, 105))
    return bg


def yaris(kodlar, cikti, tohum=1, baslik=None):
    rnd = random.Random(tohum)
    n = len(kodlar)
    TOP_R = 64 if n <= 10 else 56 if n <= 16 else 46 if n <= 24 else 40
    toplar = [bayrak(k, TOP_R) for k in kodlar]
    baslik = baslik or f"{n} COUNTRIES · ONLY 1 WINS"
    pos, vel = np.zeros((n, 2)), np.zeros((n, 2))
    for i in range(n):
        while True:
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, R - TOP_R - 20)
            p = np.array([CX + r * math.cos(a), CY + r * math.sin(a)])
            if all(np.linalg.norm(p - pos[j]) > 2 * TOP_R + 6 for j in range(i)):
                pos[i] = p
                break
        ang = rnd.uniform(0, 2 * math.pi)
        vel[i] = [math.cos(ang) * 540, math.sin(ang) * 540]
    canli = [True] * n
    elenen = []                     # (index, kare)
    bosluk = [0.0, 0.95]            # açı, dönüş hızı (rad/sn)
    G = 720.0
    INTRO, OUTRO, MAXOYUN = int(2.5 * FPS), int(5.5 * FPS), 75 * FPS
    ses = Ses(INTRO / FPS + MAXOYUN / FPS + OUTRO / FPS)
    son_ses = [0.0] * n
    bg = arka_plan(rnd)
    gecici = cikti + ".v.mp4"
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                             "-pix_fmt", "yuv420p", gecici], stdin=subprocess.PIPE)
    oyun = [0]

    def acik():   # boşluk zamanla büyür → maç uzamaz
        return math.radians(16 + min(42, oyun[0] / FPS * 0.6))

    def ciz(durum, kare_no, olcek=1.0):
        im = bg.copy()
        d = ImageDraw.Draw(im)
        a = acik()
        d.ellipse([CX - R, CY - R, CX + R, CY + R], fill=(20, 24, 44))
        bas = math.degrees(bosluk[0] + a / 2)
        d.arc([CX - R - 7, CY - R - 7, CX + R + 7, CY + R + 7], bas, bas + 360 - math.degrees(a), fill=ALTIN, width=15)
        yazi(d, (W / 2, 140), baslik, font(64), ALTIN, 7)
        kalan = sum(canli)
        yazi(d, (W / 2, 232), f"REMAINING: {kalan}/{n}", font(52), kenar=6)
        if durum == "oyun" and kalan == 2:
            yazi(d, (W / 2, 330), "FINAL DUEL!", font(70), KIRMIZI, 7)
        if durum == "outro":
            k = next(i for i in range(n) if canli[i])
            cap = int(TOP_R * olcek)
            top = toplar[k].resize((cap * 2, cap * 2), Image.LANCZOS)
            im.paste(top, (int(CX - cap), int(CY - cap)), top)
        else:
            son = elenen[-1] if elenen else None
            for i in range(n):
                if canli[i] or (son and son[0] == i and kare_no - son[1] < 12):
                    im.paste(toplar[i], (int(pos[i][0] - TOP_R), int(pos[i][1] - TOP_R)), toplar[i])
        for k, (e, _) in enumerate(reversed(elenen[-4:])):
            c = KIRMIZI if k == 0 else (200 - k * 35,) * 3
            yazi(d, (W / 2, 1560 + k * 64), f"× {ADLAR.get(kodlar[e], kodlar[e].upper())} OUT", font(44, "Bold"), c, 5)
        if durum == "intro":
            d.rectangle([0, 800, W, 1200], fill=(0, 0, 0))
            yazi(d, (W / 2, 910), "WHO WILL WIN?", font(100), ALTIN, 8)
            yazi(d, (W / 2, 1030), "Escape the ring = OUT", font(52, "Bold"), kenar=5)
            yazi(d, (W / 2, 1110), "Last country inside wins", font(52, "Bold"), kenar=5)
        if durum == "outro":
            k = next(i for i in range(n) if canli[i])
            d.rectangle([0, 1420, W, 1900], fill=(0, 0, 0))
            yazi(d, (W / 2, 1500), "WINNER!", font(110), ALTIN, 9)
            yazi(d, (W / 2, 1630), ADLAR.get(kodlar[k], kodlar[k].upper()), font(80), kenar=7)
            yazi(d, (W / 2, 1760), "Did your country win? Comment below", font(44, "Bold"), (200, 210, 255), 5)
        proc.stdin.write(im.tobytes())

    for k in range(INTRO):
        ciz("intro", k)
    ses.ekle(0.05, Ses.akor([392, 494, 587], 1.2), 0.5)
    ses.ekle(INTRO / FPS - 0.2, Ses.kick(), 1.0)
    dt = 1 / FPS / SUB
    kare = INTRO
    while sum(canli) > 1 and oyun[0] < MAXOYUN:
        t_s = kare / FPS
        if oyun[0] % 15 == 0:
            ses.ekle(t_s, Ses.kick(), 0.45)
        for _ in range(SUB):
            a = acik()
            g = np.array([0.0, G])
            idx = [i for i in range(n) if canli[i]]
            for i in idx:
                vel[i] += g * dt
                pos[i] += vel[i] * dt
            for x in range(len(idx)):
                for y in range(x + 1, len(idx)):
                    i, j = idx[x], idx[y]
                    dv = pos[j] - pos[i]
                    dist = np.linalg.norm(dv)
                    if 0 < dist < 2 * TOP_R:
                        nr = dv / dist
                        rel = np.dot(vel[i] - vel[j], nr)
                        if rel > 0:
                            vel[i] -= rel * nr
                            vel[j] += rel * nr
                        u = (2 * TOP_R - dist) / 2
                        pos[i] -= nr * u
                        pos[j] += nr * u
            for i in idx:
                dv = pos[i] - [CX, CY]
                dist = np.linalg.norm(dv)
                if dist + TOP_R < R:
                    continue
                ang = math.atan2(dv[1], dv[0])
                if abs((ang - bosluk[0] + math.pi) % (2 * math.pi) - math.pi) < a / 2:
                    if dist > R + TOP_R * 1.2 and canli[i] and sum(canli) > 1:
                        canli[i] = False
                        elenen.append((i, kare))
                        ses.ekle(t_s, Ses.pop(), 0.9)
                    continue
                nr = dv / dist
                vn = np.dot(vel[i], nr)
                if vn > 0:
                    vel[i] -= 2 * vn * nr
                    hiz = np.linalg.norm(vel[i])
                    hedef = min(1150, max(650, hiz))
                    vel[i] = vel[i] / (hiz or 1) * hedef + [rnd.uniform(-40, 40), rnd.uniform(-40, 40)]
                    if t_s - son_ses[i] > 0.12:
                        ses.ekle(t_s, Ses.blip(440 + 55 * (i % 8)), 0.22)
                        son_ses[i] = t_s
                pos[i] = [CX, CY] + nr * (R - TOP_R)
            if elenen:
                e = elenen[-1][0]
                vel[e] += g * dt
                pos[e] += vel[e] * dt
            bosluk[0] += bosluk[1] * dt
        ciz("oyun", kare)
        kare += 1
        oyun[0] += 1
    while sum(canli) > 1:   # süre dolduysa merkeze en uzak olan elenir
        i = max((i for i in range(n) if canli[i]), key=lambda i: np.linalg.norm(pos[i] - [CX, CY]))
        canli[i] = False
        elenen.append((i, kare))
    ses.ekle(kare / FPS, Ses.akor([523, 659, 784, 1047], 2.5), 1.0)
    for k in range(OUTRO):
        ciz("outro", kare + k, olcek=1 + 1.2 * min(1, k / 18))
    toplam = (kare + OUTRO) / FPS
    proc.stdin.close()
    proc.wait()
    wav = cikti + ".wav"
    ses.kaydet(wav, toplam)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", gecici, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", cikti], check=True)
    os.remove(gecici)
    os.remove(wav)
    kazanan = kodlar[next(i for i in range(n) if canli[i])]
    print(f"hazır: {cikti} · {toplam:.1f} sn · kazanan: {kazanan}")
    return kazanan, toplam


if __name__ == "__main__":
    yaris(sys.argv[1].split(","), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1,
          sys.argv[4] if len(sys.argv) > 4 else None)
