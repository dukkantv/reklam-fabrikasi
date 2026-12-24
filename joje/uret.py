# Kanal Deneyi günlük kısası: Joje anlatıyor (24 Ara 2026). Konular ve sıra aynı: yeni_format/dukkan_konular.json, durum.json → "dukkan".
# Neden: Joje'li ilk kısa 28 günün en iyisi oldu (1.710 izlenme, %74 tutma; düz yazılı kısalar %36-55). Sahneye isteğe bağlı "telefon" ve "nesne" yazılabilir:
#   "telefon": {"tip": "uyari|bildirim|reklam|ayar|yazi", "ikon": "warning", "baslik": "...", "metin": "...", "satirlar": [["Ev Wi-Fi", "locked", true]]}   "nesne": ["thermometer", "battery"]
#   python joje/uret.py                 → sıradaki konu: joje/out/video.mp4 + kapak.jpg + yayin.json        KONU_NO=25: o konu
#   SESSIZ_TEST=1 KONU_NO=25 python joje/uret.py kare [sn ...]   → test kareleri
import functools, json, math, os, re, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); OUT = os.path.join(BURA, "out"); YF = os.path.join(KOK, "yeni_format"); sys.path[:0] = [BURA, os.path.join(KOK, "golge"), KOK, YF]
import cv2, numpy as np
from PIL import Image
from karakter import *
import motor as M
from motor import an, altyazi, sade
F2 = "Inter Display ExtraBold"; BG = (13, 11, 18); RENK = {"yesil": GREEN, "sari": YEL, "kirmizi": RED, "mavi": BLUE}
ust = lambda s: str(s).replace("i", "İ").replace("ı", "I").upper()
IKON = [("35|derece|sıcak|ısı|ısın", "thermometer"), ("güneş", "sun"), ("yastık|yatak", "bed"), ("şarj|pil|batarya", "battery"), ("kılıf|telefon", "mobile-phone"), ("mikrofon|dinle|kulak|konuş", "microphone"), ("on yedi bin|araştır|incele|üniversite", "magnifying-glass-tilted-left"),
        ("konum|harita", "world-map"), ("reklam", "loudspeaker"), ("wi-fi|wifi|modem|ağ", "wireless"), ("parola|şifre", "locked-with-key"), ("vpn|koru|güven", "shield"), ("şirket", "office-building"), ("izin|liste|madde", "clipboard"), ("virüs", "bug"), ("banka|kart", "credit-card"),
        ("para|lira|dolar", "money-bag"), ("link|adres|site", "link"), ("polis|savcı", "police-officer"), ("mesaj|sms", "envelope"), ("sil|çöp", "wastebasket"), ("foto|resim", "framed-picture"), ("kamera", "camera"), ("kilit", "locked"), ("soğuk|buz", "ice"), ("uçak", "airplane"), ("su|ıslak", "droplet"),
        ("saat|dakika|gece", "alarm-clock"), ("google|arama", "magnifying-glass-tilted-left"), ("uygulama|program", "laptop"), ("yavaş", "hourglass-not-done"), ("göz|gör", "eye"), ("beyin|akıl", "brain"), ("çocuk", "girl")]
_ik = {}


def ikon(cv, ad, x, y, boy, rot=0., a=1., isik=0., renk=YEL):
    """renkli simge (simgeler/*.webp, MIT)"""
    if boy < 2: return
    if ad not in _ik:
        im = Image.open(os.path.join(KOK, "simgeler", ad + ".webp")).convert("RGBA"); im = im.crop(im.getbbox()); q = 420 / max(im.size); z = np.asarray(im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS)).astype(np.float32); al = z[..., 3:] / 255; b = np.concatenate([z[..., 2::-1] * al, z[..., 3:]], -1).astype(np.uint8).copy(order="C")
        _ik[ad] = (cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0]), b)
    sf, b = _ik[ad]; h, w = b.shape[:2]; q = boy / 420
    if isik: gr = cairo.RadialGradient(x, y, 10, x, y, boy * .9); gr.add_color_stop_rgba(0, *renk, .5 * isik); gr.add_color_stop_rgba(1, *renk, 0); cv.g.set_source(gr); cv.g.new_path(); cv.g.arc(x, y, boy * .9, 0, 7); cv.g.fill()
    c = cv.c; c.save(); c.translate(x, y); c.rotate(rot); c.scale(q, q); c.set_source_surface(sf, -w / 2, -h / 2); c.paint_with_alpha(cl(a)); c.restore()
