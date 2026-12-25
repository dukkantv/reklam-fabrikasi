# Gizli Tarih kısa video, "tablo" biçimi (24 Ara 2026): her sahne çizilmiş bir tablo, ilk karede bir insan yüzü, 2-3 sn'de bir plan değişimi.
# Neden: izlenen rakip kısalarda dakikada 15-45 görüntü değişiyor, bizde 1-7 idi (siluet + yazı). Yazı, saat ve ses düzeni aynı kalır.
# Sahnede "cizim" (İngilizce tarif) yoksa eski biçim (render.py) kullanılır. render.Video ile aynı arayüz: toplam, an, asama_bas, vurgu_bas, sahneler, render()
import hashlib, math, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, FPS = 1080, 1920, 30; KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(KOK, "yeni_format", "fontlar", "InterDisplay-Black.otf"); F2 = os.path.join(KOK, "yeni_format", "fontlar", "InterDisplay-ExtraBold.otf")
SARI, BEYAZ, KIRMIZI = (255, 212, 0), (255, 255, 255), (200, 24, 34)
STIL = ("detailed historical oil painting, dramatic chiaroscuro light, rich deep colors, museum quality, authentic Ottoman era costume and architecture, one clear main subject centered in the frame, "
        "face in the upper half, dark simple lower part, no modern objects, no electric light, absolutely no text, no letters, no writing, no signs, no watermark, no blood")
ust = lambda s: s.replace("i", "İ").replace("ı", "I").upper()
eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 3


KARE = os.path.join(KOK, "cikti", "kare")      # çizilen kareler burada birikir (iş akışında önbelleğe alınır): aynı tarif ikinci kez kota yemez


def donem(c):
    """25 Ara 2026: tarifte başlık yazmıyorsa çizim servisi Osmanlı paşasına 19. yüzyıl üniforması, padişaha taç giydiriyordu (Kara Mustafa denemesi)."""
    if re.search(r"turban|fez|\bcaps?\b|nineteenth|19th|hood|queen|woman|girl|mother|headdress", c, re.I) or not re.search(r"ottoman|sultan|pasha|vizier|janissar", c, re.I): return ""
    return " Ottoman men wear large round wrapped turbans and long kaftans; no crowns, no shakos, no European military uniforms."


def cizimler(b, klasor=KARE, yedek=True):
    """her sahne için kare tablo (1024x1024). Döner: {sahne no: dosya}; aynı "cizim" ikinci kez istenirse tek dosya. Önce Cloudflare, olmazsa (yedek) Horde/yerel"""
    os.makedirs(klasor, exist_ok=True)
    sys.path.insert(0, KOK); import belgesel; out, son = {}, None; belgesel.CIZIM_KAPALI["pollinations"] = belgesel.CIZIM_KAPALI["gemini"] = True
    for i, s in enumerate(b["sahneler"]):
        c = s.get("cizim")
        if not c: out[i] = son; continue
        a = hashlib.md5(c.encode()).hexdigest()[:12]; y = os.path.join(klasor, f"tablo_{a}.jpg"); k = y + ".kare.jpg"
        if not os.path.exists(k):
            t = f"{c}.{donem(c)} {STIL}"; ok = belgesel.resim_cf(t, y, int(a[:6], 16) % 90000) or belgesel.resim_cf(t, y, int(a[6:], 16) % 90000)
            if not ok and yedek:
                import cizim_servis as cs
                for f in (cs.resim_horde, cs.resim_yerel):
                    if f(t, y, int(a[:6], 16) % 90000): os.replace(y, k); break
        out[i] = son = k if os.path.exists(k) else son
        print(f"tablo {i}: {'tamam' if os.path.exists(k) else 'YOK'}", flush=True)
    if sum(1 for v in set(out.values()) if v) < 5: return None      # yeterli tablo yoksa eski biçime dön
    ilk = next(v for v in out.values() if v); return {i: v or ilk for i, v in out.items()}


