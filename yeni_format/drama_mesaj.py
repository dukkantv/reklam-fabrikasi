# Drama Bite: "Mesajlaşma hikâyesi" formatı (26 Kas 2026). Hikâyeler mesaj_hikayeleri.json, sırayla.
# 1 Ara 2026: Drama Bite'ın ana formatı (her gün); mesajlar iki farklı sesle okunur.
# — WhatsApp benzeri sohbet akışıyla duygusal hikaye.
# 24 Ara 2026: açılış artık siyah ekran değil; ilk karede hikâyenin kişisi (çizim) + okunan kanca + gelen mesaj bildirimi var.
#   Hikâyedeki isteğe bağlı alanlar (tarifler İngilizce; depodaki hazır resmin yolu da yazılabilir):
#   "cizim": açılış çizimi · "cizim_son": kapanış çizimi (yoksa açılıştaki) · "fotolar": {"3": tarif} → 3. mesaj fotoğraflı gelir
#   "ara": {"10": "3 GÜN SONRA"} → 10. mesajdan önce tarih rozeti · "devam": kapanışın altındaki satır (ör. "3. bölüm sırada")
#   "avatar": false → yabancı numara, resimsiz görünür. Çizim gelmezse sohbet ekranı aydınlık açılır, video yine çıkar.
import sys
import numpy as np
from PIL import Image, ImageDraw
from kit import *

GOLD = (222, 184, 92)
CHAT_BG = (11, 20, 26)
OUT_B = (0, 92, 75)
IN_B = (32, 44, 51)
TXT = (233, 237, 239)
SUB = (134, 150, 160)
BLUE = (83, 189, 235)

import json, os
BURA = os.path.dirname(os.path.abspath(__file__))
HIKAYELER = json.load(open(os.path.join(BURA, "mesaj_hikayeleri.json"), encoding="utf-8"))
DURUM_YOL = os.path.join(BURA, "durum.json")
DURUM = json.load(open(DURUM_YOL, encoding="utf-8")) if os.path.exists(DURUM_YOL) else {}
_sec = os.environ.get("HIKAYE_NO", "").strip()
IDX = (int(_sec) - 1) if _sec.isdigit() else DURUM.get("mesaj", 0)
STOK_BITTI = IDX >= len(HIKAYELER)
HK = HIKAYELER[IDX % len(HIKAYELER)]
CONTACT = HK["kisi"]
# (kim, metin, ekstra bekleme)  kim: "ben" / "o"
MSGS = [(m[0], m[1], m[2] if len(m) > 2 else 0) for m in HK["mesajlar"]]
FOTO_G, FOTO_Y = 720, 540        # sohbetteki fotoğrafın boyu

# ---------- seslendirme (1 Ara 2026) ----------
# Sessiz sohbet videoları YouTube'un "özgün olmayan içerik" riskine giriyordu ve rakiplerin hepsi iki sesli.
# Her mesaj, yazanın sesiyle okunur (edge-tts, ücretsiz). Kadın/erkek kişiden tahmin edilir; hikâyede
# "ben_ses"/"o_ses" ("kadin"/"erkek") ile elle de verilebilir. Mesaja 4. eleman olarak okunuş yazılabilir
# (ör. ["o", "tmm", 0, "tamam"]). Ses üretilemezse video eskisi gibi sessiz anlatımla çıkar.
import re, subprocess, wave as _wave
KADIN = ("anne", "abla", "teyze", "hala", "nene", "nine", "babaanne", "anneanne", "kızım", "kızı", "eşim",
         "karım", "hanım", "öğretmenim", "ayşe", "fatma", "zeynep", "elif", "emine")
YASLI = ("baba", "dede", "bey", "amca", "dayı", "teyze", "nene", "nine", "anneanne", "babaanne", "hoca")


def _cins(kim):
    k = kim.lower()
    return "kadin" if any(x in k for x in KADIN) else "erkek"


O_CINS = HK.get("o_ses") or _cins(CONTACT)
BEN_CINS = HK.get("ben_ses") or "erkek"
O_YASLI = any(x in CONTACT.lower() for x in YASLI)


def _ses_ayar(kim):
    cins = O_CINS if kim == "o" else BEN_CINS
    ses = "tr-TR-EmelNeural" if cins == "kadin" else "tr-TR-AhmetNeural"
    if kim == "o":
        hiz, ton = ("-3%", "-8Hz") if O_YASLI else ("+4%", "-2Hz")
    else:
        hiz, ton = "+10%", "+6Hz"
    if O_CINS == BEN_CINS and kim == "ben":
        ton = "+14Hz"   # aynı cinsiyette iki karakter: ben daha genç/ince
    return ses, hiz, ton