def buyuk(cv, s, boy, maxw, n=2):
    """metni en çok n satıra sığacak en büyük boyla böler → (boy, satırlar)"""
    while boy > 60:
        L = sar(cv, s, boy, maxw, 9)
        if len(L) <= n and all(tw(cv, l, boy) <= maxw for l in L): return boy, L
        boy -= 6
    return boy, sar(cv, s, boy, maxw, n)
def ikonlar(S):
    if S.get("nesne"): return S["nesne"]
    m = " " + (S["sc"].get("seslendirme", "") + " " + S["sc"].get("buyuk", "")).lower(); bul = []
    for k, ad in IKON:
        q = re.search(r"(?<![a-zçğıöşü])(" + k + ")", m)
        if q and ad not in [b for _, b in bul]: bul.append((q.start(), ad))
    return [ad for _, ad in sorted(bul)][:3] or ["mobile-phone"]
def sar(cv, s, size, maxw, n=3):
    L, cur = [], ""
    for w in s.split():
        if cur and tw(cv, cur + " " + w, size) > maxw: L.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return (L + [cur])[:n]


def telefon(cv, S, x, y, s, t, rot=0.):
    """gerçek telefon görünümü: durum çubuğu + içerik. merkez x,y; 430x820 ölçek s"""
    T = S["sc"].get("telefon") or dict(tip="yazi", yazi=S["sc"].get("ekran", "?")); w, h = 430, 820; tip = T.get("tip", "yazi")
    with tr(cv, x, y, rot, s):
        box(cv, -w / 2 - 18, -h / 2 - 18, w + 36, h + 36, 78, (.05, .05, .07), 1, WHT, 10, .22); box(cv, -w / 2, -h / 2, w, h, 60, (.95, .95, .97) if tip in ("ayar", "bildirim") else (.10, .10, .15)); koyu = tip in ("ayar", "bildirim"); yz = DARK if koyu else WHT
        text(cv, "14:07", -w / 2 + 44, -h / 2 + 42, 30, yz, font=F2, anchor=0); [box(cv, w / 2 - 128 + 14 * i, -h / 2 + 50 - 6 * i, 9, 8 + 6 * i, 2, yz) for i in range(4)]; box(cv, w / 2 - 62, -h / 2 + 29, 38, 22, 6, yz, 1); box(cv, -56, -h / 2 + 22, 112, 30, 15, (.02, .02, .03))
        k = back(pr(t, -.1, .3)); nab = 1 + .03 * math.sin(t * 9)
        if tip == "yazi": text(cv, T["yazi"], 0, -20, 170, RED, isik=.7, maxw=350)
        elif tip == "uyari":
            with tr(cv, 0, -150, 0, nab): ikon(cv, T.get("ikon", "warning"), 0, 0, 210, isik=.6, renk=RED)
            [text(cv, l, 0, 40 + 58 * i, 50, WHT, maxw=370) for i, l in enumerate(sar(cv, T["baslik"], 50, 370, 2))]; [text(cv, l, 0, 178 + 42 * i, 32, GREY, font=F2, maxw=370) for i, l in enumerate(sar(cv, T.get("metin", ""), 32, 370))]
            if T.get("dugme"): box(cv, -150, 290, 300, 76, 38, RED); text(cv, T["dugme"], 0, 328, 36, WHT, maxw=270)
        elif tip == "bildirim":
            box(cv, -w / 2 + 18, -250, w - 36, 330, 34, WHT, 1, (.82, .82, .86), 3); ikon(cv, T.get("ikon", "envelope"), -w / 2 + 66, -200, 62); text(cv, T.get("kimden", ""), -w / 2 + 110, -212, 31, DARK, font=F2, anchor=0, maxw=250); text(cv, "şimdi", -w / 2 + 110, -178, 24, (.5, .5, .56), font=F2, anchor=0)
            [text(cv, l, -w / 2 + 44, -122 + 44 * i, 34, RED if "http" in l or l.startswith("www") else DARK, font=F2, anchor=0, maxw=w - 86) for i, l in enumerate(sar(cv, T["metin"], 34, w - 90, 5))]
        elif tip == "reklam":
            box(cv, -w / 2 + 22, -270, w - 44, 540, 34, (.16, .16, .23)); text(cv, "Sponsorlu", -w / 2 + 48, -232, 26, GREY, font=F2, anchor=0)
            with tr(cv, 0, -60, .05 * math.sin(t * 3), nab): ikon(cv, T.get("ikon", "running-shoe"), 0, 0, 250, isik=.4)
            text(cv, T["baslik"], 0, 130, 56, YEL, maxw=350); box(cv, -150, 176, 300, 66, 33, BLUE); text(cv, T.get("dugme", "Hemen al"), 0, 209, 32, WHT)
        elif tip == "ayar":
            text(cv, T["baslik"], -w / 2 + 34, -290, 50, DARK, anchor=0, maxw=360)
            for i, (ad, ik_, ac) in enumerate(T["satirlar"][:5]):
                yy = -210 + 104 * i; box(cv, -w / 2 + 18, yy, w - 36, 88, 22, WHT); ikon(cv, ik_, -w / 2 + 66, yy + 44, 50) if ik_ else None; text(cv, ad, -w / 2 + 106, yy + 44, 32, DARK, font=F2, anchor=0, maxw=210)
                box(cv, w / 2 - 102, yy + 24, 70, 40, 20, GREEN if ac else (.80, .80, .84)); circ(cv, w / 2 - 102 + (50 if ac else 20), yy + 44, 16, WHT)


