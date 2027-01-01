# -*- coding: utf-8 -*-
# İlk canlı yayının dikey duyurusu + yatay yayın kapağı.  python canli/duyuru.py [kapak|kare]
import json, os, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); sys.path[:0] = [os.path.join(KOK, "lezzet")]
import cairocffi as cairo, cv2, numpy as np
import lezzet_film as lf
from lezzet_film import back, eo, ALT, BEY, SY, W, H
OUT = f"{BURA}/out"; KIR = (.90, .08, .12); MAC = f"{BURA}/maclar"
S = [("kanca", ["Bu canlı yayında sonucu siz belirliyorsunuz!"], 4, .15, "turkiye", 4.5), ("tarih", ["Şehrini sohbete yaz, ilin haritada güçlensin!"], 4, .15, "turkiye", 9),
     ("mac", ["Yedi bölge, seksen bir il, tek şampiyon!"], 4, .15, "marmara", 20), ("cagri", ["Her Cuma ve Pazar, akşam sekizde canlı yayındayız! Abone ol, ilini yalnız bırakma!"], 5, .8, "turkiye", 14)]

# 1 Oca 2027: her yayının duyurusu ayrı olsun (şampiyonlar, tarih): duyuru_ayar.json doluysa yazı ve sözler oradan
AY = json.load(open(f"{BURA}/duyuru_ayar.json", encoding="utf-8")) if os.path.exists(f"{BURA}/duyuru_ayar.json") else {}
if AY: S = [(a, [m], *x) for (a, _, *x), m in zip(S, AY["soz"])]
UST = AY.get("ust") or ["81 İL KAPIŞIYOR", "ŞEHRİNİ YAZ", "8 MAÇ, 1,5 SAAT", "SENİN İLİN HANGİSİ?"]
AL = AY.get("alt") or ["SONUCU SEN BELİRLE", "İLİN GÜÇLENSİN", "7 BÖLGE + 81 İL FİNALİ", "CUMA · PAZAR 20:00"]


class V: pass
def kur(R):
    v = V(); v.T = []; v.L = []; v.D = None; t = 0.
    for ad, C, az, ku, _, _ in S:
        x = t + .2
        for m in C: d = len(R[m]) / 44100 if m in R else .35 + len(m) / 15.5; v.L.append((x, x + d, m)); x += d + .15
        b = max(t + az, x + ku); v.T.append((ad if ad != "mac" else "maclar", t, b)); t = b
    v.sure = t; return v
def yuzey(b): h, w = b.shape[:2]; a = np.empty((h, w, 4), np.uint8); a[..., :3] = b; a[..., 3] = 255; return cairo.ImageSurface(cairo.FORMAT_RGB24, w, h, bytearray(a.tobytes()), w * 4), a
class C(lf.Cizer):
    def __init__(s, v): super().__init__(v); s.kay = None
    def zemin(s):
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf); g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .10, .14, .30); g.add_color_stop_rgb(1, .03, .05, .12); c.set_source(g); c.paint(); return sf
    def harita(s, i, u, y=520):
        ad, sn = S[i][4], S[i][5]
        if not s.kay or s.kay[0] != i: k = cv2.VideoCapture(f"{MAC}/canli-{ad}.mp4"); k.set(cv2.CAP_PROP_POS_MSEC, sn * 1000); s.kay = [i, k, -1, None]
        n = int(u * 30)
        while s.kay[2] < n:
            o, b = s.kay[1].read(); s.kay[2] += 1
            if o: s.kay[3] = b
        b = cv2.resize(s.kay[3][:640, :946], (1040, 704), interpolation=cv2.INTER_AREA); sf, s._tut = yuzey(b); s.kut(8, y - 12, 1064, 728, 26, KIR); s.c.set_source_surface(sf, 20, y); s.c.paint()
    def canli(s, u, y=210): k = 1 + .03 * np.sin(u * 7); s.kut(540 - 225 * k, y - 62 * k, 450 * k, 124 * k, 34, KIR); s.c.new_path(); s.c.arc(540 - 165 * k, y, 24 * k, 0, 7); s.c.set_source_rgba(1, 1, 1, 1 if int(u * 2.5) % 2 == 0 else .35); s.c.fill(); s.yaz("CANLI", 540 + 38 * k, y, 88 * k, BEY)
    def s_kanca(s, u, t): s.canli(u); s.yaz(UST[0], 540, 385, 118 * back((u + .3) / .4), ALT, ol=18, mx=1000); s.harita(0, u); s.yaz(AL[0], 540, 1360, 100 * back((u - .5) / .35), BEY, ol=16, mx=960)
    def s_tarih(s, u, t): s.canli(u); s.yaz(UST[1], 540, 385, 112 * back(u / .35), BEY, ol=18, mx=1000); s.harita(1, u); k = back((u - .5) / .35); s.kut(540 - 300 * k, 1262, 600 * k, 140 * k, 40, ALT); s.yaz(AL[1], 540, 1262 + 70 * k, 92 * k, SY, mx=520)
    def s_maclar(s, u, t): s.canli(u); s.yaz(UST[2], 540, 385, 112 * back(u / .35), BEY, ol=18, mx=1000); s.harita(2, u); s.yaz(AL[2], 540, 1350, 84 * back((u - .4) / .35), ALT, ol=15, mx=980)
    def s_cagri(s, u, t): s.canli(u); s.yaz(UST[3], 540, 385, 104 * back(u / .35), BEY, ol=18, mx=1000); s.harita(3, u); k = back((u - .8) / .35) * (1 + .03 * np.sin(u * 7)); s.kut(540 - 430 * k, 1272, 860 * k, 130 * k, 65, KIR); s.yaz(AL[3], 540, 1272 + 65 * k, 64 * k, BEY, mx=780)