def _oku(metin, kim, no):
    temiz = re.sub(r"[^\w\sçğıöşüÇĞİÖŞÜ.,!?'’-]", " ", metin).strip()
    if not re.search(r"\w", temiz):
        return None
    ses, hiz, ton = _ses_ayar(kim)
    os.makedirs("out", exist_ok=True)
    mp3, wv = f"out/_ses{no}.mp3", f"out/_ses{no}.wav"
    try:
        subprocess.run(["edge-tts", "--voice", ses, f"--rate={hiz}", f"--pitch={ton}", "--text", temiz,   # "=" şart: -8Hz gibi eksi değer bayrak sanılıyordu
                        "--write-media", mp3], check=True, capture_output=True, timeout=60)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "44100",
                        "-af", "silenceremove=start_periods=1:start_silence=0.09:start_threshold=-52dB"   # baştaki T/K sesi kesilmesin diye pay
                               ":stop_periods=-1:stop_duration=0.2:stop_silence=0.2:stop_threshold=-46dB,areverse,"   # cümle arası boşluk en çok 0,4 sn
                               "silenceremove=start_periods=1:start_silence=0.12:start_threshold=-52dB,areverse", wv], check=True)
        with _wave.open(wv) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a / (np.abs(a).max() + 1e-6)
    except Exception as e:
        print("Ses üretilemedi:", metin[:40], str(e)[:120])
        return None


SESLI = os.environ.get("DRAMA_SES", "1") != "0" and not (len(sys.argv) > 1 and sys.argv[1] in ("kare", "ciz"))
SESLER = [(_oku(m[3] if len(m) > 3 else m[1], m[0], i) if SESLI else None) for i, m in enumerate(HK["mesajlar"])]
KANCA_SES = [_oku(x, "ben", f"k{i}") if SESLI else None for i, x in enumerate(HK["kanca"])]      # kanca ve son söz de okunur
SON_SES = [_oku(x, "ben", f"s{i}") if SESLI else None for i, x in enumerate(HK["son"])]
_sn = lambda a, metin: len(a) / 44100 if a is not None else .55 + len(metin) / 17
KANCA2 = .10 + _sn(KANCA_SES[0], HK["kanca"][0]) + .10          # kancanın ikinci cümlesi bu anda gelir
HOOK = max(2.8, KANCA2 + _sn(KANCA_SES[1], HK["kanca"][1]) + .30)   # bu anda sohbet alttan yükselir
SES_SURE = [len(x) / 44100 if x is not None else 0 for x in SESLER]
print("Seslendirilen mesaj:", sum(1 for x in SESLER if x is not None), "/", len(SESLER))
F_MSG = font("reg", 54)
F_TIME = font("reg", 28)
MAXW = 740
TOP, BOTTOM = 250, 1760

# ---------- çizimler (24 Ara 2026) ----------
STIL = ("warm cinematic 3D animated film still, soft volumetric light, expressive faces, gentle emotion, modern Turkey, one clear main subject, "
        "front view, the main face large, centered and in the upper half of the frame, simple darker lower part, absolutely no text, no letters, no writing, no signs, no watermark")
STIL_FOTO = "warm cinematic 3D animated film still, soft natural light, modern Turkey, one clear main subject centered, no people unless described, absolutely no text, no letters, no writing, no watermark"
KOK = os.path.dirname(BURA)


def ciz(tarif, stil=STIL):
    """tarif → kare çizim dosyası ya da None. Cloudflare'in ücretsiz günlük hakkı; olmazsa video çizimsiz çıkar."""
    if not tarif:
        return None
    hazir = os.path.join(KOK, tarif)
    if os.path.isfile(hazir):
        return hazir
    if os.environ.get("CIZIM_YEDEK"):      # yalnız deneme: internetsiz ortamda yer tutucu resim
        return os.environ["CIZIM_YEDEK"]
    import hashlib
    a = hashlib.md5((tarif + stil + "3b").encode()).hexdigest()[:12]
    KARE = os.path.join(KOK, "cikti", "kare"); os.makedirs(KARE, exist_ok=True)      # iş akışında önbelleğe alınır: aynı tarif ikinci kez kota yemez
    y = os.path.join(KARE, f"ciz_{a}.jpg"); k = y + ".kare.jpg"
    if not os.path.exists(k):
        try:
            sys.path.insert(0, KOK)
            import belgesel
            for t in (int(a[:6], 16) % 90000, int(a[6:], 16) % 90000):
                if belgesel.resim_cf(f"3D animated family film still, stylized cartoon character: {tarif}. {stil}", y, t):
                    break
        except Exception as e:
            print("çizim yapılamadı:", str(e)[:120])
    print("çizim:", "tamam" if os.path.exists(k) else "YOK", "·", tarif[:60], flush=True)
    return k if os.path.exists(k) else None


