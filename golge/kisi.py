# Dedektif Gölge: vakaya göre kendiliğinden kurulan şüpheliler (saç, şapka, gözlük, sakal, kıyafet).
import hashlib
from cizgi import *

KADIN = set("""ece emine nil hülya gizem aslı selma pelin aylin suna nermin leyla handan elvan rezzan seçil oya pınar ayşe fatma zeynep elif
merve esra derya sevgi sevim gül gülay nur nuran melek meltem ebru burcu canan ceren defne deniz dilek duygu emel feride figen filiz gonca
hale hande hatice ilknur inci ipek irem jale lale mine müge naz nazan nesrin neslihan nilay nilgün özge özlem perihan rana reyhan sanem seda
selin sema serpil sibel songül şule tuba tülay yasemin yeliz yıldız zehra zerrin buse cansu damla ela gamze belgin beril bahar aysel aynur
arzu asuman ayla ayten berna betül çiğdem didem dilara fulya funda güler gülşen hacer havva hülya hüsniye kadriye mualla mukaddes münevver
nalan nazlı necla nermin nihal nurten oylum pakize pervin saadet sabiha semra sevda sevil simge şenay şerife şeyma türkan ülkü vildan""".split())
ROL = [  # (rolde geçen parça, özellikler)
    ("aşçı", dict(sapka="sef", giysi="onluk")), ("fırın", dict(sapka="sef", giysi="onluk")), ("pasta", dict(giysi="onluk")),
    ("garson", dict(giysi="papyon")), ("güvenlik", dict(sapka="kep", giysi="kravat")), ("bekçi", dict(sapka="kep")), ("görevli", dict(giysi="kravat")),
    ("kurye", dict(sapka="kep", giysi="fermuar")), ("şoför", dict(sapka="kasket")), ("tamirci", dict(sapka="kasket")), ("teknik", dict(sapka="kasket", giysi="fermuar")),
    ("balıkçı", dict(sapka="bere")), ("dağ", dict(sapka="bere", giysi="atki")), ("kayak", dict(sapka="bere", giysi="atki")), ("odun", dict(sapka="bere", giysi="atki")),
    ("öğrenci", dict(giysi="fermuar")), ("yazılım", dict(gozluk=True, giysi="fermuar")), ("doktor", dict(gozluk=True, giysi="kravat")),
    ("avukat", dict(gozluk=True, giysi="kravat")), ("öğretmen", dict(gozluk=True)), ("yönetici", dict(yas=1, giysi="kravat")), ("müdür", dict(yas=1, giysi="kravat")),
    ("emekli", dict(yas=1)), ("dede", dict(yas=1)), ("nine", dict(yas=1)), ("piyanist", dict(giysi="papyon")), ("müzik", dict(giysi="papyon")),
    ("misafir", dict(sapka="melon")), ("konuğu", dict(sapka="melon")), ("ev sahibi", dict(giysi="kolye"))]
SAC_K = ["bob", "uzun", "topuz", "kivircik", "kuyruk"]; SAC_E = ["kisa", "yana", "dalgali", "kel", "dik"]


def kisiler(v):
    """vakadaki 3 şüpheliyi birbirinden kolay ayrılacak biçimde kurar; şüphelide 'tip' varsa o kazanır"""
    out, kul = [], set()
    for i, s in enumerate(v["supheliler"]):
        ad = s["ad"].split()[0].replace("I", "ı").replace("İ", "i").lower(); h = int(hashlib.md5((s["ad"] + v["baslik"]).encode()).hexdigest(), 16)
        k = ad in KADIN or "hanım" in s["ad"].lower(); o = dict(cins="k" if k else "e")
        hv = SAC_K if k else SAC_E
        o["sac"] = next(x for x in hv[h % 5:] + hv[:h % 5] if x not in kul)
        o["yuz"] = "" if k else ["", "biyik", "sakal", "sakal", "biyik"][(h >> 8) % 5]
        o["giysi"] = (["kolye", "yaka", "atki"] if k else ["papyon", "kravat", "kazak"])[(h >> 16) % 3]
        o["gozluk"] = (h >> 24) % 4 == 0
        for p, oz in ROL:
            if p in s.get("rol", "").lower(): o.update(oz); break
        if k and o.get("sapka") in ("kasket", "melon"): o["sapka"] = "klos"
        if o["yuz"] and o["yuz"] in kul: o["yuz"] = next((x for x in ("biyik", "sakal", "") if x not in kul), "")
        o.update(s.get("tip") or {}); kul |= {o["sac"], o["yuz"]}; o["to"] = (h >> 4) % 30 / 10; out.append(o)
    return out