def ham(ad, sn): k = cv2.VideoCapture(f"{MAC}/canli-{ad}.mp4"); k.set(cv2.CAP_PROP_POS_MSEC, sn * 1000); return k.read()[1]
def kapaklar():
    """yatay yayın kapağı (tarihsiz: yayın bitince de geçerli) + dikey duyuru kapağı"""
    os.makedirs(OUT, exist_ok=True); s = C(V()); y = f"{KOK}/savas/out/k_0004.3.jpg"; h = cv2.imread(y)[278:842, 0:1420] if os.path.exists(y) else ham("turkiye", 4.6)[185:561, 0:946]      # açılış haritası: 81 ilin hepsi adıyla görünür
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720); s.c = c = cairo.Context(sf); a, t1 = yuzey(cv2.resize(h, (1146, 455), interpolation=cv2.INTER_AREA)); z = h[8, 8] / 255.; c.set_source_rgb(z[2], z[1], z[0]); c.paint(); c.set_source_surface(a, 67, 142); c.paint()
    s.kut(30, 34, 360, 116, 28, KIR); c.new_path(); c.arc(78, 92, 20, 0, 7); c.set_source_rgb(1, 1, 1); c.fill(); s.yaz("CANLI", 238, 92, 78, BEY); s.yaz("81 İL KAPIŞIYOR", 832, 94, 114, ALT, ol=20, mx=820); s.kut(0, 590, 1280, 130, 0, KIR); s.yaz("ŞEHRİNİ YAZ, İLİN GÜÇLENSİN!", 640, 655, 104, BEY, ol=14, mx=1210)
    sf.flush(); cv2.imwrite(f"{OUT}/yayin-kapak.jpg", np.frombuffer(sf.get_data(), np.uint8).reshape(720, 1280, 4)[..., :3], [1, 93])
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); s.c = c = cairo.Context(sf); c.set_source_surface(s.zem, 0, 0); c.paint(); a, t2 = yuzey(cv2.resize(h, (1080, 429), interpolation=cv2.INTER_AREA)); c.set_source_surface(a, 0, 790); c.paint(); K = AY.get("kapak")
    if K: s.canli(0, 330); s.yaz(K[0], 540, 530, 190, ALT, ol=28, mx=1000); s.yaz(K[1], 540, 700, 190, ALT, ol=28, mx=1000); s.yaz(K[2], 540, 1330, 130, BEY, ol=22, mx=1000); s.kut(90, 1430, 900, 150, 40, KIR); s.yaz(K[3], 540, 1505, 118, BEY, mx=840)
    else: s.canli(0, 420); s.yaz("81 İL", 540, 610, 230, ALT, ol=30); s.yaz("KAPIŞIYOR", 540, 1330, 150, BEY, ol=24, mx=1000); s.kut(90, 1430, 900, 150, 40, ALT); s.yaz("CUMA · PAZAR 20:00", 540, 1505, 118, SY, mx=840)
    sf.flush(); cv2.imwrite(f"{OUT}/duyuru-kapak.jpg", np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4)[..., :3], [1, 92])
def main():
    a = sys.argv[1] if len(sys.argv) > 1 else ""; kapaklar()
    if a == "kapak": return
    if a == "kare":
        v = kur({}); c = C(v); I = [cv2.resize(np.frombuffer(c.kare(x).get_data(), np.uint8).reshape(H, W, 4)[..., :3], (360, 640)) for _, b, e in v.T for x in (b + .9, e - .4)]; cv2.imwrite("/tmp/duyuru.jpg", cv2.vconcat([cv2.hconcat(I[:4]), cv2.hconcat(I[4:])])); return
    M = [m for x in S for m in x[1]]; R = lf.ses_uret(M); assert len(R) == len(M), "eksik ses"; v = kur(R); lf.karistir(v, R, f"{OUT}/a.wav"); c = C(v)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{OUT}/a.wav", "-c:v", "libx264", "-crf", "19", "-preset", "fast", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/duyuru.mp4"], stdin=subprocess.PIPE)
    for n in range(int(v.sure * 30)): p.stdin.write(c.kare(n / 30).get_data())
    p.stdin.close(); assert p.wait() == 0; print(f"duyuru {v.sure:.1f} sn")
if __name__ == "__main__": main()