class Cizim:
    """Ekranı dolduran çizim: yumuşak yakınlaşma + yüze yakın plan."""
    def __init__(self, yol):
        import cv2
        im = cv2.imread(yol); k = H / im.shape[0]
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)
        im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 2.4), -.45, 0)
        self.cv2 = cv2; self.yuz, self.guven = self.yuz_bul(im); self.im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        g = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        m = 1 - .82 * np.clip((g - .46) / .24, 0, 1) - .40 * np.clip((.13 - g) / .13, 0, 1)      # yazı için alt taraf koyu
        self.perde = cv2.cvtColor((255 * np.repeat(m, W, 1)).astype(np.uint8), cv2.COLOR_GRAY2RGB)

    def yuz_bul(self, im):
        """en belirgin yüz: ((merkez x, merkez y, boy) oranları, güven). OpenCV YuNet (MIT), yeni_format/model/yuz.onnx"""
        try:
            cv2 = self.cv2; k = cv2.resize(im, (640, round(640 * im.shape[0] / im.shape[1]))); h, w = k.shape[:2]
            _, L = cv2.FaceDetectorYN.create(os.path.join(BURA, "model", "yuz.onnx"), "", (w, h), .72).detect(k)
            if L is not None:
                r = max(L, key=lambda r: r[2] * r[3] * r[14] ** 2)
                return (float(r[0] + r[2] / 2) / w, float(r[1] + r[3] / 2) / h, float(r[3]) / h), float(r[14])
        except Exception as e:
            print("yüz aranamadı:", str(e)[:80])
        return None, 0.

    def kare(self, z, x, y, ey, perde=True):
        h, w = self.im.shape[:2]
        tx = min(0, max(W - z * w, W / 2 - z * x * w)); ty = min(0, max(H - z * h, ey - z * y * h))
        r = self.cv2.warpAffine(self.im, np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=self.cv2.INTER_LINEAR)
        return Image.fromarray(self.cv2.multiply(r, self.perde, scale=1 / 255) if perde else r).convert("RGBA")

    def genis(self, u, ey=590):
        x, y, _ = self.yuz or (.5, .4, 0)
        return self.kare(1.0 + .07 * u, x, y, ey)

    def yakin(self, u):
        if not self.yuz:
            return self.kare(1.24 + .06 * u, .5, .42, 720)
        x, y, b = self.yuz
        return self.kare(min(1.7, max(1.13, .27 / b)) * (1 + .05 * u), x, y, 570)

    def avatar(self, boy=90):
        """kişinin yüzünden yuvarlak profil resmi (yüz yoksa None)"""
        if not self.yuz or self.guven < .86:
            return None
        h, w = self.im.shape[:2]; x, y, b = self.yuz; r = max(40, int(b * h * .85)); cx, cy = int(x * w), int(y * h - b * h * .05)
        x0, y0 = max(0, min(w - 2 * r, cx - r)), max(0, min(h - 2 * r, cy - r))
        im = Image.fromarray(self.im[y0:y0 + 2 * r, x0:x0 + 2 * r]).resize((boy * 3, boy * 3), Image.LANCZOS)
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, boy * 3 - 1, boy * 3 - 1), fill=255)
        im.putalpha(m)
        return im.resize((boy, boy), Image.LANCZOS)


def _cizim(tarif):
    y = ciz(tarif)
    try:
        return Cizim(y) if y else None
    except Exception as e:
        print("çizim açılamadı:", str(e)[:120])
        return None


def _foto(tarif):
    """sohbet balonuna giren, köşeleri yuvarlak fotoğraf"""
    y = ciz(tarif, STIL_FOTO)
    if not y:
        return None
    im = Image.open(y).convert("RGB"); k = max(FOTO_G / im.width, FOTO_Y / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y_ = (im.width - FOTO_G) // 2, (im.height - FOTO_Y) // 2
    im = im.crop((x, y_, x + FOTO_G, y_ + FOTO_Y)).convert("RGBA")
    m = Image.new("L", (FOTO_G, FOTO_Y), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, FOTO_G - 1, FOTO_Y - 1), radius=22, fill=255); im.putalpha(m)
    return im


# hikâyede "cizim" yazılmamışsa ilk karede yine bir yüz olsun: sohbetteki kişiden (yabancı numaraysa anlatandan) hazır tarif
KISI_TARIF = [("anneanne|babaanne|nine|nene", "an elderly Turkish grandmother with a white headscarf"), ("dede", "an elderly Turkish grandfather with a white beard and a flat cap"),
              ("öğretmen|hoca", "a kind Turkish teacher in her fifties with glasses"), ("anne", "a Turkish mother in her fifties with a flowered headscarf"), ("baba", "a Turkish father in his fifties with a grey moustache"),
              ("teyze|hala|yenge|hanım", "an elderly Turkish woman with a white headscarf"), ("amca|dayı|usta|bey|şoför|abi|ağabey", "a Turkish man in his fifties with a moustache"),
              ("abla|kızım|eşim|gelin", "a Turkish woman in her thirties with long dark hair"), ("oğlum|kardeşim|kanka", "a young Turkish man with short dark hair")]
