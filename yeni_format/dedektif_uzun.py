# Kasa Kurgu — haftalık uzun "DEDEKTİF DOSYASI" (yatay 16:9, ~10–12 dk). 1 Ara 2026, Levent onayladı.
# Rakip modeli (You Solve The Case): bir bölümde zorluğu artan 3 vaka (kolay → orta → zor final).
# Her vaka: bölüm kartı, olay tutanağı, şüpheliler, ifadeler, ipuçları, "videoyu durdur" geri sayımı, çözüm + şüpheli şüpheli analiz.
# Bölümler dedektif/uzun_dosyalar.json'da, ilerleme dedektif/state.json → "uzun_index".
#   python dedektif_uzun.py               → sıradaki bölümü üretir (dedektif/uzun_yayin.json yazar)
#   SESSIZ_TEST=1 python dedektif_uzun.py kare 5 60 120 → test kareleri (out/ku_*.jpg)
import json, os, sys

import numpy as np
from PIL import Image, ImageDraw

import kit
from kit import (font, tr_upper, clamp, prog, ease_out, back_out, wrap, glow_text, paste_alpha, stamp, vignette,
                 grain, seslendir, Mix, note, hz, sfx_whoosh, sfx_thud, sfx_pop, sfx_tick, sfx_ding, sfx_shutter,
                 sfx_type, sikistir, tg_video, SR)

W, H, FPS = 1920, 1080, 30
kit.W, kit.H = W, H   # kit.render/Writer yatay çalışsın
BURA = os.path.dirname(os.path.abspath(__file__))
DED = os.path.join(BURA, "..", "dedektif")
TARZ = "dedektif"
HARF = "ABC"
YEL, INK, TYPE, CREAM = (255, 205, 60), (190, 30, 40), (40, 34, 28), (244, 236, 216)
ZOR = {"kolay": ("KOLAY", (90, 190, 110)), "orta": ("ORTA", (240, 180, 50)), "zor": ("ZOR · FİNAL", (225, 60, 60))}
SORU = {"katil": "KATİL KİM?", "hirsiz": "HIRSIZ KİM?"}
SUCLU = {"katil": "KATİL", "hirsiz": "HIRSIZ"}
rng = np.random.default_rng(7)


# ---------------- arka planlar ----------------
def _doku(renk, kum=40, blur=1.0):
    from PIL import ImageFilter
    n = rng.integers(0, kum, (H, W)).astype(np.uint8)
    n = np.asarray(Image.fromarray(n).filter(ImageFilter.GaussianBlur(blur)), np.float32)
    arr = np.array(renk, np.float32)[None, None] * (0.6 + n[..., None] / 120)
    arr *= vignette(W, H, 0.8)[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")


MASA = _doku((92, 62, 40), 50, 1.6)
PANO = _doku((150, 104, 62), 60, 1.2)
KARA = _doku((26, 24, 30), 30, 2.0)
VIG = vignette(W, H, 0.55)


def kagit(w, h, renk=CREAM):
    n = rng.integers(0, 18, (h, w)).astype(np.float32)
    arr = np.array(renk, np.float32)[None, None] - n[..., None]
    L = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")
    return L


def golgeli(img, L, xy, aci=0, alpha=1.0):
    if aci:
        L = L.rotate(aci, resample=Image.BICUBIC, expand=True)
    g = Image.new("RGBA", (L.width + 60, L.height + 60), (0, 0, 0, 0))
    g.paste((0, 0, 0, 110), (30, 40), L.split()[3])
    from PIL import ImageFilter
    g = g.filter(ImageFilter.GaussianBlur(14))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    x, y = int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)
    lay.alpha_composite(g, (max(0, x - 30), max(0, y - 30)))
    lay.alpha_composite(L, (x, y))
    paste_alpha(img, lay, alpha)


def ust_yazi(img, txt, y=90, size=72, renk=YEL, alpha=1.0):
    glow_text(img, (W / 2, y), txt, font("black", size), renk, glow=10, strength=1, alpha=alpha)


