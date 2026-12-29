# Kasa Kurgu haftalık uzun bölüm — Dedektif Gölge (yatay 1920x1080): solda gölge oyunu, sağda dedektifin not defteri.
# Bölümler: dedektif/uzun_dosyalar.json (3 vaka: kolay → orta → zor), ilerleme state.json → "uzun_index". dedektif-uzun.yml çalıştırır.
#   SESSIZ_TEST=1 BOLUM_NO=6 python golge/uzun.py kare 5 60 200   → test kareleri
import functools, json, os, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); DED = os.path.join(KOK, "dedektif"); OUT = os.path.join(BURA, "out"); sys.path.insert(0, BURA)
import cv2, numpy as np
import film, motor, senaryo
from motor import *
WW, HH = 1920, 1080; MW = 941; KAGIT = (.83, .80, .71)

class CY(C):
    def __init__(s):
        s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, HH); s.c = cairo.Context(s.sf); s.gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // 4, HH // 4); s.g = cairo.Context(s.gs); s.g.scale(.25, .25)
        for c in (s.c, s.g): c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
def mono(cv, s, x, y, size, col=SY, a=1., anchor=0, maxw=None):
    c = cv.c; c.select_font_face("FreeMono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); g = c.text_extents(s)[4]
    if maxw and g > maxw: size *= maxw / g; c.set_font_size(size); g = maxw
    c.move_to(x - g * anchor, y + size * .3); c.set_source_rgba(*col, a); c.show_text(s); c.new_path(); return g
def _zw():
    y, x = np.mgrid[0:HH // 8, 0:WW // 8].astype(np.float32); r = ((x * 8 - 1000) / 1100) ** 2 + ((y * 8 - 480) / 600) ** 2; g = 9 + 52 * np.exp(-r)
    return cv2.resize(np.stack([g * 1.07, g, g * .97], -1), (WW, HH), interpolation=cv2.INTER_CUBIC).astype(np.uint8)
ZW = _zw(); GRW = [cv2.resize(np.random.default_rng(q).integers(0, 10, (HH // 2, WW // 2), np.uint8), (WW, HH))[..., None].repeat(3, 2) for q in range(6)]
KEN = np.linspace(1, 0, 90, dtype=np.float32)[None, :, None]

def sar(s, n):
    o, c = [], ""
    for w in s.split():
        if len(c) + len(w) + 1 > n and c: o.append(c); c = w
        else: c = (c + " " + w).strip()
    return o + [c]
def defter(cv, V, S, SL, T, t):
    """notlar olay oldukça yazılır; çözümde suçlu kırmızıyla çevrilir"""
    v = V.v; vi = S["vi"]; B = [x for x in SL if x.get("vi") == vi]; ge = lambda x: T - x["bas"]
    with tr(cv, 1440, 486, .010 + .004 * math.sin(T * .7)):
        box(cv, -442, -424, 880, 900, 14, (0, 0, 0), .45); box(cv, -452, -440, 880, 900, 14, KAGIT); [line(cv, [(-412, -282 + q * 58), (396, -282 + q * 58)], 2, (.45, .50, .62), .30) for q in range(13)]; line(cv, [(-362, -430), (-362, 450)], 3, KIR, .45)
        for q in range(9): circ(cv, -416, -380 + q * 98, 13, (.12, .12, .15)); line(cv, [(-416, -380 + q * 98), (-464, -386 + q * 98)], 7, GRI)
        g = mono(cv, f"VAKA {vi + 1}", -336, -376, 54, KIR); mono(cv, buyuk(v["baslik"]), -336 + g + 34, -376, 54, SY, maxw=690 - g - 34); line(cv, [(-336, -334), (370, -338)], 5, SY, .8); y = -288
        coz = next((x for x in B if x["s"] == "suclu"), None); ac = coz is not None and ge(coz) > an(coz, coz.get("vur", 0))
        for j, x in enumerate(x for x in B if x["s"] == "ifade"):
            u = ge(x); a = back(pr(u, .1, .3)); i = x["i"]; kt = ac and i == V.suc; st = sar(x["soz"], 24)[:2]
            if a > 0:
                with tr(cv, -272, y + 62, -.03, a): 
                    box(cv, -56, -62, 112, 124, 6, KAG, 1, SY, 3); c = cv.c; c.save(); c.rectangle(-48, -54, 96, 98); c.clip(); c.set_source_rgba(.5, .52, .58, 1); c.paint(); cv.g.save(); cv.g.new_path(); cv.g.rectangle(0, 0, 0, 0); cv.g.clip()
                    with tr(cv, 0, 38, 0, .60): insan(cv, V.k[i], T)
                    c.restore(); cv.g.restore()
                mono(cv, f"{'ABC'[i]} {V.ad[i]}", -188, y + 20, 48, KIR if kt else SY, cl(a), maxw=560); n = int(sum(map(len, st)) * pr(u, .8, 1.3))
                for r, z in enumerate(st): mono(cv, z[:max(0, n)], -188, y + 66 + 42 * r, 38, (.22, .22, .30)); n -= len(z)
                if kt: e = max(.01, eo(pr(ge(coz) - an(coz, coz.get("vur", 0)), .2, .3))); c = cv.c; c.save(); c.translate(10, y + 58); c.scale(1, .22); c.new_path(); c.arc(0, 0, 368, -.4, -.4 + 2 * math.pi * e); c.restore(); c.set_source_rgba(*KIR, .9); c.set_line_width(8); c.stroke()
            y += 142
        y += 14; line(cv, [(-336, y - 14), (370, y - 16)], 4, SY, .6)
        for j, x in enumerate(x for x in B if x["s"] == "ipucu"):
            u = ge(x)
            if u < 0: break
            st = sar(x["not"], 33); by, ar = (32, 38) if len(st) < 3 else (27, 30); st = st if by == 32 else sar(x["not"], 39)[:3]; n = int(sum(map(len, st)) * pr(u, .4, 2.)); circ(cv, -308, y + 32, 21, SY); mono(cv, str(j + 1), -308, y + 33, 34, KAG, 1, .5)
            for r, z in enumerate(st): mono(cv, z[:max(0, n)], -270, y + 18 + ar * r, by, SY, maxw=640); n -= len(z)
            y += 92
def kare(VL, SL, DUR, T):
    S = next((s for s in reversed(SL) if s["bas"] <= T + 1e-6), SL[0]); t = T - S["bas"]; V = VL[S.get("vi", 0)]; p = cv2.resize(motor.ciz_kare(V, S, t, T, DUR, alt=False)[100:1340], (MW, HH), interpolation=cv2.INTER_AREA); cv = CY(); out = ZW.copy()
    if S.get("vi") is None:      # açılış / kapanış: sahne ortada
        x0 = (WW - MW) // 2; out[:, x0 + 90:x0 + MW - 90] = p[:, 90:-90]; out[:, x0:x0 + 90] = (p[:, :90] * KEN[:, ::-1] + ZW[:, x0:x0 + 90] * (1 - KEN[:, ::-1])).astype(np.uint8); out[:, x0 + MW - 90:x0 + MW] = (p[:, -90:] * KEN + ZW[:, x0 + MW - 90:x0 + MW] * (1 - KEN)).astype(np.uint8); cx = WW / 2
        for j, V2 in enumerate(VL):
            for q, xx in ((0, 250), (1, 1670)):
                if S["s"] == "dedektif" and j < 3: supheli(cv, V2.k[q * 2], xx, 330 + 300 * j, 1.0 * back(pr(t, .2 + .15 * j, .3)), T, bx=.8 if q == 0 else -.8)
    else: out[:, :MW - 90] = p[:, :-90]; out[:, MW - 90:MW] = (p[:, -90:] * KEN + ZW[:, MW - 90:MW] * (1 - KEN)).astype(np.uint8); defter(cv, V, S, SL, T, t); cx = MW / 2
    if t < S["kel"][-1][2] + .4:
        with tr(cv, cx - 540 * .80, 985 - 1400 * .80, 0, .80): altyazi(cv, S, t, 1400, 68)
    cv.c.set_source_rgb(*AMB); cv.c.rectangle(0, HH - 8, WW * T / DUR, 8); cv.c.fill()
    return birles(cv, out, 0, WW, HH, GRW[int(T * 15) % 6])

def bolum(ep):
    VL = [motor.Vaka(v) for v in ep["vakalar"]]; k = {"katil": "katili", "hirsiz": "hırsızı"}
    SL = [dict(s="dedektif", m="Üç vaka. | Dokuz şüpheli. | Ve üç *yalan.", yazi=[["3 VAKA", ""], ["9 ŞÜPHELİ", "dokuz"], ["3 YALAN", "ve", "k"]]),
          dict(s="dedektif", m="Ben *Dedektif *Gölge. | Kuralım basit. | Söylenene değil, | *kanıta inan.", yazi=[["BEN GÖLGE", ""], ["KANITA İNAN", "söylenene", "s"]]),
          dict(s="dedektif", m="İlk vaka *kolay. | İkincisi *zor. | *Sonuncusunu ise, | çok az kişi çözebilir. | *Başlayalım.", yazi=[["KOLAY", ""], ["ZOR", "ikincisi", "s"], ["ÇOK ZOR", "sonuncusunu", "k"]])]
    for j, v in enumerate(ep["vakalar"]):
        for S in senaryo.satirlar(v) if (v.get("golge") or {}).get("satirlar") else senaryo.otomatik(v, True, j + 1):
            S["vi"] = j
            if S["s"] == "ipucu": q = S.get("no", 1) - 1; S["not"] = (v.get("notlar") or v["ipuclari"])[q]
            SL.append(S)
    SL.append(dict(s="dedektif", m="Üç vakadan *kaçını çözdün? | Yorumlara yaz. | Ben *Dedektif *Gölge. | Karanlıkta *görüşürüz.", yazi=[["KAÇINI ÇÖZDÜN?", "", "s"], ["BEN GÖLGE", "ben"]]))
    return VL, SL
def kapak(VL, ep, yol):
    """29 Ara 2026 (Levent): renkli eski Kasa Kurgu kapağı; olmazsa siyah-beyaz Gölge kapağı"""
    try: import kapak_renkli; return kapak_renkli.uzun(ep, yol)
    except Exception as e: print("renkli kapak olmadı, Gölge kapağı kullanılıyor:", str(e)[:200]); kapak_golge(VL, ep, yol)
def kapak_golge(VL, ep, yol):
    cv = CY(); V = VL[-1]
    for i, x in enumerate((880, 1260, 1640)): supheli(cv, V.k[i], x, 800, 1.75, 1.3, bx=-.9, kas=-.7, goz=1.15)
    box(cv, 0, 985, WW, 100, 0, (.03, .03, .05)); dedektif(cv, 330, 1010, 1.62, 1.3, 0, bx=.8); text(cv, "3 VAKA, 3 YALAN", 1230, 170, 176, AMB, isik=.6, ol=18, maxw=1250); text(cv, buyuk(ep["vakalar"][-1]["baslik"]), 1230, 360, 104, KAG, ol=15, maxw=1200)
    ar = cv2.resize(mekan("perde")[380:1250], (WW, HH)); nesne(cv, senaryo.bul(ep["vakalar"][-1]), 640, 560, 250, "s", -.12, isik=.8); cv2.imwrite(yol, cv2.resize(birles(cv, ar, 0, WW, HH), (1280, 720), interpolation=cv2.INTER_AREA), [1, 92])
def main():
    L = json.load(open(os.path.join(DED, "uzun_dosyalar.json"), encoding="utf-8")); sp = os.path.join(DED, "state.json"); D = json.load(open(sp, encoding="utf-8")); no = (os.environ.get("BOLUM_NO") or "").strip(); i = int(no) - 1 if no.isdigit() else D.get("uzun_index", 0)
    if i >= len(L): sys.exit("Bekleyen uzun bölüm yok: sabah görevi yazmalı")
    ep = L[i]; os.makedirs(OUT, exist_ok=True); VL, SL = bolum(ep); DUR, oran = film.seslendir(SL, "/tmp/golge_uzun", en_az=492); print(f"Bölüm {ep['no']}: {DUR / 60:.1f} dk, {len(SL)} sahne", " ".join(f"{S['s']}@{S['bas']:.0f}" for S in SL)); ciz = functools.partial(kare, VL, SL, DUR)
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"{OUT}/u_{t:06.1f}.jpg", ciz(t), [1, 88])
        kapak(VL, ep, f"{OUT}/u_kapak.jpg"); return
    if sum(oran) / len(oran) < .6: sys.exit("Ses metinle uyuşmuyor, yayınlanmıyor")
    film.karistir(SL, DUR, f"{OUT}/ua.wav"); hedef = os.path.join(DED, "uzun_dosya.mp4"); film.render(ciz, SL, WW, HH, f"{OUT}/ua.wav", hedef, f"{OUT}/up"); kp = os.path.join(DED, "uzun_kapak.jpg"); kapak(VL, ep, kp)
    dk = lambda s: f"{int(s // 60):02d}:{int(s % 60):02d}"; bl = ["00:00 Dedektif Gölge"] + [f"{dk(next(S['bas'] for S in SL if S.get('vi') == j))} Vaka {j + 1}: {v['baslik']} ({v.get('zorluk', '')})" for j, v in enumerate(ep["vakalar"])] + [f"{dk(SL[-1]['bas'])} Kaçını çözdün?"]
    json.dump({"video": hedef, "kapak": kp, "baslik": (ep.get("yt_baslik") or f"3 Vaka, 9 Şüpheli: Hepsini Çözebilir misin? 🕵️ Dedektif Gölge #{ep['no']}")[:100],
               "aciklama": f"Dedektif Gölge #{ep['no']}: {ep['baslik']}.\n\nZorluğu artan üç kurgusal vaka. İfadeleri dinle, deftere düşen kanıtlara bak, videoyu durdur ve yalancıyı bul. Kaçını çözdüğünü yorumlara yaz!\n\n📌 Bölümler\n" + "\n".join(bl) + "\n\nTüm vakalar ve kişiler kurgusaldır.\n\n#dedektif #katilkim #bulmaca #zekasorusu #kasakurgu",
               "etiketler": ["dedektif", "katil kim", "hırsız kim", "dedektif bulmacaları", "zeka soruları", "polisiye bulmaca", "gizem çözme", "mantık soruları", "kasa kurgu", "animasyon"], "sure_dk": round(DUR / 60, 1)}, open(os.path.join(DED, "uzun_yayin.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not no.isdigit(): D["uzun_index"] = i + 1; json.dump(D, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
if __name__ == "__main__": main()