if not HK.get("cizim"):
    _t = next((t for d_, t in KISI_TARIF if re.search(d_, CONTACT.lower())), None)
    if not _t:
        HK["avatar"] = False; _t = "a young Turkish woman with long dark hair" if BEN_CINS == "kadin" else "a young Turkish man with short dark hair and a light beard"
    HK["cizim"] = f"close portrait of {_t} holding a phone, very emotional eyes looking at the viewer, warm cozy home interior at evening"
ACILIS = _cizim(HK.get("cizim"))
KAPANIS = (_cizim(HK.get("cizim_son")) if HK.get("cizim_son") else None) or ACILIS
FOTO = {int(k) - 1: f for k, f in ((k, _foto(v)) for k, v in HK.get("fotolar", {}).items()) if f is not None and 1 <= int(k) <= len(MSGS)}   # 29 Ara 2026: "0" numaralı fotoğraf videoyu durduruyordu
AVATAR = next((a for a in (c.avatar() for c in (ACILIS, KAPANIS) if c) if a is not None), None) if HK.get("avatar", True) else None
ARA = {int(k) - 1: v for k, v in HK.get("ara", {}).items()}

# ---------- zamanlama ----------
timeline = []  # (görünme zamanı, msg idx, yazıyor_başlangıcı veya None)
t = HOOK + 0.2
for i, (who, txt, extra) in enumerate(MSGS):
    if who == "o":
        typing = min(1.5, .45 + len(txt) / 70) + extra * .55 if i else 0     # 24 Ara 2026: ölü bekleme kısaldı; ilk mesaj sohbetle birlikte gelir
        timeline.append((t + typing, i, t if i else None))
        t += typing
    else:
        t += (.30 + extra * .35) if i else 0
        timeline.append((t, i, None))
    t += max(.55 + len(txt) / 26, SES_SURE[i] + .30) + (.6 if i in FOTO else 0)  # okuma süresi; ses varsa ses bitmeden sıradaki gelmez
END_CHAT = t + 1.1
SON2 = .35 + _sn(SON_SES[0], HK["son"][0]) + .25                  # kapanışın ikinci cümlesi
CAGRI = max(2.4, SON2 + _sn(SON_SES[1], HK["son"][1]) + .15)      # soru düğmesi
DUR = END_CHAT + CAGRI + 2.1


# ---------- balon ölçüleri ----------
def bubble_lines(txt):
    return wrap(txt, F_MSG, MAXW)


LAYOUT = []
y = TOP + 40
prev = None
for i, (who, txt, _) in enumerate(MSGS):
    lines = wrap(txt, F_MSG, FOTO_G - 40) if i in FOTO else bubble_lines(txt)
    tw = max(F_MSG.getlength(l) for l in lines)
    bw = max(tw + 60, 0) + 120  # saat için yer
    bh = 32 + len(lines) * 66 + 26
    if i in FOTO:
        bw = FOTO_G + 36; bh += FOTO_Y + 4 + (40 if F_MSG.getlength(lines[-1]) > FOTO_G - 170 else 0)   # saat son satıra binmesin
    gap = 10 if prev == who else 26
    if i in ARA:
        gap = 110
    y += gap
    LAYOUT.append((y, bw, bh, lines))
    y += bh
    prev = who


def msg_time(i):
    # 15 Ara 2026: hikâyede "saatler" listesi varsa (her mesaj için bir saat) o kullanılır (arada zaman geçen hikâyeler)
    if len(HK.get("saatler", [])) == len(MSGS):
        return HK["saatler"][i]
    hh, mm = map(int, HK.get("saat", "23:14").split(":"))
    mm += i // 3
    return f"{(hh + mm // 60) % 24:02d}:{mm % 60:02d}"


def draw_bubble(img, d, i, ytop, alpha, scale=1.0):
    who = MSGS[i][0]
    _, bw, bh, lines = LAYOUT[i]
    if who == "ben":
        x1 = W - 36; x0 = x1 - bw
        col = OUT_B
    else:
        x0 = 36; x1 = x0 + bw
        col = IN_B
    a = int(255 * alpha)
    if scale != 1.0:
        cx = x1 if who == "ben" else x0
        x0 = cx + (x0 - cx) * scale; x1 = cx + (x1 - cx) * scale
        bh2 = bh * scale
    else:
        bh2 = bh
    d.rounded_rectangle((x0, ytop, x1, ytop + bh2), radius=28, fill=col + (a,))
    # kuyruk
    if who == "ben":
        d.polygon([(x1 - 30, ytop), (x1 + 18, ytop), (x1 - 4, ytop + 26)], fill=col + (a,))
    else:
        d.polygon([(x0 + 30, ytop), (x0 - 18, ytop), (x0 + 4, ytop + 26)], fill=col + (a,))
    if scale < 0.85:
        return
    ust_ = 0
    if i in FOTO:
        ust_ = FOTO_Y + 4
        img.paste(FOTO[i], (int(x0 + 18), int(ytop + 18)), FOTO[i])
    for k, ln in enumerate(lines):
        d.text((x0 + 30, ytop + ust_ + 30 + k * 66), ln, font=F_MSG, fill=TXT + (a,), anchor="lt")
    tx = x1 - 26
    if who == "ben":
        # çift tik (mavi = okundu)
        d.line((tx - 30, ytop + bh - 30, tx - 22, ytop + bh - 22, tx - 8, ytop + bh - 40), fill=BLUE + (a,), width=4)
        d.line((tx - 18, ytop + bh - 26, tx - 14, ytop + bh - 22, tx, ytop + bh - 40), fill=BLUE + (a,), width=4)
        tx -= 42
    d.text((tx, ytop + bh - 30), msg_time(i), font=F_TIME, fill=(SUB if who == "o" else (170, 210, 200)) + (a,), anchor="rm")