def _yazi(m, boy, renk, en=960, f=F, kontur=None):
    """tek satır, *vurgulu* parçalar sarı → (BGR önçarpımlı, alfa)"""
    p = m.split("*"); P = [(x, SARI if j % 2 else renk) for j, x in enumerate(p) if x]; ft = ImageFont.truetype(f, boy); g = sum(ft.getlength(x) for x, _ in P)
    if g > en: boy = int(boy * en / g); ft = ImageFont.truetype(f, boy); g = sum(ft.getlength(x) for x, _ in P)
    k = kontur or max(6, boy // 11); pad = 40; w, h = int(g) + 2 * pad, int(boy * 1.30) + 2 * pad; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); x = pad
    for t, r in P: d.text((x, pad), t, font=ft, fill=r + (255,), stroke_width=k, stroke_fill=(6, 4, 8, 255)); x += ft.getlength(t)
    go = Image.new("RGBA", (w, h)); go.paste((0, 0, 0, 215), (0, 6), im.getchannel("A")); go = Image.alpha_composite(go.filter(ImageFilter.GaussianBlur(12)), im); a = np.asarray(go).astype(np.uint16); al = a[..., 3:]
    return ((a[..., 2::-1] * al) // 255).astype(np.uint8), al[..., 0].astype(np.uint8), boy


def bas_(im, y_, cx, y, a=1.0, sol=None):
    r, al, _ = y_; h, w = al.shape; x = int(sol if sol is not None else cx - w / 2); y = int(y); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= .01: return
    r, al = r[y0 - y:y1 - y, x0 - x:x1 - x], al[y0 - y:y1 - y, x0 - x:x1 - x]
    if a < 1: r, al = cv2.convertScaleAbs(r, alpha=a), cv2.convertScaleAbs(al, alpha=a)
    q = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = cv2.add(cv2.multiply(q, cv2.cvtColor(255 - al, cv2.COLOR_GRAY2BGR), scale=1 / 255), r)


class Video:
    def __init__(s, bolum, zaman, resim):
        s.b, s.z, s.efekt = bolum, zaman, bolum.get("efekt", "normal"); s.sahneler = []; t = 0.
        for i, x in enumerate(bolum["sahneler"]): ad = f"{i:02d}_{x['tip']}"; z = zaman[ad]; s.sahneler.append(dict(x, ad=ad, bas=t, sure=z["sure"], gorun=z["gorun"], no=i)); t += z["sure"]
        s.toplam, s.an = t, zaman["an"]; A = [x for x in s.sahneler if x["tip"] == "asama"]; s.asama_bas = [x["bas"] for x in A] + [t]; v = [x for x in s.sahneler if x["tip"] in ("vurgu", "liste")]; s.vurgu_bas = v[0]["bas"] if v else t; s.resim = {}
        for i, y in resim.items():
            if y in s.resim: continue
            im = cv2.imread(y); k = H / im.shape[0]; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.55, cv2.GaussianBlur(im, (0, 0), 2.4), -.55, 0); s.resim[y] = cv2.convertScaleAbs(im, alpha=1.10, beta=5)
        s.yol = resim; s.yuz = {y: s._yuz(im) for y, im in s.resim.items()}
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None]; m = 1 - .80 * np.clip((g - .50) / .30, 0, 1) ** 1.15 - .45 * np.clip((.17 - g) / .17, 0, 1); x = np.linspace(-1, 1, W, dtype=np.float32)[None]; m = m * (1 - .16 * x ** 2); s.perde = cv2.cvtColor((255 * m).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        rg = np.random.default_rng(4); s.toz = [(rg.uniform(0, W), rg.uniform(0, H), rg.uniform(12, 46), rg.uniform(1.4, 3.6), rg.uniform(0, 6.3)) for _ in range(54)]; s.gren = [cv2.resize(rg.integers(0, 9, (H // 2, W // 2), np.uint8), (W, H))[..., None].repeat(3, 2) for _ in range(4)]; s.planlar(); s.yazilar()
    @staticmethod
    def _yuz(im):
        """en büyük yüzün (merkez x, merkez y, boy) oranları; yoksa None. Model: OpenCV YuNet (MIT), yeni_format/model/yuz.onnx"""
        try:
            k = cv2.resize(im, (640, round(640 * im.shape[0] / im.shape[1]))); h, w = k.shape[:2]; _, L = cv2.FaceDetectorYN.create(os.path.join(KOK, "yeni_format", "model", "yuz.onnx"), "", (w, h), .72).detect(k)
            if L is not None: r = max(L, key=lambda r: r[2] * r[3]); return (float(r[0] + r[2] / 2) / w, float(r[1] + r[3] / 2) / h, float(r[3]) / h)
        except Exception as e: print("yüz aranamadı:", str(e)[:80])
        return None
    def planlar(s):
        """[(bas, bit, dosya, z0, z1, (x0,y0), (x1,y1), ekran y, sahne başı mı)] — 2-3 sn'de bir geniş/yakın değişir; yüz varsa yakın plan yüze girer"""
        s.plan = []
        for x in s.sahneler:
            y = s.yol[x["no"]]; f = s.yuz[y]; n = max(1, round(x["sure"] / 2.35)); d = x["sure"] / n; yon = 1 if x["no"] % 2 else -1; ox = f[0] if f else .5; yz = min(1.75, max(1.16, .34 / f[2])) if f else 1.40
            for j in range(n):
                a = x["bas"] + j * d; k = (j + (x["tip"] == "kanca")) % 3
                if k == 0: p = (1.02, 1.11, (ox - .07 * yon, .5), (ox + .07 * yon, .5), .46)      # geniş, yana kayar
                elif k == 1: p = (yz, yz * 1.09, (ox, f[1] if f else .40), (ox, f[1] if f else .42), .33 if f else .42)      # yüze yakın
                else: p = (1.24, 1.13, (ox + .10 * yon, f[1] + .08 if f else .46), (ox - .05 * yon, f[1] + .10 if f else .50), .42)
                s.plan.append((a, a + d, y, *p, j == 0))
    def yazilar(s):
        s.L = {}
        for x in s.sahneler:
            kan = x["tip"] in ("kanca",); boy = 104 if kan else 84 if x["tip"] in ("vurgu", "son") else 80; L = [_yazi(m if not kan else m, boy, BEYAZ) for m in x["satir"]]; adim = [int(q[2] * 1.17) for q in L]; top = sum(adim); y = 1500 - top; Y = []
            for q in adim: Y.append(y - 40); y += q
            et = x.get("baslik") if x["tip"] != "kanca" else None; s.L[x["no"]] = (L, Y, _yazi(ust(et), 46, BEYAZ, f=F2, kontur=1) if et else None, 1500 - top)
        s.marka = _yazi("GİZLİ TARİH DOSYASI", 34, (232, 214, 170), f=F2, kontur=4)
    def kare(s, T):
        x = next((q for q in reversed(s.sahneler) if q["bas"] <= T + 1e-6), s.sahneler[0]); p = next((q for q in reversed(s.plan) if q[0] <= T + 1e-6), s.plan[0]); a, b, y, z0, z1, f0, f1, ey, ilk = p; u = min(1, (T - a) / max(.01, b - a)); e = u * u * (3 - 2 * u) * .35 + u * .65; im = s.resim[y]; h, w = im.shape[:2]
        z = z0 + (z1 - z0) * e; dt_ = T - a
        if dt_ < .20 and a > 0: z *= 1 + (.10 if ilk else .05) * (1 - eo(dt_ / .20))
        fx, fy = (f0[0] + (f1[0] - f0[0]) * e) * w, (f0[1] + (f1[1] - f0[1]) * e) * h; tx, ty = W / 2 - fx * z, H * ey - fy * z; tx = min(0, max(W - w * z, tx)); ty = min(0, max(H - h * z, ty)); k = cv2.warpAffine(im, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k = cv2.multiply(k, s.perde, scale=1 / 255 * (1 + .025 * math.sin(T * 7.3) + .018 * math.sin(T * 12.1 + 1)))      # mum ışığı gibi hafif titreşim
        o = s.gren[int(T * 12) % 4].copy()
        for X, Y, v, r, q in s.toz: yy = (Y - v * T) % (H + 40) - 20; c = int(40 + 80 * abs(math.sin(T * 1.1 + q))); cv2.circle(o, (int(X + 16 * math.sin(T * .8 + q)), int(yy)), max(1, int(r)), (c * .55, c * .85, c), -1, cv2.LINE_AA)
        k = cv2.add(k, o)
        if a > 0 and dt_ < .16: g = (1 - dt_ / .16) * (.42 if ilk else .16); k = cv2.addWeighted(k, 1 - g, np.full_like(k, (190, 225, 245)), g, 0)
        t = T - x["bas"]; L, Y, et, y0 = s.L[x["no"]]; bas_(k, s.marka, W / 2, 128, .85)
        G = x["gorun"] + [x["gorun"][-1]] * 4
        if x["tip"] == "kanca": G = [0, 0] + G[1:]      # ilk karede iki satır hazır
        for m, y_, gor in zip(L, Y, G):
            q = (t - gor) / .16 if gor or T > .2 else 1
            if q > 0: bas_(k, m, W / 2, y_ + 26 * (1 - eo(q)), min(1, q * 1.6))
        if et: g = et[1].shape[1] - 80 + 56; q = eo(t / .18); xx, yy = int(W / 2 - g / 2), int(y0 - 112); cv2.rectangle(k, (xx, yy), (int(xx + g * q), yy + 74), (34, 24, 200), -1); bas_(k, et, W / 2, yy - 40 + 74 / 2 - et[2] * .62, q)
        n = len(s.sahneler); cv2.rectangle(k, (0, H - 12), (int(W * T / s.toplam), H), (0, 212, 255), -1); return k
    def render(s, klasor):
        y = os.path.join(klasor, "tablo.mp4"); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6.2M", "-bufsize", "12M", "-pix_fmt", "yuv420p", y], stdin=subprocess.PIPE)
        for f in range(int(round(s.toplam * FPS))): p.stdin.write(s.kare(f / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; return [y]
    def kapak(s, y):
        """Shorts kapağı: ilk tablo + kanca yazısı"""
        x = s.sahneler[0]; cv2.imwrite(y, s.kare(min(x["sure"] - .1, x["gorun"][-1] + .5)), [1, 91]); return y


def dene(b, zaman, resimler, klasor, anlar):
    v = Video(b, zaman, resimler)
    for t in anlar: cv2.imwrite(os.path.join(klasor, f"t_{t:05.1f}.jpg"), v.kare(t), [1, 88])
    return v