# ---------------- parçalar ----------------
def polaroid(harf, ad, rol, w=300):
    h = int(w * 1.25)
    L = Image.new("RGBA", (w, h), (248, 246, 240, 255)); d = ImageDraw.Draw(L)
    ph = (18, 18, w - 18, int(h * 0.74))
    d.rectangle(ph, fill=(70, 84, 96, 255))
    cx = w / 2
    d.ellipse((cx - 50, ph[1] + 50, cx + 50, ph[1] + 155), fill=(24, 28, 34, 255))
    d.rounded_rectangle((cx - 96, ph[1] + 160, cx + 96, ph[3] + 40), radius=70, fill=(24, 28, 34, 255))
    d.rectangle((ph[0], ph[3], ph[2], ph[3] + 40), fill=(248, 246, 240, 255))
    d.text((cx, ph[1] + 110), "?", font=font("black", 66), fill=(90, 100, 110, 255), anchor="mm")
    f = font("black", 40)
    nm = tr_upper(ad)
    while f.getlength(nm) > w - 30:
        f = font("black", f.size - 2)
    d.text((cx, int(h * 0.83)), nm, font=f, fill=TYPE + (255,), anchor="mm")
    f2 = font("mono", 26)
    rl = rol[:1].upper() + rol[1:]
    while f2.getlength(rl) > w - 16:
        f2 = font("mono", f2.size - 1)
    d.text((cx, int(h * 0.93)), rl, font=f2, fill=(90, 80, 70, 255), anchor="mm")
    d.ellipse((w - 74, 6, w - 6, 74), fill=INK + (255,))
    d.text((w - 40, 40), harf, font=font("black", 42), fill=(255, 255, 255, 255), anchor="mm")
    return L


def kart(baslik, metin, w=1500, renk=YEL, koyu=True, fs=46, maxsatir=7):
    f = font("bold", fs)
    sat = wrap(metin, f, w - 120)
    while len(sat) > maxsatir and fs > 30:
        fs -= 3; f = font("bold", fs); sat = wrap(metin, f, w - 120)
    h = 130 + len(sat) * (fs + 16) + 30
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), radius=26, fill=((18, 16, 15, 240) if koyu else CREAM + (250,)),
                        outline=renk + (255,), width=5)
    fb = font("black", 40)
    bw = fb.getlength(baslik) + 60
    d.rounded_rectangle((40, 30, 40 + bw, 92), radius=14, fill=renk + (255,))
    d.text((40 + bw / 2, 61), baslik, font=fb, fill=(20, 16, 10, 255), anchor="mm")
    for i, s in enumerate(sat):
        d.text((50, 130 + i * (fs + 16) + fs / 2), s, font=f,
               fill=((250, 246, 236, 255) if koyu else TYPE + (255,)), anchor="lm")
    return L