def cip(cv, s, x, y, t, col=RED, size=40):
    g = tw(cv, s, size, F2) + 56; k = eo(pr(t, 0, .22)); box(cv, x - g / 2 * k, y - 34, g * k, 68, 34, col); text(cv, s, x, y, size, WHT, k, F2)
def damga(cv, s, x, y, u, col=RED, boy=120):
    if u < 0: return
    k = 2.2 - 1.2 * eo(pr(u, 0, .16)); g = tw(cv, s, boy); q = min(1, 860 / (g + 80))
    with tr(cv, x + 10 * math.exp(-u * 7) * math.sin(u * 70), y, -.10, k * q): box(cv, -g / 2 - 40, -boy * .68, g + 80, boy * 1.36, 20, (.10, .02, .04), .92, col, 12, .8); text(cv, s, 0, 0, boy, col, eo(pr(u, 0, .1)), isik=.6)


# ---------- sahneler ----------
def s_kanca(cv, S, t, d):
    v = d * .52; k = eio(pr(t, v, .4)); sc = S["sc"]; zemin(cv, 1 - k); B, L = buyuk(cv, ust(sc.get("buyuk", "")), 158, 960); ad = B * 1.02; [text(cv, l, 540, 240 + ad * i, B, YEL if i == len(L) - 1 else WHT, isik=.35 if i == len(L) - 1 else 0, ol=18) for i, l in enumerate(L)]
    alt_ = 240 + ad * (len(L) - 1) + B * .62; s0 = min(.86, (GROUND + 20 - alt_) / 880); s1 = min(1.0, (GROUND + 90 - alt_) / 880)      # telefon yazının altına sığar
    P = gec(t, [(0, POZ["sok"], 0), (v * .5, POZ["dusun"], .3)]); joje(cv, mix(262, 60, k), GROUND, .80, P, t); telefon(cv, S, mix(735, 600, k), mix(alt_ + 440 * s0, alt_ + 440 * s1, k), mix(s0, s1, k), t, .05 * math.sin(t * 2.1) * (1 - .6 * k) + .04 * (1 - k))
    return YEL