def draw_typing(d, ytop, t):
    x0 = 36
    d.rounded_rectangle((x0, ytop, x0 + 160, ytop + 84), radius=28, fill=IN_B + (255,))
    d.polygon([(x0 + 30, ytop), (x0 - 18, ytop), (x0 + 4, ytop + 26)], fill=IN_B + (255,))
    for k in range(3):
        ph = (t * 6 - k * 0.9)
        off = max(0, np.sin(ph)) * 10
        c = 150 + int(80 * max(0, np.sin(ph)))
        d.ellipse((x0 + 38 + k * 34 - 10, ytop + 42 - 10 - off, x0 + 38 + k * 34 + 10, ytop + 42 + 10 - off), fill=(c, c, c, 255))


# arka plan deseni (WhatsApp duvar kağıdı hissi)
_bg = Image.new("RGBA", (W, H), CHAT_BG + (255,))
_d = ImageDraw.Draw(_bg)
rng = np.random.default_rng(4)
for _ in range(260):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.uniform(6, 16)
    kind = rng.integers(0, 3)
    c = (22, 33, 40, 255)
    if kind == 0:
        _d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=3)
    elif kind == 1:
        _d.rounded_rectangle((x - r, y - r * 0.7, x + r, y + r * 0.7), radius=4, outline=c, width=3)
    else:
        _d.line((x - r, y, x + r, y), fill=c, width=3); _d.line((x, y - r, x, y + r), fill=c, width=3)


def avatar(img, d, x, y):
    if AVATAR is not None:
        img.paste(AVATAR, (int(x), int(y)), AVATAR)
        return
    d.ellipse((x, y, x + 90, y + 90), fill=(96, 125, 139, 255))
    d.ellipse((x + 28, y + 14, x + 62, y + 48), fill=(207, 216, 220, 255))
    d.chord((x + 12, y + 48, x + 78, y + 108), 180, 360, fill=(207, 216, 220, 255))


# ---------- açılış ve kapanış ----------
_blok = {}