# ---------------- bölüm (episode) ----------------
class Bolum:
    def __init__(self, ep, metin_ses):
        self.ep = ep
        self.seg = []   # (tip, vaka_idx, ek, sure, ses_wav)
        self.plan = []
        t = 0.0
        for tip, vi, ek, metin, en_az in self.akış():
            s = metin_ses(metin)
            d = max(en_az, len(s) / SR + 1.2)
            self.plan.append(dict(tip=tip, vi=vi, ek=ek, bas=t, sure=d, ses=s, metin=metin))
            t += d
        self.DUR = t
        self.pol = [[polaroid(HARF[i], s["ad"], s["rol"]) for i, s in enumerate(v["supheliler"])]
                    for v in ep["vakalar"]]

    def akış(self):
        ep = self.ep
        n = len(ep["vakalar"])
        yield ("giris", -1, None,
               f"Dedektif Dosyası, bölüm {ep['no']}. Bu gece masamızda {n} dosya var. Zorluk her vakada artıyor. "
               "Her vakada ifadeleri dinle, ipuçlarını topla ve yalan söyleyeni bul. "
               "Kaç tanesini çözebildiğini yorumlara yaz. Hazırsan ilk dosyayı açıyoruz.", 9)
        for k, v in enumerate(ep["vakalar"]):
            z = ZOR[v.get("zorluk", "orta")][0].split(" ")[0].lower()
            yield ("kapak", k, None, f"Vaka {k + 1}. {v['baslik']}. Zorluk: {z}.", 5)
            yield ("olay", k, None, v["olay"] + " " + v.get("detay", ""), 8)
            sup = v["supheliler"]
            yield ("supheli", k, None, "Şüpheliler. " + " ".join(f"{HARF[i]}, {s['ad']}, {s['rol']}." for i, s in enumerate(sup)), 7)
            yield ("ifade", k, None, "Şimdi ifadeleri dinleyelim. İçlerinden biri yalan söylüyor. " +
                   " ".join(f"{sup[i]['ad']}: {t}" for i, t in enumerate(v["ifadeler"])), 12)
            sira = ["Birinci", "İkinci", "Üçüncü"]
            for i, c in enumerate(v["ipuclari"][:3]):
                yield ("ipucu", k, i, f"{sira[i]} ipucu. {c}", 7)
            yield ("not", k, None, "Dedektif notlarımızı toparlayalım. Elimizde üç ifade ve üç ipucu var. " +
                   " ".join(v["ipuclari"][:3]) + " Hangi ifade bu ipuçlarıyla çelişiyor?", 10)
            yield ("dur", k, None, f"Şimdi videoyu durdur ve düşün. {SORU.get(v.get('tur'), 'Suçlu kim?').capitalize()} "
                   "Cevabını yorumlara yaz. On saniyen var.", 14)
            yield ("cozum", k, None, "Ve çözüm. " + v["cozum"], 10)
            for i, a in enumerate(v.get("analiz", [])):
                yield ("analiz", k, i, f"{sup[i]['ad']}. {a}", 6)
        yield ("son", -1, None,
               "Bu bölümün üç dosyası da kapandı. Üçünü de çözdüysen gerçek bir dedektifsin. "
               "Kaç tanesini bildiğini yorumlara yaz. Her gün kısa vakalar, her hafta yeni bir Dedektif Dosyası. "
               "Kasa Kurgu'yu takip etmeyi unutma.", 10)

    # ----- çizimler -----
    def pano(self, img, k, isik=None, damga=None, lt=99, y=470, olcek=1.2):
        img.alpha_composite(PANO)
        xs = [W / 2 - 520, W / 2, W / 2 + 520]
        for i, P in enumerate(self.pol[k]):
            kk = back_out(prog(lt, 0.3 + i * 0.6, 0.4))
            if kk <= 0:
                continue
            sc = olcek if isik is None else (olcek * 1.1 if i == isik else olcek * 0.83)
            P2 = P.resize((int(P.width * sc), int(P.height * sc)))
            golgeli(img, P2, (xs[i], y), aci=[-4, 2, -2][i], alpha=clamp(kk * 2) * (0.45 if isik is not None and i != isik else 1))
            d = ImageDraw.Draw(img)
            d.ellipse((xs[i] - 16, y - P2.height / 2 - 12, xs[i] + 16, y - P2.height / 2 + 20), fill=(210, 30, 40, 255))
        if damga:
            for i, (txt, renk, t) in damga.items():
                stamp(img, xs[i], y - 25 * olcek, txt, font("black", 64), color=renk, t=t, angle=-10)  # fotoğrafın üstünde: isim okunur kalsın

    def frame(self, t):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        p = next((x for x in self.plan if x["bas"] <= t < x["bas"] + x["sure"]), self.plan[-1])
        lt, dur, k = t - p["bas"], p["sure"], p["vi"]
        v = self.ep["vakalar"][k] if k >= 0 else None
        tip = p["tip"]
        if tip == "giris":
            img.alpha_composite(KARA)
            a = ease_out(prog(lt, 0.2, 0.8))
            glow_text(img, (W / 2, 380), "DEDEKTİF DOSYASI", font("black", 140), (255, 255, 255), glow=18, strength=1, alpha=a)
            glow_text(img, (W / 2, 520), f"BÖLÜM {self.ep['no']}", font("black", 70), YEL, glow=10, strength=1, alpha=ease_out(prog(lt, 1.0, 0.6)))
            for i, vv in enumerate(self.ep["vakalar"]):
                kk = back_out(prog(lt, 2.0 + i * 0.7, 0.4))
                if kk > 0:
                    zad, zr = ZOR[vv.get("zorluk", "orta")]
                    L = kart(f"VAKA {i + 1} · {zad}", vv["baslik"], w=540, renk=zr, fs=42, maxsatir=2)
                    golgeli(img, L, (W / 2 + (i - 1) * 590, 790), aci=[-2, 1, -1][i], alpha=clamp(kk * 2))
        elif tip == "kapak":
            img.alpha_composite(MASA)
            zad, zr = ZOR[v.get("zorluk", "orta")]
            P = kagit(1100, 640, (208, 172, 108)); d = ImageDraw.Draw(P)
            d.text((550, 120), f"VAKA #{k + 1}", font=font("mono", 64), fill=(80, 56, 26, 255), anchor="mm")
            f = font("black", 92)
            for j, s in enumerate(wrap(tr_upper(v["baslik"]), f, 980)[:2]):
                d.text((550, 300 + j * 110), s, font=f, fill=TYPE + (255,), anchor="mm")
            golgeli(img, P, (W / 2, 560 + (1 - ease_out(prog(lt, 0, 0.6))) * 500), aci=-2)
            stamp(img, W / 2 + 420, 330, zad, font("black", 70), color=zr, t=prog(lt, 1.0, 0.5), angle=-12)
        elif tip == "olay":
            img.alpha_composite(MASA)
            P = kagit(1500, 860); d = ImageDraw.Draw(P)
            d.text((70, 80), "OLAY TUTANAĞI", font=font("mono", 56), fill=INK + (255,), anchor="lm")
            d.line((70, 130, 1430, 130), fill=TYPE + (160,), width=3)
            metin = v["olay"] + "\n" + v.get("detay", "")
            f = font("mono", 42)
            sat = []
            for par in metin.split("\n"):
                sat += wrap(par, f, 1360) + [""]
            while len(sat) > 14:
                f = font("mono", f.size - 3); sat = []
                for par in metin.split("\n"):
                    sat += wrap(par, f, 1360) + [""]
            n = int(sum(len(s) for s in sat) * clamp((lt - 0.4) / max(1, dur * 0.8)))
            for j, s in enumerate(sat):
                if n <= 0:
                    break
                d.text((70, 200 + j * (f.size + 18)), s[:n], font=f, fill=TYPE + (255,), anchor="lm")
                n -= len(s)
            golgeli(img, P, (W / 2, 560), aci=1)
        elif tip == "supheli":
            self.pano(img, k, lt=lt)
            ust_yazi(img, "ŞÜPHELİLER")
        elif tip == "ifade":
            img.alpha_composite(KARA)
            ust_yazi(img, "İFADELER")
            glow_text(img, (W / 2, 170), "Biri yalan söylüyor", font("bold", 46), (255, 255, 255), glow=4, strength=0)
            adim = max(1.5, (dur - 1.5) / 3)
            for i, txt in enumerate(v["ifadeler"][:3]):
                kk = back_out(prog(lt, 0.4 + i * adim, 0.4))
                if kk <= 0:
                    continue
                s = v["supheliler"][i]
                L = kart(f"{HARF[i]} · {tr_upper(s['ad'])}", f"“{txt}”", w=560, renk=YEL, koyu=False, fs=40, maxsatir=8)
                golgeli(img, L, (W / 2 + (i - 1) * 600, 600), alpha=clamp(kk * 2))
        elif tip == "ipucu":
            self.pano(img, k, y=380, olcek=0.9)
            for i in range(p["ek"] + 1):
                son = i == p["ek"]
                kk = back_out(prog(lt, 0.2, 0.4)) if son else 1.0
                if not son:
                    continue
                L = kart(f"İPUCU {i + 1}", v["ipuclari"][i], w=1500)
                img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(120 * clamp(kk)))))
                golgeli(img, L, (W / 2, 850), alpha=clamp(kk))
            ust_yazi(img, f"VAKA {k + 1} · İPUÇLARI", size=60)
        elif tip == "not":
            self.pano(img, k)
            img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 150)))
            ust_yazi(img, "DEDEKTİF NOTLARI", size=64)
            for i, c in enumerate(v["ipuclari"][:3]):
                kk = back_out(prog(lt, 0.3 + i * 0.5, 0.4))
                if kk > 0:
                    L = kart(f"İPUCU {i + 1}", c, w=560, fs=34, maxsatir=7)
                    golgeli(img, L, (W / 2 + (i - 1) * 600, 640), alpha=clamp(kk * 2))
        elif tip == "dur":
            self.pano(img, k)
            img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 185)))
            glow_text(img, (W / 2, 200), "VİDEOYU DURDUR", font("black", 110), (255, 255, 255), glow=14, strength=1)
            glow_text(img, (W / 2, 330), SORU.get(v.get("tur"), "SUÇLU KİM?"), font("black", 80), YEL, glow=10, strength=1)
            for i, s in enumerate(v["supheliler"]):
                L = Image.new("RGBA", (520, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rounded_rectangle((0, 0, 520, 110), radius=55, fill=(24, 22, 20, 255), outline=YEL + (255,), width=4)
                d.ellipse((14, 10, 104, 100), fill=INK + (255,))
                d.text((59, 55), HARF[i], font=font("black", 54), fill=(255, 255, 255, 255), anchor="mm")
                d.text((130, 55), tr_upper(s["ad"]), font=font("black", 50), fill=(255, 255, 255, 255), anchor="lm")
                golgeli(img, L, (W / 2 + (i - 1) * 580, 520))
            bas = max(0.0, dur - 11.0)
            if bas <= lt < bas + 10:
                cd = 10 - int(lt - bas)
                r, fr = 110, (lt - bas) % 1.0
                L = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.ellipse((W / 2 - r, 800 - r, W / 2 + r, 800 + r), outline=(80, 80, 80, 255), width=14)
                d.arc((W / 2 - r, 800 - r, W / 2 + r, 800 + r), -90, -90 + 360 * (1 - fr), fill=INK + (255,), width=14)
                d.text((W / 2, 800), str(cd), font=font("black", 110), fill=(255, 255, 255, 255), anchor="mm")
                img.alpha_composite(L)
            glow_text(img, (W / 2, 990), f"Cevabını yorumlara yaz: Vaka {k + 1} → A, B ya da C",
                      font("bold", 44), (255, 255, 255), glow=4, strength=0)
        elif tip in ("cozum", "analiz"):
            d0 = v["dogru"]
            sk = SUCLU.get(v.get("tur"), "SUÇLU")
            dam = {d0: (sk, INK, prog(lt, 0.6, 0.4) if tip == "cozum" else 1.0)}
            if tip == "analiz" or lt > 3:
                for i in range(3):
                    if i != d0:
                        dam[i] = ("TEMİZ", (70, 170, 100), 1.0 if tip == "analiz" else prog(lt, 3.0 + i * 0.4, 0.4))
            self.pano(img, k, isik=(p["ek"] if tip == "analiz" else d0), damga=dam, y=390, olcek=1.0)
            if tip == "cozum":
                # 15 Ara 2026: uzun çözüm metni alt kenara ve kanal yazısına taşıyordu → 410 px'e sığana kadar küçült
                for fs in (40, 37, 34, 32, 30):
                    L = kart("ÇÖZÜM", v["cozum"], w=1760, renk=INK, fs=fs, maxsatir=99)
                    if L.height <= 410:
                        break
            else:
                i = p["ek"]
                L = kart(f"{HARF[i]} · {tr_upper(v['supheliler'][i]['ad'])}", v["analiz"][i], w=1600,
                         renk=(INK if i == d0 else (70, 170, 100)), fs=40, maxsatir=5)
            golgeli(img, L, (W / 2, min(870, H - 65 - L.height / 2)), alpha=clamp(ease_out(prog(lt, 0.2, 0.4))))
            ust_yazi(img, f"VAKA {k + 1} · ÇÖZÜM", size=60)
        elif tip == "son":
            img.alpha_composite(KARA)
            glow_text(img, (W / 2, 300), "DOSYALAR KAPANDI", font("black", 120), (255, 255, 255), glow=16, strength=1)
            for i, vv in enumerate(self.ep["vakalar"]):
                kk = back_out(prog(lt, 0.8 + i * 0.5, 0.4))
                if kk > 0:
                    sk = vv["supheliler"][vv["dogru"]]["ad"]
                    L = kart(f"VAKA {i + 1}", f"{vv['baslik']}: {sk}", w=560, renk=YEL, fs=40, maxsatir=3)
                    golgeli(img, L, (W / 2 + (i - 1) * 600, 580), alpha=clamp(kk * 2))
            glow_text(img, (W / 2, 860), "Kaç tanesini bildin? Yorumlara yaz.", font("black", 60), YEL,
                      glow=10, strength=1, alpha=ease_out(prog(lt, 3, 0.5)))
            glow_text(img, (W / 2, 950), "Her Salı ve Perşembe yeni Dedektif Dosyası · KASA KURGU", font("bold", 42),
                      (255, 255, 255), glow=4, strength=0, alpha=ease_out(prog(lt, 4, 0.5)))
        # geçiş (kararma)
        fade = min(prog(lt, 0, 0.3), 1 - prog(lt, dur - 0.25, 0.25))
        if tip in ("ipucu", "analiz") and lt > 0.01:
            fade = 1.0
        if fade < 1:
            img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (1 - fade)))))
        arr = np.asarray(img.convert("RGB"), np.float32) * VIG[..., None]
        out = Image.fromarray(grain(arr.astype(np.uint8), 5, seed=int(t * FPS))).convert("RGBA")
        ImageDraw.Draw(out).text((W - 40, H - 34), "KASA KURGU · DEDEKTİF DOSYASI", font=font("bold", 26),
                                 fill=(210, 190, 160, 170), anchor="rm")
        return out

    def ses(self, yol):
        m = Mix(self.DUR)
        for tt in np.arange(0, self.DUR, 4.0):
            for n in (38, 45, 50):
                m.add(note(hz(n), 4.6, "pad", 0.035, a=0.8, r=1.0), tt)
        for p in self.plan:
            a = p["bas"]
            m.add(p["ses"], a + 0.4, 1.7)
            if p["tip"] in ("kapak", "giris"):
                m.add(sfx_whoosh(0.6), a, 0.6); m.add(sfx_thud(), a + 1.0, 0.7)
            elif p["tip"] == "supheli":
                for i in range(3):
                    m.add(sfx_shutter(), a + 0.3 + i * 0.6, 0.7)
            elif p["tip"] in ("ipucu", "analiz"):
                m.add(sfx_pop(500, 0.2), a + 0.2, 0.8)
            elif p["tip"] == "dur":
                bas = a + max(0.0, p["sure"] - 11.0)
                for i in range(10):
                    m.add(sfx_tick() * 1.6, bas + i)
                m.add(sfx_ding(), bas + 10, 0.7)
            elif p["tip"] == "cozum":
                m.add(sfx_thud(), a + 0.6, 0.9)
        m.save(yol)