def s_efsane(cv, S, t, d):
    sc = S["sc"]; v = max(.9, d * .50); u = t - v; zemin(cv); L = sar(cv, "“" + sc["balon"] + "”", 66, 760, 3); hh = 100 + 84 * len(L); y0 = 330; s_ = 1 + .02 * math.sin(t * 5); kap = 1 - .55 * eo(pr(u, 0, .3)) if u > 0 else 1
    with tr(cv, 540, y0 + hh / 2, 0, s_): box(cv, -430, -hh / 2, 860, hh, 56, WHT, kap); cv.c.new_path(); cv.c.move_to(-240, hh / 2 - 4); cv.c.line_to(-262, hh / 2 + 84); cv.c.line_to(-150, hh / 2 - 4); cv.c.set_source_rgba(*WHT, kap); cv.c.fill(); [text(cv, l, 0, -hh / 2 + 92 + 84 * i, 66, DARK, kap, maxw=790) for i, l in enumerate(L)]
    [komsu(cv, x, GROUND, s, t, GREY if u < 0 else (.36, .36, .43), 1. if u < 0 else 0., .8 if u < 0 else 0., i * 1.7) for i, (x, s) in enumerate(((150, 1.35), (320, 1.6), (490, 1.4)))]
    joje(cv, 820, GROUND, .82, gec(t, [(0, POZ["dusun"], 0), (v, POZ["hayir"], .22)]), t); damga(cv, sc.get("damga", "YANLIŞ"), 540, y0 + hh / 2, u); return RED
def s_gercek(cv, S, t, d):
    sc = S["sc"]; col = RENK.get(sc.get("renk", "yesil"), GREEN); I = ikonlar(S); n = len(I); j = min(n - 1, int(t / d * n)); u = t - j * d / n; zemin(cv)
    if sc.get("baslik"): cip(cv, sc["baslik"], 540, 190, t, col if col != YEL else (.72, .50, .05))
    B, L = buyuk(cv, ust(sc.get("buyuk", "")), 158, 960); z = 1 + .10 * (1 - pr(t, .12, .25)); [text(cv, l, 540, 320 + B * .98 * i, B * z, col, isik=.45, ol=18) for i, l in enumerate(L)]
    by = 320 + B * .98 * (len(L) - 1) + 130
    if sc.get("bar") is not None: p = float(sc["bar"]) * eio(pr(t, .3, 1.4)); box(cv, 130, by, 820, 74, 37, (.2, .19, .26)); box(cv, 138, by + 8, max(60, 804 * p), 58, 29, col, 1, col, 4, .7); text(cv, sc.get("bar_sol", ""), 140, by + 110, 38, GREY, font=F2, anchor=0); text(cv, sc.get("bar_sag", ""), 940, by + 110, 38, GREY, font=F2, anchor=1); by += 120
    ikon(cv, I[j], 725 + 700 * (1 - eo(pr(u, 0, .28))) * (j > 0), 860 + 14 * math.sin(t * 2.6), 400 * (back(pr(u, 0, .3)) if j == 0 else 1), .07 * math.sin(t * 2.2), isik=.8, renk=col)
    joje(cv, 285, GROUND, .82, gec(t, [(0, POZ["goster"], 0), (d * .5, POZ["yukari" if S["i"] % 2 else "dusun"], .3)]), t)
    if sc.get("cip"): c = pr(t, d * .55, .3); (c > 0) and cip(cv, sc["cip"], 540, by + 20, t - d * .55, (.05, .45, .27), 46)
    return col
def s_uyari(cv, S, t, d):
    sc = S["sc"]; zemin(cv); sa = 10 * math.sin(t * 34) * math.exp(-t * 2.2)
    with tr(cv, 540 + sa, 0): [text(cv, l, 0, 270 + B * i, B, RED, isik=.7, ol=18) for B, L in [buyuk(cv, ust(sc.get("buyuk", "!")), 170, 960)] for i, l in enumerate(L)]
    if sc.get("alt"): text(cv, sc["alt"], 540, 560, 60, WHT, eo(pr(t, .5, .3)), maxw=960)
    I = ikonlar(S); ikon(cv, I[0], 760, 860, 360 * back(pr(t, .05, .3)), .06 * math.sin(t * 12), isik=.8, renk=RED); joje(cv, 300, GROUND, .86, POZ["panik"], t)
    if sc.get("damga"): damga(cv, sc["damga"], 540, 640, t - d * .5, RED, 90)
    return RED