def insan(cv, o, t, bx=0., by=0., goz=1., kas=0., hal="", ter=0.):
    """omuz + baş; (0,0) = boyun. Yaklaşık 200 yüksek, 220 geniş"""
    k = o["cins"] == "k"; sac = o["sac"]; sp = o.get("sapka"); gy = -64; a = 21; m = -26
    sr = (.70, .70, .73) if o.get("yas") else (.11, .11, .14) if o["to"] < 1.6 else (.27, .27, .32)
    gen = 84 if k else 106; gv = SY if o["to"] < 2 else (.10, .10, .135); gv = o.get("govde") or gv; gs = o.get("giysi", "")
    # arka saç
    if k and sac == "uzun": yol(cv, lambda c: (c.move_to(-56, -112), c.curve_to(-96, -80, -62, -30, -80, 40), c.curve_to(-60, 62, 60, 62, 80, 40), c.curve_to(62, -30, 96, -80, 56, -112), c.close_path()), sr)
    if k and sac == "bob": yol(cv, lambda c: (c.move_to(-64, -100), c.curve_to(-84, -30, -74, -4, -56, -2), c.line_to(56, -2), c.curve_to(74, -4, 84, -30, 64, -100), c.close_path()), sr)
    if k and sac == "kivircik": [circ(cv, 66 * math.cos(q * .52 + .1), -72 + 66 * math.sin(q * .52 + .1), 28, sr) for q in range(-1, 8)]
    if k and sac == "kuyruk":
        w = .06 * math.sin(t * 2.3)
        with tr(cv, 40, -112, w): yol(cv, lambda c: (c.move_to(0, -10), c.curve_to(70, -30, 74, 50, 52, 104), c.curve_to(44, 60, 30, 30, 0, 16), c.close_path()), sr)
    # gövde
    yol(cv, lambda c: (c.move_to(-gen, 138), c.curve_to(-gen, 40, -gen * .6, 22, -24, 14), c.line_to(24, 14), c.curve_to(gen * .6, 22, gen, 40, gen, 138), c.close_path()), gv, 1, (.24, .24, .30), 3)
    box(cv, -15, -20, 30, 44, 6, TEN)
    if gs in ("papyon", "kravat"):
        yol(cv, lambda c: (c.move_to(-26, 14), c.line_to(0, 84), c.line_to(26, 14), c.close_path()), KAG)
        if gs == "papyon": yol(cv, lambda c: (c.move_to(-19, 16), c.line_to(19, 34), c.line_to(19, 16), c.line_to(-19, 34), c.close_path()))
        else: yol(cv, lambda c: (c.move_to(-8, 18), c.line_to(8, 18), c.line_to(10, 66), c.line_to(0, 80), c.line_to(-10, 66), c.close_path()), (.30, .30, .36))
    elif gs == "kazak": box(cv, -30, 2, 60, 24, 11, (.36, .36, .42)); [line(cv, [(-60, 66 + 24 * q), (60, 66 + 24 * q)], 7, (.36, .36, .42), .8) for q in range(3)]
    elif gs == "atki": box(cv, -40, 2, 80, 27, 13, (.62, .62, .67)); box(cv, 10, 14, 27, 88, 8, (.62, .62, .67)); [line(cv, [(12, 58 + 16 * q), (35, 58 + 16 * q)], 5, SY, .5) for q in range(2)]
    elif gs == "yaka": yol(cv, lambda c: (c.move_to(-58, 28), c.curve_to(-20, 62, 20, 62, 58, 28), c.curve_to(30, 8, -30, 8, -58, 28), c.close_path()), (.60, .60, .65))
    elif gs == "kolye": [circ(cv, q * 11, 32 - abs(q) * 5, 6, KAG) for q in range(-4, 5)]
    elif gs == "onluk": box(cv, -44, 44, 88, 110, 8, KAG); line(cv, [(-40, 48), (-24, 16)], 7, KAG); line(cv, [(40, 48), (24, 16)], 7, KAG)
    elif gs == "fermuar": line(cv, [(0, 26), (0, 136)], 5, GRI, .8); yol(cv, lambda c: (c.move_to(-34, 16), c.line_to(0, 42), c.line_to(34, 16), c.line_to(28, 4), c.line_to(0, 26), c.line_to(-28, 4), c.close_path()), (.32, .32, .38))
    # baş
    ell(cv, 0, -62, 51 if k else 55, 60 if k else 62, TEN)
    if not k or sac in ("topuz", "kuyruk"): [circ(cv, q * (53 if not k else 50), -58, 11, TEN) for q in (-1, 1)]
    if o.get("yuz") == "sakal":
        yol(cv, lambda c: (c.move_to(-56, -58), c.curve_to(-62, 30, 62, 30, 56, -58), c.curve_to(46, -40, 28, -44, 0, -44), c.curve_to(-28, -44, -46, -40, -56, -58), c.close_path()), sr if sr[0] > .2 else (.17, .17, .21)); m = -22
    if o.get("yuz") == "uzunsakal":
        yol(cv, lambda c: (c.move_to(-55, -62), c.curve_to(-66, 10, -34, 78, 0, 104), c.curve_to(34, 78, 66, 10, 55, -62), c.curve_to(44, -42, 26, -46, 0, -46), c.curve_to(-26, -46, -44, -42, -55, -62), c.close_path()), (.70, .70, .73)); m = -22
    # ön saç
    if k:
        if sac == "topuz" and sp != "ortu": circ(cv, 0, -140, 28, sr)
        if sac == "kivircik": [circ(cv, -44 + 22 * q, -112 + 5 * abs(q - 2), 21, sr) for q in range(5)]
        elif sac == "bob": yol(cv, lambda c: (c.move_to(-66, -50), c.curve_to(-82, -148, 82, -148, 66, -50), c.curve_to(56, -70, 54, -84, 50, -90), c.line_to(-50, -90), c.curve_to(-54, -84, -56, -70, -66, -50), c.close_path()), sr)
        else: yol(cv, lambda c: (c.move_to(-57, -58), c.curve_to(-68, -146, 68, -146, 57, -58), c.curve_to(50, -92, 22, -104, -10, -108), c.curve_to(-30, -98, -48, -88, -57, -58), c.close_path()), sr)
    elif sac == "kel": [line(cv, [(q * 53, -84), (q * 49, -52)], 14, sr) for q in (-1, 1)]
    elif sac == "kisa": yol(cv, lambda c: (c.move_to(-58, -66), c.curve_to(-70, -146, 70, -146, 58, -66), c.curve_to(48, -108, -48, -108, -58, -66), c.close_path()), sr)
    elif sac == "yana": yol(cv, lambda c: (c.move_to(-59, -66), c.curve_to(-74, -142, 20, -156, 66, -126), c.curve_to(60, -116, 64, -84, 58, -66), c.curve_to(48, -92, 30, -100, 6, -98), c.curve_to(-22, -96, -46, -104, -50, -74), c.close_path()), sr)
    elif sac == "dik": yol(cv, lambda c: (c.move_to(-58, -68), [c.line_to(-60 + 20 * q, (-150 if q % 2 else -122) + 5 * abs(q - 3)) for q in range(7)], c.line_to(58, -68), c.curve_to(46, -104, -46, -104, -58, -68), c.close_path()), sr)
    else: [circ(cv, -50 + 20 * q, -112 - 12 * math.sin(q / 5 * math.pi), 19, sr) for q in range(6)]
    # şapka
    if sp == "kasket": yol(cv, lambda c: (c.move_to(-68, -92), c.curve_to(-86, -142, -30, -160, 10, -150), c.curve_to(68, -148, 80, -112, 64, -94), c.close_path()), (.24, .24, .30)); yol(cv, lambda c: (c.move_to(-68, -96), c.curve_to(-30, -84, 30, -84, 66, -96), c.curve_to(88, -86, 60, -76, 0, -78), c.curve_to(-60, -76, -88, -86, -68, -96), c.close_path()))
    elif sp == "melon": yol(cv, lambda c: (c.move_to(-56, -100), c.curve_to(-58, -174, 58, -174, 56, -100), c.close_path())); box(cv, -78, -108, 156, 14, 7, SY); line(cv, [(-54, -114), (54, -114)], 8, GRI)
    elif sp == "klos": yol(cv, lambda c: (c.move_to(-72, -82), c.curve_to(-74, -160, 74, -160, 72, -82), c.curve_to(40, -98, -40, -98, -72, -82), c.close_path()), (.24, .24, .30)); line(cv, [(-65, -96), (0, -107), (65, -96)], 9, GRI)
    elif sp == "bere": yol(cv, lambda c: (c.move_to(-62, -88), c.curve_to(-66, -168, 66, -168, 62, -88), c.close_path()), (.42, .42, .48)); box(cv, -66, -108, 132, 27, 12, (.60, .60, .66)); circ(cv, 0, -154, 17, KAG)
    elif sp == "kep": yol(cv, lambda c: (c.move_to(-60, -96), c.curve_to(-74, -150, 74, -150, 60, -96), c.close_path()), (.15, .15, .20), 1, GRI, 3); box(cv, -70, -104, 140, 14, 7, SY); circ(cv, 0, -120, 10, KAG)
    elif sp == "sef": [circ(cv, q * 34, -150 - (10 if q == 0 else 0), 31, KAG) for q in (-1, 0, 1)]; box(cv, -50, -142, 100, 48, 6, KAG); line(cv, [(-48, -100), (48, -100)], 4, GRI)
    elif sp == "ortu":
        yol(cv, lambda c: (c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD), c.move_to(0, -140), c.curve_to(-92, -138, -84, -40, -66, 4), c.curve_to(-84, 30, -92, 52, -84, 66), c.curve_to(-40, 40, 40, 40, 84, 66), c.curve_to(92, 52, 84, 30, 66, 4), c.curve_to(84, -40, 92, -138, 0, -140), c.close_path(),
            c.move_to(0, -112), c.curve_to(54, -110, 50, -34, 25, -14), c.curve_to(12, -4, -12, -4, -25, -14), c.curve_to(-50, -34, -54, -110, 0, -112), c.close_path()), o.get("ortu", (.52, .52, .58))); cv.c.set_fill_rule(cairo.FILL_RULE_WINDING)
        line(cv, [(-10, 8), (-26, 44)], 4, SY, .35); line(cv, [(10, 8), (24, 42)], 4, SY, .35)
    elif sp == "sarik":
        ell(cv, 0, -122, 74, 36, KAG); ell(cv, 0, -146, 40, 24, (.70, .69, .66)); [line(cv, [(-66 + 24 * q, -112), (-30 + 24 * q, -146)], 4, GRI, .7) for q in range(5)]
    elif sp == "kavuk":
        ell(cv, 0, -148, 84, 58, KAG); [line(cv, [(q * 30, -98), (q * 38, -190)], 4, GRI, .6) for q in (-1, 0, 1)]; line(cv, [(0, -160), (6, -236)], 13, GRI); circ(cv, 0, -140, 13, AMB, isik=.5)
    elif sp == "fes": yol(cv, lambda c: (c.move_to(-46, -100), c.line_to(-38, -172), c.line_to(38, -172), c.line_to(46, -100), c.close_path()), (.26, .26, .32)); line(cv, [(0, -172), (44, -158), (48, -118)], 5, GRI)
    if hal == "sok": goz *= 1.25
    if hal == "uyku":
        for q in (-1, 1): circ(cv, q * a, gy - 4, 13, SY, 1, 6, 0, .35, 2.8)
    else: gozler(cv, 0, gy, a, t, bx, by, goz, kas, tohum=o["to"], r=12)
    if o.get("gozluk"): [circ(cv, q * a, gy, 21, SY, 1, 5) for q in (-1, 1)]; line(cv, [(-4, gy), (4, gy)], 5, SY)
    if o.get("yuz") == "biyik": yol(cv, lambda c: (c.move_to(0, -42), c.curve_to(-16, -52, -34, -42, -40, -30), c.curve_to(-24, -32, -10, -28, 0, -35), c.curve_to(10, -28, 24, -32, 40, -30), c.curve_to(34, -42, 16, -52, 0, -42), c.close_path())); m = -20
    ag = KAG if o.get("yuz") == "sakal" else SY
    if hal == "sok": ell(cv, 0, m + 3, 9, 12, ag)
    elif hal == "konus": ell(cv, 0, m, 11, 3 + 7 * abs(math.sin(t * 11 + math.sin(t * 5))), ag)
    elif hal == "uzgun": line(cv, [(-13, m + 5), (-5, m - 1), (6, m - 1), (14, m + 5)], 6, ag)
    elif hal == "gul": yol(cv, lambda c: (c.move_to(-19, m - 6), c.curve_to(-12, m + 13, 12, m + 13, 19, m - 6), c.curve_to(8, m, -8, m, -19, m - 6), c.close_path()), ag)
    elif hal == "sirit": line(cv, [(-13, m - 3), (0, m + 4), (15, m - 6)], 6, ag)
    else: line(cv, [(-10, m + 1), (0, m), (11, m - 2)], 6, ag)
    if ter:
        for q in range(3): u = (t * .8 + q / 3) % 1; ell(cv, (-1, 1, -1)[q] * (60 + 7 * q), -118 + 104 * u, 6, 9, (.45, .72, 1.), ter * math.sin(math.pi * u))