def yukle():
    dosyalar = json.load(open(os.path.join(DED, "uzun_dosyalar.json"), encoding="utf-8"))
    sp = os.path.join(DED, "state.json")
    durum = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    secili = (os.environ.get("BOLUM_NO") or "").strip()
    idx = int(secili) - 1 if secili.isdigit() else durum.get("uzun_index", 0)
    if idx >= len(dosyalar):
        sys.exit("Yeni uzun Dedektif Dosyası bölümü yok — sabah görevi yazmalı")
    return dosyalar[idx], idx, durum, sp, secili


def hazirla():
    ep, idx, durum, sp, secili = yukle()
    os.makedirs("/tmp/ku", exist_ok=True)
    sayac = [0]

    def metin_ses(mt):
        sayac[0] += 1
        s, _ = seslendir(TARZ, mt, f"/tmp/ku/s{sayac[0]}.wav", hiz=0.97)
        return s
    return Bolum(ep, metin_ses), ep, idx, durum, sp, secili


def main():
    B, ep, idx, durum, sp, secili = hazirla()
    print(f"Dedektif Dosyası {ep['no']}: {B.DUR / 60:.1f} dk, {len(B.plan)} sahne")
    os.makedirs("out", exist_ok=True)
    kit.render("out/_ku_v.mp4", B.DUR, B.frame)
    B.ses("out/_ku_a.wav")
    hedef = os.path.join(DED, "uzun_dosya.mp4")
    sikistir("out/_ku_v.mp4", hedef, "out/_ku_a.wav")
    # kapak: giriş karesinden (3 vaka kartı görünür) + kapak_seo
    kapak = os.path.join(DED, "uzun_kapak.jpg")
    kare = B.frame(min(5.5, B.plan[0]["sure"] - 0.5)).convert("RGB")
    kare.save(os.path.join(DED, "uzun_kare.jpg"), quality=92)
    try:
        sys.path.insert(0, os.path.join(BURA, ".."))
        import kapak_ciz
        import kapak_seo
        # 16 Ara 2026 (Levent): kapakta bölümün vakaları görünsün → her vakanın nesnesi (kapak_ciz.py)
        nes = []
        for v in ep["vakalar"]:
            nes += [x for x in kapak_seo.nesne_bul([(v["baslik"], 3), (v["olay"], 1)], "kasakurgu") if x not in nes][:1]
        kapak_ciz.ciz("kasakurgu", {"konu": ep["vakalar"][-1]["baslik"], "kanca": "3 VAKA 3 YALANCI", "nesneler": nes[-2:],
                                    "zemin": ep["no"] % 6}, kapak, dikey=False)
    except Exception as e:
        print("Kapak çizilemedi, kare kullanılıyor:", str(e)[:150])
        kare.save(kapak, quality=92)
    bolum_satir, zaman = [], 0.0
    for p in B.plan:
        if p["tip"] == "kapak":
            v = ep["vakalar"][p["vi"]]
            bolum_satir.append(f"{int(p['bas'] // 60):02d}:{int(p['bas'] % 60):02d} Vaka {p['vi'] + 1}: {v['baslik']} ({v.get('zorluk', '')})")
    bolum_satir.insert(0, "00:00 Giriş")
    sonbas = next(p["bas"] for p in B.plan if p["tip"] == "son")
    bolum_satir.append(f"{int(sonbas // 60):02d}:{int(sonbas % 60):02d} Cevaplar ve skor")
    baslik = f"3 Vaka, 3 Yalancı: Hepsini Çözebilir misin? | Dedektif Dosyası #{ep['no']}"
    aciklama = (f"Dedektif Dosyası #{ep['no']}: {ep['baslik']}.\n\n"
                "Zorluğu artan üç kurgusal vaka. Her vakada ifadeleri dinle, ipuçlarını topla, videoyu durdur ve "
                "yalan söyleyeni bul. Kaç tanesini çözdüğünü yorumlara yaz!\n\n📌 Bölümler\n" + "\n".join(bolum_satir) +
                "\n\nTüm vakalar ve kişiler kurgusaldır. Anlatım yapay zekâ destekli seslendirmedir.\n\n"
                "#dedektif #katilkim #bulmaca #zekasorusu #kasakurgu")
    json.dump({"video": hedef, "kapak": kapak, "baslik": baslik[:100], "aciklama": aciklama,
               "etiketler": ["dedektif", "katil kim", "hırsız kim", "dedektif bulmacaları", "zeka soruları",
                             "polisiye bulmaca", "gizem çözme", "mantık soruları", "kasa kurgu", "dedektif oyunu"],
               "sure_dk": round(B.DUR / 60, 1)},
              open(os.path.join(DED, "uzun_yayin.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tg_video(hedef, f"🕵️ Dedektif Dosyası #{ep['no']} hazır · {B.DUR / 60:.1f} dk")
    if not secili.isdigit():
        durum["uzun_index"] = idx + 1
        json.dump(durum, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=4)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        os.environ["SESSIZ_TEST"] = "1"
        B, *_ = hazirla()
        os.makedirs("out", exist_ok=True)
        print("süre", round(B.DUR / 60, 1), "dk", [(p["tip"], round(p["bas"])) for p in B.plan])
        for t in map(float, sys.argv[2:]):
            B.frame(t).convert("RGB").save(f"out/ku_{t:06.1f}.jpg", quality=85)
    else:
        main()