def s_liste(cv, S, t, d):
    sc = S["sc"]; I = sc["maddeler"][:3]; n = len(I); W_ = [w for i in I for w in [next((x for x in i.split() if len(x) > 3), i.split()[0])]]; Z = []
    for i, w in enumerate(W_): z = an(S, sade(w)[:5]); Z.append(z if z != S["sure"] * .5 else d * (.12 + .28 * i))
    Z = sorted(Z); Z = [max(z, .35 + .5 * i) for i, z in enumerate(Z)]; X, Y = [360, 480, 600][:n], [1040, 800, 560][:n]; text(cv, ust(sc.get("etiket", "BUNU YAP")), 540, 250, 110, GREEN, isik=.4, ol=16, maxw=960)
    for i in range(n):
        on = pr(t, Z[i] + .12, .16); k = back(pr(t, .04 * i, .3)); yy = Y[i] + 10 * math.sin(math.pi * pr(t, Z[i] + .12, .22))
        with tr(cv, X[i], yy, 0, k): box(cv, -310, 0, 740 if i < 2 else 700, 148, 38, mixc(DARK, (.05, .19, .13), on), 1, mixc((.40, .39, .48), GREEN, on), 8, .7 * on); circ(cv, -238, 74, 46, mixc((.40, .39, .48), GREEN, on)); (tik(cv, -238, 74, 22, pr(t, Z[i] + .16, .25), (.03, .16, .09), 13) if on > .5 else text(cv, str(i + 1), -238, 74, 54, WHT)); text(cv, I[i], -172, 74, 52, WHT, .5 + .5 * on, F2, 0, maxw=560)
    # Joje basamak basamak zıplar
    nok = [(120, GROUND)] + [(X[i] - 238, Y[i]) for i in range(n)]; i = sum(t > z for z in Z); x, y = nok[i]; h = 0
    if i:
        u = pr(t, Z[i - 1], .30)
        if u < 1: x, y = mix(nok[i - 1][0], x, eio(u)), mix(nok[i - 1][1], y, u); h = math.sin(u * math.pi); y -= 130 * h
    zemin(cv, .5); f = math.sin(t * 13); joje(cv, x, y, .40, pmix(POZ["tamam"], poz(el=(-178, -380), er=(178, -380), al=(-60, -50), ar=(40, -10), gul=1.1, sev=.7, agiz=.5), h) if i < n or h else poz(el=(-178, -395 + 20 * f), er=(178, -395 - 20 * f), gul=1.25, kas=1, sev=.85, renk=GREEN), t, golge=False); return GREEN
def s_son(cv, S, t, d):
    sc = S["sc"]; zemin(cv); L = sar(cv, sc.get("yarin", "Sıradaki deneyi sen seç"), 88, 900, 3); text(cv, ust(sc.get("ust", "SIRADAKİ")), 540, 210, 62, RED, isik=.4); [text(cv, l, 540, 320 + 100 * i, 88, WHT, eo(pr(t, .05 + .1 * i, .22)), ol=14, maxw=940) for i, l in enumerate(L)]
    y = 320 + 100 * len(L) + 40; k = back(pr(t, d * .45, .3)); 
    if k > 0:
        with tr(cv, 540, y + 24, 0, k * (1 + .04 * math.sin(t * 8))): box(cv, -230, -58, 460, 116, 58, RED, 1, RED, 5, .6); text(cv, "TAKİP ET", 0, 0, 62, WHT)
    f = math.sin(t * 12); joje(cv, 540, GROUND, .82, gec(t, [(0, POZ["el_salla"], 0), (d * .45, poz(el=(-178, -395 + 22 * f), er=(178, -395 - 22 * f), gul=1.25, kas=1, sev=.9, renk=GREEN), .25)]), t); return BLUE
SAHNE = dict(kanca=s_kanca, efsane=s_efsane, gercek=s_gercek, uyari=s_uyari, liste=s_liste, son=s_son)


@functools.lru_cache(None)
def arka(renk):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); r = np.sqrt((x - W / 16) ** 2 + ((y - 88) * .85) ** 2); k = np.exp(-(r / 85) ** 2)[..., None]; im = np.array(BG, np.float32) + k * np.array([c * 62 for c in renk], np.float32); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); im += np.random.default_rng(1).normal(0, 1.6, (H, W, 1)); im = np.clip(im, 0, 255).astype(np.uint8)[..., ::-1].copy()
    for yy in range(60, H, 90):
        for xx in range(45, W, 90): cv2.circle(im, (xx, yy), 2, (52, 46, 48), -1, cv2.LINE_AA)
    return im