def blok(satirlar, boy, renk):
    """kalın, siyah konturlu yazı bloğu (bir kez çizilir)"""
    a = (tuple(satirlar), boy, renk)
    if a not in _blok:
        f = font("black", boy); g = int(max(f.getlength(s) for s in satirlar)) + 80; h = int(boy * 1.16 * len(satirlar)) + 70
        im = Image.new("RGBA", (g, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, s in enumerate(satirlar):
            d.text((g / 2, 35 + boy * 1.16 * (i + .5)), s, font=f, fill=renk + (255,), anchor="mm", stroke_width=max(6, boy // 11), stroke_fill=(5, 4, 8, 255))
        golge = Image.new("RGBA", im.size, (0, 0, 0, 0)); golge.paste((0, 0, 0, 210), (0, 6), im.getchannel("A"))
        _blok[a] = Image.alpha_composite(golge.filter(ImageFilter.GaussianBlur(12)), im)
    return _blok[a]


def koy(img, b, cx, y, olcek=1.0, alfa=1.0):
    if olcek != 1.0:
        b = b.resize((max(1, round(b.width * olcek)), max(1, round(b.height * olcek))), Image.BICUBIC)
    if alfa < 1:
        b = b.copy(); b.putalpha(b.getchannel("A").point(lambda v: int(v * alfa)))
    img.paste(b, (round(cx - b.width / 2), round(y)), b) if img.mode == "RGB" else img.alpha_composite(b, (max(0, round(cx - b.width / 2)), max(0, round(y))))


def sigdir(metin, boy, en=930, en_cok=3):
    while boy > 50 and (len(wrap(metin, font("black", boy), en)) > en_cok or max(font("black", boy).getlength(s) for s in wrap(metin, font("black", boy), en)) > en):
        boy -= 4
    return wrap(metin, font("black", boy), en), boy


def bildirim(img, k):
    """üstten inen gelen mesaj bildirimi"""
    if k <= 0:
        return
    o = next((m[1] for m in MSGS if m[0] == "o"), ""); y = -190 + 330 * back_out(k, 1.2)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((44, y, W - 44, y + 158), radius=44, fill=(24, 34, 41, 240)); avatar(L, d, 74, y + 34)
    f1, f2 = font("semi", 42), font("reg", 38); ad = CONTACT
    d.text((190, y + 54), ad, font=f1, fill=TXT + (255,), anchor="lm"); d.text((W - 84, y + 54), "şimdi", font=font("reg", 30), fill=SUB + (255,), anchor="rm")
    if f2.getlength(o) > 760:
        while f2.getlength(o + "…") > 760: o = o[:-1]
        o = o.rstrip(" ,.") + "…"
    d.text((190, y + 108), o, font=f2, fill=(198, 208, 213, 255), anchor="lm"); img.alpha_composite(L)


def acilis(img, t, kapak=False):
    """0..HOOK: çizim (iki plan) + kanca. Çizim yoksa aydınlık sohbet ekranının üstünde kanca."""
    if ACILIS:
        img = ACILIS.genis(clamp(t / KANCA2)) if t < KANCA2 else ACILIS.yakin(clamp((t - KANCA2) / max(.5, HOOK - KANCA2)))
    else:                                            # çizimsiz yedek: sıcak renkli zemin, bildirim ilk karede hazır
        if "zemin" not in _blok:
            g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a, b = np.float32([[[122, 52, 40]]]), np.float32([[[18, 30, 44]]])
            _blok["zemin"] = Image.fromarray(np.repeat(a * (1 - g) + b * g, W, 1).astype(np.uint8)).convert("RGBA")
        img = _blok["zemin"].copy(); kapak = kapak or t < .35
    L1, b1 = sigdir(HK["kanca"][0], 86); L2, b2 = sigdir(HK["kanca"][1], 90); A, B = blok(L1, b1, (255, 255, 255)), blok(L2, b2, (255, 205, 60))
    y = 1590 - A.height - B.height
    koy(img, A, 540, y)
    k = 1.0 if kapak and (ACILIS or t >= .35) else prog(t, KANCA2 - .05, .2)
    if k > 0:
        koy(img, B, 540, y + A.height - 40 + B.height * (1 - (1.18 - .18 * ease_out(k))) / 2, 1.18 - .18 * ease_out(k), clamp(k * 3))
    bildirim(img, 1.0 if kapak or not ACILIS else prog(t, .35, .35))
    return img


def kapanis(img, lt):
    a = ease_out(prog(lt, 0, .45))
    if KAPANIS:
        z = KAPANIS.genis(clamp(lt / (DUR - END_CHAT)), 540)
        if a < 1: z.putalpha(int(255 * a))
        img.alpha_composite(z)
    else:
        img.alpha_composite(Image.new("RGBA", (W, H), (5, 5, 6, int(248 * a))))
    L1, b1 = sigdir(HK["son"][0], 80); L2, b2 = sigdir(HK["son"][1], 86); A, B = blok(L1, b1, (255, 255, 255)), blok(L2, b2, (255, 205, 60))
    y = 1430 - A.height - B.height - (62 if font("bold", 52).getlength(HK["cagri"]) > 860 else 0)      # soru iki satırsa yazı yukarı kayar
    k = prog(lt, .3, .25)
    if k > 0: koy(img, A, 540, y, 1, k)
    k = prog(lt, SON2 - .05, .22)
    if k > 0: koy(img, B, 540, y + A.height - 40 + B.height * (1 - (1.18 - .18 * ease_out(k))) / 2, 1.18 - .18 * ease_out(k), clamp(k * 3))
    k = ease_out(prog(lt, CAGRI, .35))
    if k > 0:
        f = font("bold", 52); S = [HK["cagri"]] if f.getlength(HK["cagri"]) <= 860 else wrap(HK["cagri"], f, max(520, f.getlength(HK["cagri"]) * .62))[:2]
        while f.size > 40 and max(f.getlength(x) for x in S) > 880: f = font("bold", f.size - 2)
        g = max(f.getlength(x) for x in S) / 2 + 52; yk = 62 * (len(S) - 1); Lc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(Lc)
        dc.rounded_rectangle((540 - g, 1400 - yk, 540 + g, 1512), radius=56, fill=(255, 205, 60, 255)); [dc.text((540, 1456 - yk + 62 * q), x, font=f, fill=(24, 18, 10, 255), anchor="mm") for q, x in enumerate(S)]
        alt = HK.get("devam", ""); alt = (alt + "  ·  " if alt else "Drama Bite  ·  ") + "takip et"
        dc.text((540, 1562), alt, font=font("bold", 42), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(5, 4, 8, 255)); paste_alpha(img, Lc, k)
    return img


def header(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 210), fill=(31, 44, 51, 255))
    # geri ok
    d.line((60, 140, 36, 116, 60, 92), fill=TXT + (255,), width=6)
    avatar(img, d, 90, 70)
    d.text((210, 98), CONTACT, font=font("semi", 46), fill=TXT + (255,), anchor="lm")
    typing_now = any(ts is not None and ts <= t < ta for ta, i, ts in timeline)
    status = "yazıyor…" if typing_now else "çevrimiçi"
    d.text((210, 146), status, font=font("reg", 32), fill=((0, 200, 130) if typing_now else SUB) + (255,), anchor="lm")
    # sağ simgeler (kamera, telefon)
    d.rounded_rectangle((880, 100, 926, 136), radius=8, outline=TXT + (255,), width=5)
    d.polygon([(926, 112), (948, 100), (948, 136), (926, 124)], fill=TXT + (255,))
    for k in range(3):
        d.ellipse((1000, 98 + k * 18, 1010, 108 + k * 18), fill=TXT + (255,))


def input_bar(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, BOTTOM + 20, W, H), fill=CHAT_BG + (255,))
    d.rounded_rectangle((24, BOTTOM + 40, W - 150, BOTTOM + 136), radius=48, fill=(32, 44, 51, 255))
    d.text((110, BOTTOM + 88), "Mesaj", font=font("reg", 40), fill=SUB + (255,), anchor="lm")
    d.ellipse((W - 128, BOTTOM + 36, W - 24, BOTTOM + 140), fill=(0, 168, 132, 255))
    d.rounded_rectangle((W - 86, BOTTOM + 62, W - 66, BOTTOM + 100), radius=10, fill=(255, 255, 255, 255))
    d.arc((W - 98, BOTTOM + 74, W - 54, BOTTOM + 114), 0, 180, fill=(255, 255, 255, 255), width=4)


def frame(t):
    if t < HOOK:
        return acilis(None, t)
    img = _bg.copy()
    # içerik kaydırma: son görünen eleman alt sınırı geçmesin
    visible = [(ta, i, ts) for ta, i, ts in timeline if ta <= t]
    typing = [(ta, i, ts) for ta, i, ts in timeline if ts is not None and ts <= t < ta]
    bottom_needed = TOP
    if visible:
        i = visible[-1][1]
        bottom_needed = LAYOUT[i][0] + LAYOUT[i][2]
    if typing:
        i = typing[0][1]
        bottom_needed = LAYOUT[i][0] + 84
    target = max(0, bottom_needed - (BOTTOM - 30))
    # yumuşak kaydırma: hedefin geçmişini takip et
    def target_at(tt):
        v = [(ta, i, ts) for ta, i, ts in timeline if ta <= tt]
        ty = [(ta, i, ts) for ta, i, ts in timeline if ts is not None and ts <= tt < ta]
        bn = TOP
        if v:
            bn = LAYOUT[v[-1][1]][0] + LAYOUT[v[-1][1]][2]
        if ty:
            bn = LAYOUT[ty[0][1]][0] + 84
        return max(0, bn - (BOTTOM - 30))
    scroll = sum(target_at(t - k * 0.02) for k in range(10)) / 10
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # tarih rozeti
    d.rounded_rectangle((W / 2 - 90, TOP - 20 - scroll, W / 2 + 90, TOP + 30 - scroll), radius=14, fill=(24, 34, 41, 255))
    d.text((W / 2, TOP + 5 - scroll), "BUGÜN", font=font("semi", 28), fill=SUB + (255,), anchor="mm")
    for ta, i, ts in visible:
        k = prog(t, ta, 0.22)
        sc = 0.6 + 0.4 * back_out(k)
        if i in ARA:
            f = font("semi", 30); g = f.getlength(ARA[i]) / 2 + 28; yy = LAYOUT[i][0] - 58 - scroll
            d.rounded_rectangle((W / 2 - g, yy - 27, W / 2 + g, yy + 27), radius=16, fill=(24, 34, 41, 255))
            d.text((W / 2, yy), ARA[i], font=f, fill=(222, 184, 92, 255), anchor="mm")
        draw_bubble(L, d, i, LAYOUT[i][0] - scroll, clamp(k * 2), sc if k < 1 else 1.0)
    for ta, i, ts in typing:
        draw_typing(d, LAYOUT[i][0] - scroll, t)
    img.alpha_composite(L)
    header(img, t)
    input_bar(img)
    # açılış: çizim + kanca; HOOK anında sohbet alttan yükselir
    if t < HOOK + .35:
        k = ease_out(prog(t, HOOK, .35))
        z = acilis(None, HOOK - .001); z.alpha_composite(img.crop((0, 0, W, max(1, int(H * k)))), (0, H - max(1, int(H * k))))
        return z
    if t >= END_CHAT:
        kapanis(img, t - END_CHAT)
    return img


def audio(path):
    m = Mix(DUR)
    # hüzünlü piyano arpej: Am F C G
    prog_ = [(57, 60, 64, 69), (53, 57, 60, 65), (48, 52, 55, 60), (55, 59, 62, 67)]
    beat = 0.5
    tt = 0.0; c = 0
    while tt < DUR - 0.5:
        ch = prog_[c % 4]
        pv = 0.55 if any(x is not None for x in SESLER) else 1.0   # konuşma varken piyano geride
        m.add(note(hz(ch[0] - 12), 4 * beat * 2, "piano", 0.10 * pv, r=1.0), tt)
        for k in range(8):
            n = ch[[0, 1, 2, 3, 2, 1, 2, 3][k]] + 12
            m.add(note(hz(n), 1.4, "piano", 0.045 * pv, r=0.9), tt + k * beat)
        tt += 8 * beat; c += 1
    m.add(sfx_ding(), .38, .8)
    m.add(sfx_whoosh(.4), HOOK - .05, .9)
    for x, an in zip(KANCA_SES + SON_SES, (.10, KANCA2, END_CHAT + .35, END_CHAT + SON2)):
        if x is not None:
            m.add(x, an, 0.95)
    for i in FOTO:
        m.add(sfx_shutter(), next(x[0] for x in timeline if x[1] == i) + .05, .6)
    for ta, i, ts in timeline:
        if MSGS[i][0] == "ben":
            m.add(sfx_pop(1250, 0.08), ta, 0.9)
            m.add(sfx_type(max(3, len(MSGS[i][1]) // 3), gap=0.05, seed=i) * 0.25, max(0, ta - 0.9))
        else:
            m.add(sfx_pop(760, 0.12), ta, 1.0)
        if SESLER[i] is not None:
            m.add(SESLER[i], ta + 0.15, 0.9)
    # isteğe bağlı efekt: hikâyede "zil": mesaj metni varsa o mesajdan sonra kapı zili
    if HK.get("zil"):
        hedef = [k for k, x in enumerate(MSGS) if x[1] == HK["zil"]]
        if hedef:
            ta = [x[0] for x in timeline if x[1] == hedef[0]][0]
            for k, f in enumerate((659.3, 523.3)):
                n = int(1.2 * SR); tq = np.arange(n) / SR
                m.add((0.35 * np.sin(2 * np.pi * f * tq) * np.exp(-tq * 3)).astype(np.float32), ta + 0.9 + k * 0.45)
    m.add(sfx_thud(), END_CHAT + SON2, 0.5)
    m.save(path)


def main():
    if STOK_BITTI:
        print("Mesaj hikâyesi stoğu bitti — yeni hikâyeler yazılmalı"); sys.exit(3)
    os.makedirs("out", exist_ok=True)
    render("out/_dr_v.mp4", DUR, frame)
    audio("out/_dr_a.wav")
    sikistir("out/_dr_v.mp4", "out/drama_mesaj.mp4", "out/_dr_a.wav")
    print("Video:", round(DUR, 1), "sn ·", HK["baslik"], "· kanca", round(HOOK, 1), "sn · çizim", bool(ACILIS), "· fotoğraf", len(FOTO))
    if ACILIS:
        acilis(None, .2, kapak=True).convert("RGB").save("out/kapak.jpg", quality=93)
    tg_video("out/drama_mesaj.mp4", f"💬 Drama Bite · Mesaj hikâyesi #{IDX + 1}\n{HK['baslik']}")
    json.dump({"video": os.path.abspath("out/drama_mesaj.mp4"), "baslik": HK["baslik"][:100],
               "aciklama": HK["aciklama"] + "\n\nBu hikâye kurgudur. 💬 Sen olsan ne yazardın? Yorumlara yaz.\n\n#hikaye #duygusal #mesaj #shorts",
               "etiketler": "duygusal hikaye,mesajlaşma,aile,hikaye,drama,kısa hikaye",
               "kapak": os.path.abspath("out/kapak.jpg") if ACILIS else ""},
              open("out/yayin.json", "w", encoding="utf-8"), ensure_ascii=False)
    if not _sec.isdigit():
        d = json.load(open(DURUM_YOL, encoding="utf-8")) if os.path.exists(DURUM_YOL) else {}
        d["mesaj"] = IDX + 1
        json.dump(d, open(DURUM_YOL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ciz":      # cizim_gece.py: yalnız çizimleri hazırla
        print("çizimler:", IDX + 1, bool(ACILIS), bool(KAPANIS), len(FOTO))
    elif len(sys.argv) > 1 and sys.argv[1] == "kare":
        os.makedirs("out", exist_ok=True)
        print("süre", round(DUR, 1))
        for tt in map(float, sys.argv[2:]):
            frame(tt).convert("RGB").save(f"out/dr_{tt:05.1f}.jpg", quality=85)
    else:
        main()