def birlestir(cv, renk):
    cv.sf.flush(); cv.gs.flush(); fg = np.frombuffer(cv.sf.get_data(), np.uint8).reshape(H, W, 4); gl = np.frombuffer(cv.gs.get_data(), np.uint8).reshape(H // 4, W // 4, 4)[..., :3]; gl = cv2.add(cv2.GaussianBlur(gl, (0, 0), 5), cv2.GaussianBlur(gl, (0, 0), 16)); out = cv2.add(arka(renk), cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR))
    return cv2.add(cv2.multiply(out, cv2.cvtColor(255 - fg[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255), fg[..., :3])
def ciz(SL, DUR, T, alt=True):
    S = next((s for s in reversed(SL) if s["bas"] <= T + 1e-6), SL[0]); t = T - S["bas"]; cv = C(); g = 1 + .035 * (1 - eo(pr(t, 0, .22))) * (S["i"] > 0)
    with tr(cv, 540, 860, 0, g), tr(cv, -540, -860): renk = SAHNE[S["sc"]["tip"]](cv, S, t, S["sure"])
    if alt:
        text(cv, "KANAL DENEYİ", 540, 96, 34, GREY, .9, F2)
        if t < S["kel"][-1][2] + .4: altyazi(cv, S, t, 1400, 74)
        cv.c.set_source_rgb(*RED); cv.c.rectangle(0, H - 10, W * T / DUR, 10); cv.c.fill()
    return birlestir(cv, renk)
def kapak(konu, SL, yol):
    """soru + telefon + şaşkın Joje: konu bir bakışta anlaşılır"""
    cv = C(); S = SL[0]; b = konu.get("kapak") or re.sub(r"[^\w\s%'’?!.,:-]", "", konu["baslik"].split("?")[0] + "?").strip(); B, L = buyuk(cv, ust(b), 170, 985, 3 if len(b) > 24 else 2); [text(cv, l, 540, 330 + B * i, B, YEL if i == len(L) - 1 else WHT, isik=.4 if i == len(L) - 1 else 0, ol=20) for i, l in enumerate(L)]
    zemin(cv); y = 330 + B * len(L); telefon(cv, S, 745, max(1010, y + 400), .92, 1., .07); joje(cv, 270, GROUND + 240, 1.0, POZ["sok"], 1.); cv2.imwrite(yol, birlestir(cv, BLUE), [1, 92])


def isaretle(m, alt):
    """altyazıdaki **vurgulu** kelimeler konuşmada da sarı olsun"""
    v = {sade(w)[:5] for p in re.findall(r"\*\*(.+?)\*\*", alt or "") for w in p.split() if len(sade(w)) > 2}; W_ = m.split(); n = ["*" + w if sade(w)[:5] in v else w for w in W_]
    if not any(w.startswith("*") for w in n): i = max(range(len(n)), key=lambda q: len(sade(n[q]))); n[i] = "*" + n[i]
    return " ".join(n)
def satirlar(konu): return [dict(m=isaretle(sc["seslendirme"], sc.get("altyazi")), s="sahne", tarz="samimi", sc=sc, i=i, nesne=sc.get("nesne"), ara=.26 if i < len(konu["sahneler"]) - 1 else .9) for i, sc in enumerate(konu["sahneler"])]
def karistir(SL, DUR, yol):
    import kit
    from kit import SR, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding
    m, mz = kit.Mix(DUR), kit.Mix(DUR); [m.add(S["x"], S["bas"] + S["on"]) for S in SL]; b = 60 / 118; ak = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]; mel = [76, None, 72, 74, 76, None, 79, None, 77, None, 74, 72, 74, None, 71, None]; n = 0; tt = 0.
    while tt < DUR - .3:
        ch = ak[(n // 8) % 4]; h = n % 8; g = mel[n % 16]
        if h in (0, 3, 6): mz.add(note(hz(ch[0] - 12), .3, "piano", .34, a=.004, r=.2), tt)
        if h % 2: [mz.add(note(hz(c + 12), .16, "piano", .10, a=.003, r=.1), tt) for c in ch]
        if g and ((n // 32) % 2 == 0 or n % 4 == 0): mz.add(note(hz(g), .22, "piano", .12, a=.003, r=.12), tt)
        if h in (0, 4): mz.add(sfx_thud(.22) * .28, tt)
        mz.add(sfx_tick() * .10, tt); n += 1; tt += b / 2
    fx = lambda s, a, v=1.: m.add(s, max(0, a), v * .42)
    for S in SL:
        a, d, tp = S["bas"], S["sure"], S["sc"]["tip"]; S["i"] and fx(sfx_whoosh(.35), a - .08, .8)
        if tp == "kanca": fx(sfx_pop(900, .12), .02, 1.2); fx(sfx_ding(), .1, .6); fx(sfx_whoosh(.4), a + d * .52, .7)
        elif tp == "efsane": fx(sfx_thud(.6), a + max(.9, d * .5), 1.8)
        elif tp == "gercek": fx(sfx_ding(), a + .1, .7); [fx(sfx_pop(700 + 160 * j, .12), a + j * d / max(1, len(ikonlar(S))), 1.1) for j in range(len(ikonlar(S)))]
        elif tp == "uyari": fx(sfx_thud(.6), a + .02, 1.8)
        elif tp == "liste": [fx(sfx_pop(660 * 1.19 ** j, .12), a + d * (.14 + .28 * j), 1.3) for j in range(len(S["sc"]["maddeler"][:3]))]
        elif tp == "son": fx(sfx_ding(), a + d * .45, 1.)
    if os.environ.get("SESSIZ_TEST"): return
    zf = cv2.blur(np.abs(m.buf).reshape(-1, 1), (1, 4801)).ravel(); m.buf[:len(mz.buf)] += mz.buf * np.where(zf[:len(mz.buf)] > .012, .20, .34).astype(np.float32); m.save(yol + ".ham.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol + ".ham.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,afade=t=out:st={DUR - .5:.2f}:d=0.5", "-ar", "48000", "-ac", "2", yol], check=True)


def main():
    import film
    K = json.load(open(f"{YF}/dukkan_konular.json", encoding="utf-8")); dy = f"{YF}/durum.json"; D = json.load(open(dy, encoding="utf-8")) if os.path.exists(dy) else {}; no = os.environ.get("KONU_NO", "").strip(); i = int(no) - 1 if no.isdigit() else D.get("dukkan", 0)
    if i >= len(K): print("Kanal Deneyi konu stoğu bitti — yeni konular yazılmalı"); sys.exit(3)
    konu = K[i]; os.makedirs(OUT, exist_ok=True); SL = satirlar(konu); DUR, oran = film.seslendir(SL, "/tmp/joje_ses"); print(f"Konu {i + 1}: {konu['baslik']} · {DUR:.1f} sn"); cz = functools.partial(ciz, SL, DUR)
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        for j, t in enumerate(map(float, sys.argv[2:]) if len(sys.argv) > 2 else [q for S in SL for q in (S["bas"] + .02 if S["i"] == 0 else S["bas"] + S["sure"] * .3, S["bas"] + S["sure"] * .82)]): cv2.imwrite(f"{OUT}/j_{j:02d}.jpg", cz(t), [1, 88])
        kapak(konu, SL, f"{OUT}/j_kapak.jpg"); return
    if sum(oran) / len(oran) < .6: sys.exit("Ses metinle uyuşmuyor, yayınlanmıyor")
    karistir(SL, DUR, f"{OUT}/a.wav"); film.render(cz, SL, W, H, f"{OUT}/a.wav", f"{OUT}/video.mp4", f"{OUT}/p"); kapak(konu, SL, f"{OUT}/kapak.jpg")
    json.dump({"video": f"{OUT}/video.mp4", "kapak": f"{OUT}/kapak.jpg", "baslik": konu["baslik"][:100], "aciklama": konu["aciklama"] + "\n\n#doğrubilinenyanlışlar #telefon #bilgi #shorts", "etiketler": konu.get("etiketler", "doğru bilinen yanlışlar,telefon,bilgi,teknoloji,ipucu")}, open(f"{OUT}/yayin.json", "w", encoding="utf-8"), ensure_ascii=False)
    if not no.isdigit(): D["dukkan"] = i + 1; json.dump(D, open(dy, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if __name__ == "__main__": main()
