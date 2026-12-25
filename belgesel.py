# Uzun YouTube videosu (yatay 16:9) — TAMAMEN ÜCRETSİZ
#   tur=tarih    → Tarih & Gizem belgeseli: GERÇEK arşiv görselleri (Wikimedia Commons), yedek: çizim
#   tur=dedektif → Kasa Kurgu "Katil kim?" vakası: kara-film çizimleri
#   tur=hikaye   → Drama Bite duygusal hikâye: sıcak çizimler
#   Senaryo: Gemini · Ses: edge-tts · Montaj: ffmpeg · Her resim anlatılan cümleyle Gemini'ye kontrol ettirilir
# Kullanım: python belgesel.py "konu" [dakika] [tur]
import asyncio, base64, datetime as dt, json, os, re, subprocess, sys, time, urllib.parse

import requests

KOK = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(KOK, "cikti", "belgesel")
GEMINI_KEY = "".join(os.environ.get("GEMINI_API_KEY", "").split())
TOKEN, CHAT = os.environ.get("TOKEN", "").strip(), os.environ.get("CHAT", "").strip()
SES = os.environ.get("BELGESEL_SES", "tr-TR-AhmetNeural")
W, H, FPS = 1920, 1080, 25
UA = {"User-Agent": "DukkanTV-Belgesel/1.0 (https://dukkantv.github.io)"}

STILLER = {
    "tarih": "detailed historical oil painting style, dramatic chiaroscuro light, rich colors, museum quality",
    "dedektif": "dark noir graphic novel illustration, strong ink lines, moody blue and amber light, cinematic, well lit subject, blank walls",
    "hikaye": "warm cinematic digital painting, soft light, emotional, realistic proportions, modern Turkey",
}
ORTAK = "absolutely no text anywhere: no signs, no signboards, no letters, no numbers, no writing, no captions, no labels, no watermark; plain blank walls; 16:9 wide composition"

TURLER = {
    "tarih": """Sen Türkiye'nin en çok izlenen tarih ve gizem belgesellerini yazan bir senaristsin. Konu: {konu}
Anlatıcı üçüncü şahısla, belgesel ciddiyetinde ama sürükleyici anlatır. YALNIZCA tarihçe kabul görmüş bilgileri
kullan; tartışmalı konularda "kaynaklara göre", "bir rivayete göre" de. Uydurma söz, uydurma rakam YOK.""",
    "dedektif": """Sen Türkiye'de "Katil kim?" türünde dedektif vakaları yazan bir polisiye yazarısın. Kanal: Kasa Kurgu.
Konu: {konu}. TAMAMEN KURGU: gerçek kişi, gerçek olay, marka YOK. Bir cinayet/olay, 3-4 şüpheli, her birinin sırrı,
dürüst ipuçları ve bir yanıltma. Sondan önce "Durdurun ve tahmin edin: katil kim? Yorumlara yazın." de, sonra
çözümü ipuçlarıyla açıkla. Kan, vahşet tarifi YOK; gerilim atmosferle kurulur.""",
    "hikaye": """Sen Türkiye'de çok izlenen duygusal hikâyeler anlatan bir senaristsin. Kanal: Drama Bite. Konu: {konu}.
Kurgusal, aile/vefa/pişmanlık/umut temalı, ibretlik ve gerçekçi. Gerçek kişi, marka, siyaset YOK.""",
}

ORTAK_KURAL = """
Toplam yaklaşık {dakika} dakika anlatım ({kelime} kelime civarı). İlk iki cümle çok güçlü bir kanca olsun (en
çarpıcı soruyu en başta sor). Sade, akıcı Türkçe. Sonunda abone olma ve yorum çağrısı.
{sahne} sahneye böl. Her sahnede anlatım 2-3 cümle (20-30 kelime). Her sahne için:
- "metin": Türkçe anlatım.
- "nesne": bu sahnede ekranda MUTLAKA görünmesi gereken ana şey (kişi, nesne veya mekân), İngilizce, 3-8 kelime.
  Anlatımda adı geçen somut şeyi seç (ör. "Ottoman war galley at sea", "brass tea glass on wooden table").
- "arama": Wikimedia Commons'ta bu sahneye uygun GERÇEK görseli bulacak İngilizce arama (2-5 kelime,
  ör. "Suleiman the Magnificent portrait", "Siege of Vienna 1683 painting", "Great Pyramid of Giza").
- "gorsel": İngilizce tek kare çizim tarifi; nesne ile BAŞLASIN, sonra mekân, eylem, ışık.
Tekrar eden karakterleri her seferinde aynı kıyafet ve görünüşle tarif et.

SADECE şu JSON:
{{"baslik": "en fazla 60 karakter, aranan kelime başta, merak uyandıran Türkçe YouTube başlığı",
  "kapak_yazi": "kapak için en fazla 3 kelimelik çarpıcı Türkçe yazı, BÜYÜK HARF",
  "kapak_cizim": "English cover drawing: ONE person (age, clothes, strong facial expression, looking at the viewer) with the ONE object that tells the story, close-up",
  "aciklama": "ilk 2 cümlesi kanca olan 4-5 cümlelik YouTube açıklaması",
  "etiketler": ["8-12 Türkçe etiket"],
  "bolumler": [{{"sahne": 1, "ad": "Giriş"}}, {{"sahne": 9, "ad": "..."}}],
  "sahneler": [{{"metin": "...", "nesne": "...", "arama": "...", "gorsel": "..."}}]}}"""


def gemini(parcalar, json_mu=True, modeller=("gemini-flash-latest", "gemini-flash-lite-latest", "gemini-2.5-flash"),
           deneme=3, zaman=240):
    for model in modeller:
        for d in range(deneme):
            try:
                cfg = {"temperature": 0.9}
                if json_mu:
                    cfg["responseMimeType"] = "application/json"
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                                  f"?key={GEMINI_KEY}", timeout=zaman,
                                  json={"contents": [{"parts": parcalar}], "generationConfig": cfg})
                if r.status_code == 200:
                    t = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(re.sub(r"^```(json)?|```$", "", t.strip()).strip()) if json_mu else t
                print(f"Gemini {model} {r.status_code}: {r.text[:120]}")
                if r.status_code == 429:
                    break
            except Exception as e:
                print(f"Gemini {model} hata: {str(e)[:120]}")
            time.sleep(6 * (d + 1))
    return None


KONTROL_KAPALI = False


def alakali_mi(img, metin, nesne):
    """Gemini resme bakar: anlatılanla alakalı mı? (0-10). Kontrol yapılamıyorsa None döner.
    26 Kas 2026: eskiden kontrol kapalıyken 10 dönüyordu; internetten bulunan HER fotoğraf onaylanıyor ve
    Derinkuyu videosuna Londra metrosu, Kolezyum gibi alakasız fotoğraflar giriyordu."""
    global KONTROL_KAPALI
    if KONTROL_KAPALI or not GEMINI_KEY:
        return None
    veri = base64.b64encode(open(img, "rb").read()).decode()
    c = gemini([{"inlineData": {"mimeType": "image/jpeg", "data": veri}},
                {"text": f'Bir belgesel videosunda bu resim şu anlatımın üstünde gösterilecek: "{metin}". '
                         f'Görünmesi gereken ana şey: "{nesne}". Resim bu anlatımla ne kadar alakalı? '
                         'Resimde anlamsız/uydurma yazı, filigran, modern alakasız öğe, bozuk yüz/el varsa puanı düşür; tarihi eser üzerindeki gerçek yazı (tuğra, kitabe) sorun değildir. '
                         'Önce kusur ara: bedeni olmayan baş, fazladan el, anlatılan yüzyıla uymayan kıyafet/başlık/yapı (ör. Osmanlı sahnesinde Avrupa tacı, Roma miğferi, silindir şapka, '
                         'kepli asker, düğmeli üniforma, modern saç ve gömlek, asma köprü, gözlük). Varsa "kusur" alanına yaz ve puanı en çok 4 ver. '
                         'SADECE JSON: {"kusur": "yok ya da kısa", "puan": 0-10, "neden": "kısa"}'}],
               modeller=("gemini-flash-lite-latest", "gemini-flash-latest"), deneme=2, zaman=60)
    if c is None:
        print("Görsel kontrolü kota/hata nedeniyle kapatıldı — bundan sonra internet fotoğrafı kullanılmaz, sahneler çizilir")
        KONTROL_KAPALI = True
        return None
    # 3 Ara 2026: Gemini bazen [{"puan": .., "neden": ..}] gibi liste döndürüyor; iş bu yüzden çöktü.
    if isinstance(c, list):
        c = next((x for x in c if isinstance(x, dict)), {})
    if not isinstance(c, dict):
        return 0
    kusur = str(c.get("kusur") or "yok"); print(f"   kontrol {c.get('puan')}/10 — {str(c.get('neden', ''))[:70]}" + (f" · KUSUR: {kusur[:80]}" if len(kusur) > 6 else ""))
    try:
        return float(c.get("puan", 0))
    except Exception:
        return 0


# ---------- GERÇEK GÖRSEL: Wikimedia Commons (kamu malı / özgür lisans) ----------
KULLANILAN, KAYNAKCA = set(), []
IZINLI = ("public domain", "pd", "cc0", "cc by", "cc-by")


def commons_ara(sorgu, adet=6):
    try:
        r = requests.get("https://commons.wikimedia.org/w/api.php", headers=UA, timeout=40, params={
            "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 20,
            "gsrsearch": f"{sorgu} filetype:bitmap", "prop": "imageinfo", "iiprop": "url|size|extmetadata",
            "iiurlwidth": 2400})
        sayfalar = (r.json().get("query") or {}).get("pages", {})
    except Exception as e:
        print("Commons hata:", str(e)[:100])
        return []
    sonuc = []
    for p in sorted(sayfalar.values(), key=lambda x: x.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lisans = meta.get("LicenseShortName", {}).get("value", "").lower()
        if ii.get("width", 0) < 900 or ii.get("height", 0) < 500 or p["title"] in KULLANILAN:
            continue
        if not any(l in lisans for l in IZINLI) or "nc" in lisans.split() or "-nd" in lisans:
            continue
        yazar = re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip()[:60]
        sonuc.append({"url": ii.get("thumburl") or ii["url"], "baslik": p["title"], "lisans": lisans,
                      "yazar": yazar or "Wikimedia Commons"})
        if len(sonuc) >= adet:
            break
    return sonuc


def openverse_ara(sorgu, adet=6):
    try:
        r = requests.get("https://api.openverse.org/v1/images/", headers=UA, timeout=40, params={
            "q": sorgu, "license_type": "commercial,modification", "page_size": 20, "mature": "false"})
        sonuc = []
        for x in r.json().get("results", []):
            if (x.get("width") or 0) < 900 or x["url"] in KULLANILAN:
                continue
            sonuc.append({"url": x["url"], "baslik": x["url"], "lisans": f"CC {x.get('license', '').upper()} {x.get('license_version', '')}",
                          "yazar": (x.get("creator") or x.get("source") or "Openverse")[:60],
                          "ad": (x.get("title") or "foto")[:60]})
            if len(sonuc) >= adet:
                break
        return sonuc
    except Exception as e:
        print("Openverse hata:", str(e)[:100])
        return []


def indir(url, hedef):
    try:
        r = requests.get(url, headers=UA, timeout=90)
        if r.status_code == 200 and len(r.content) > 15000:
            open(hedef, "wb").write(r.content)
            return True
    except Exception as e:
        print("indirme hata:", str(e)[:80])
    return False


# ---------- ÇİZİM: Pollinations, yedek Gemini resim ----------
CIZIM_KAPALI = {"pollinations": False, "gemini": False, "cf": False}
CF_URL = "https://dukkantv-onay.dukkan-tvstudio.workers.dev/resim"


def yuze_gore_ust(yol):
    """24 Ara 2026: kare çizim 16:9'a kırpılırken baş kesilmesin. Dönen: kırpmanın üst kenarı (yükseklik oranı); yüz yoksa orta."""
    orta, en_alt = (1 - 9 / 16) / 2, 1 - 9 / 16
    try:
        import cv2
        im = cv2.imread(yol); im = cv2.resize(im, (640, round(640 * im.shape[0] / im.shape[1]))); h, w = im.shape[:2]
        _, L = cv2.FaceDetectorYN.create(os.path.join(KOK, "yeni_format", "model", "yuz.onnx"), "", (w, h), .7).detect(im)
        if L is None:
            return round(orta, 4)
        r = max(L, key=lambda r: r[2] * r[3] * r[14])
        return round(min(en_alt, max(0, (r[1] + r[3] * .5) / h - .42 * 9 / 16)), 4)
    except Exception as e:
        print("yüz aranamadı:", str(e)[:80])
        return round(orta, 4)


def resim_cf(prompt, hedef, tohum):
    """Cloudflare Workers AI (FLUX schnell) — hesabın günlük ücretsiz kotası. Kare çizer, 16:9'a ortadan kırpılır."""
    if CIZIM_KAPALI["cf"] or not TOKEN:
        return False
    import hashlib
    gizli = hashlib.sha256(TOKEN.encode()).hexdigest()[:48]
    try:
        r = requests.post(CF_URL, timeout=120, headers={"x-gizli": gizli},
                          json={"prompt": prompt, "seed": tohum, "steps": 4})
        if r.status_code == 200 and r.json().get("image"):
            open(hedef + ".kare.jpg", "wb").write(base64.b64decode(r.json()["image"]))
            calistir("-i", hedef + ".kare.jpg", "-vf", f"crop=iw:iw*9/16:0:{yuze_gore_ust(hedef + '.kare.jpg')}*ih", "-q:v", "2", "-f", "image2", hedef)
            return True
        print("Cloudflare resim", r.status_code, r.text[:160])
        if r.status_code in (403, 429) or "limit" in r.text.lower() or "neuron" in r.text.lower():
            CIZIM_KAPALI["cf"] = True
            print("Cloudflare resim kotası/izni yok — bu çalıştırmada atlanacak")
    except Exception as e:
        print("Cloudflare resim hata:", str(e)[:100])
    return False


def resim_pollinations(prompt, hedef, tohum):
    if CIZIM_KAPALI["pollinations"]:
        return False
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:900]) +
           f"?width=1344&height=768&model=flux&seed={tohum}&nologo=true&private=true")
    r = requests.get(url, timeout=180)
    if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 20000:
        open(hedef + ".ham.jpg", "wb").write(r.content)
        calistir("-i", hedef + ".ham.jpg", "-vf", "crop=iw*0.92:ih*0.92:iw*0.04:0", "-q:v", "2", "-f", "image2", hedef)
        return True
    print(f"Pollinations {r.status_code} {len(r.content)}")
    if r.status_code in (401, 402, 403):
        CIZIM_KAPALI["pollinations"] = True
        print("Pollinations ücretli/kapalı — bu çalıştırmada atlanacak")
    return False


def resim_gemini(prompt, hedef):
    if CIZIM_KAPALI["gemini"]:
        return False
    kodlar = []
    for model in ["gemini-2.5-flash-image", "gemini-2.5-flash-image-preview"]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                              f"?key={GEMINI_KEY}", timeout=180,
                              json={"contents": [{"parts": [{"text": prompt + " Landscape 16:9."}]}],
                                    "generationConfig": {"responseModalities": ["IMAGE"]}})
            if r.status_code == 200:
                for p in r.json()["candidates"][0]["content"]["parts"]:
                    if "inlineData" in p:
                        open(hedef, "wb").write(base64.b64decode(p["inlineData"]["data"]))
                        return True
            print(f"Gemini resim {model} {r.status_code}")
            kodlar.append(r.status_code)
        except Exception as e:
            print("Gemini resim hata:", str(e)[:80])
    if kodlar and all(k in (403, 404, 429) for k in kodlar):
        CIZIM_KAPALI["gemini"] = True
        print("Gemini resim kotası yok — bu çalıştırmada atlanacak")
    return False


BASLADI = time.time()
ONBELLEK = os.path.join(KOK, "cikti", "onbellek")   # 26 Kas 2026: çizilen resimler saklanır (actions/cache)


def iyi_cizim(yol):
    """Önbellekteki dosya Cloudflare çizimi mi? Onlar 1024 genişliğinde durur; Horde/yerel çizimler 1920'ye büyütülmüştür."""
    try:
        from PIL import Image
        with Image.open(yol) as im:
            return im.width < 1900
    except Exception:
        return False


def ciz(sc, tur, hedef, tohum):
    # Nesne EN BAŞTA: model önce anlatılan şeyi çizsin, stil sonra gelsin
    prompt = f"{sc['nesne']} clearly visible as the main subject. {sc['gorsel']}. {STILLER[tur]}. {ORTAK}"
    # Aynı tarif + tohum daha önce çizildiyse yeniden çizme: senaryoda tek sahne düzeltilince
    # diğer sahneler kotayı yemesin (Derinkuyu'da 3 yeniden üretim Cloudflare günlük kotasını bitirdi).
    import hashlib, shutil
    anahtar = hashlib.sha1(f"{prompt}|{tohum}".encode()).hexdigest()[:20]
    from cizim_servis import donem
    not_ = donem(f"{sc['nesne']} {sc['gorsel']}") if tur == "tarih" else ""      # önbellek anahtarına girmez: eski çizimler geçerli kalır
    kayitli, yedek = (os.path.join(ONBELLEK, anahtar + x) for x in (".jpg", ".yedek.jpg"))
    var = lambda y: os.path.exists(y) and os.path.getsize(y) > 15000
    # 25 Ara 2026: uyku belgeseli yayınlanmış belgesellerin sahnelerinden derlenir → aynı tarifin iyi çizimi varsa o kullanılır (hak harcanmaz)
    if os.environ.get("BELGESEL_UYKU") == "1":
        for t in range(1001, 1160):
            y = os.path.join(ONBELLEK, hashlib.sha1(f"{prompt}|{t}".encode()).hexdigest()[:20] + ".jpg")
            if var(y) and iyi_cizim(y):
                shutil.copy(y, hedef)
                print("   önbellekten (aynı tarif)")
                return True
    iyi = os.path.join(ONBELLEK, anahtar + ".cf")      # bu işaret varsa çizim Cloudflare'dendir (kaliteli); TAZE onu yeniden çizmez
    # 24 Ara 2026: TAZE_CIZIM=1 → bu çalışmadan önce saklanmış çizimler (kota bitince yerel çizilenler) yenilenir
    if var(kayitli) and (os.path.exists(iyi) or not (os.environ.get("TAZE_CIZIM") == "1" and os.path.getmtime(kayitli) < BASLADI)):
        shutil.copy(kayitli, hedef)
        print("   önbellekten:", anahtar)
        return True
    eski = next((y for y in (yedek, kayitli) if var(y)), None)      # daha önce yerel/Horde ile çizilmiş hâli
    if eski:
        import cizim_servis as cs
        if cs.sira()[0] == "cf" and resim_cf(prompt + not_, hedef, tohum):
            shutil.copy(hedef, kayitli); open(iyi, "w").close()
            return True
        if "yerel" not in cs.sira():      # 25 Ara 2026: zayıf yerel çizime izin yoksa eskisi de kullanılmaz (sahte filigranlı kareler çıktı)
            return False
        shutil.copy(eski, hedef)
        print("   önbellekten (yedek çizim):", anahtar)
        return True
    servis = _ciz_servis(prompt + not_, hedef, tohum)
    if servis:
        os.makedirs(ONBELLEK, exist_ok=True)
        shutil.copy(hedef, kayitli if servis == "cf" else yedek)    # yedek çizim, kota yenilenince kendiliğinden iyileşir
        if servis == "cf":
            open(iyi, "w").close()
        return True
    return False


def _ciz_servis(prompt, hedef, tohum):
    # 1 Ara 2026: servis sırası iş/kanal başına CIZIM_SIRA ile (cizim_servis.py). Pollinations ücretli oldu,
    # Gemini resim kotası yok; ikisi en sonda kalır (ilk hatada kendiliğinden kapanır).
    import cizim_servis as cs
    for ad in cs.sira():
        if ad == "cf" and resim_cf(prompt, hedef, tohum):
            return "cf"
        if ad == "horde" and cs.resim_horde(prompt, hedef, tohum):
            return "horde"
        if ad == "yerel" and cs.resim_yerel(prompt, hedef, tohum):
            return "yerel"
    for d in range(2):
        if CIZIM_KAPALI["pollinations"]:
            break
        try:
            if resim_pollinations(prompt, hedef, tohum + d * 97):
                return True
        except Exception as e:
            print("Pollinations hata:", str(e)[:80])
        time.sleep(5)
    return resim_gemini(prompt, hedef)


def sahne_resmi(sc, tur, i):
    """Önce gerçek arşiv görseli (tarih), olmazsa çizim. Her aday anlatımla kontrol edilir."""
    son = os.path.join(CIKTI, f"r_{i:03d}.jpg")
    if os.path.exists(son) and os.path.getsize(son) > 15000:
        return son
    if sc.get("resim"):  # hazır çizim (depoda, ör. gorseller/fatih/01.png): büyüt + keskinleştir, aramaya gerek yok
        yol = os.path.join(KOK, sc["resim"])
        if os.path.exists(yol):
            calistir("-i", yol, "-vf", "scale=2560:-2:flags=lanczos,unsharp=5:5:0.8", "-q:v", "2", "-f", "image2", son)
            return son
        print("Hazır resim bulunamadı:", sc["resim"])
    ham = os.path.join(CIKTI, f"ham_{i:03d}")
    en_iyi, en_puan = None, -1
    if tur != "tarih":
        for d in range(2):
            if ciz(sc, tur, ham, 1000 + i + d * 31):
                puan = alakali_mi(ham, sc["metin"], sc["nesne"])
                if puan is None:
                    puan = 7   # kendi tarifimizden çizildi; kontrol yoksa kabul
                if puan > en_puan:
                    os.replace(ham, son); en_puan = puan
                if puan >= 6:
                    return son
    adaylar = []
    sorgular = [sc.get("arama") or sc["nesne"], sc["nesne"], *sc.get("yedek_arama", [])]
    if KONTROL_KAPALI or not GEMINI_KEY or os.environ.get("INTERNET_FOTO", "0") != "1":
        # 26 Kas 2026: internet fotoğrafı varsayılan olarak KAPALI. Kontrol açıkken bile Derinkuyu videosuna
        # Yeni Zelanda gölü, Yunan heykeli, modern mutfak gibi alakasız fotoğraflar "uygun" diye girdi.
        # Her sahne senaryodaki tarife göre çizilir (Levent'in istediği gerçekçi yağlı boya tarzı).
        sorgular = []
    for q in sorgular:
        bulunan = (commons_ara(q, 3) if tur == "tarih" else []) + openverse_ara(q, 3)
        adaylar += [a for a in bulunan if a["baslik"] not in {x["baslik"] for x in adaylar}]
        if len(adaylar) >= 6:
            break
    for aday in adaylar[:4]:
        if not indir(aday["url"], ham):
            continue
        puan = alakali_mi(ham, sc["metin"], sc["nesne"])
        if puan is None:
            break      # kontrol bu sırada kapandı: aday reddedilir, çizime geçilir
        if puan > en_puan:
            os.replace(ham, son); en_iyi, en_puan = aday, puan
        if puan >= 7:
            break
    if en_iyi and en_puan >= 6:
        KULLANILAN.add(en_iyi["baslik"])
        KAYNAKCA.append(f"{en_iyi.get('ad') or en_iyi['baslik'].replace('File:', '')} — {en_iyi['yazar']} ({en_iyi['lisans']})")
        return son
    if en_iyi and en_puan >= 4:  # uydurma çizim yerine orta puanlı gerçek görsel
        KULLANILAN.add(en_iyi["baslik"])
        KAYNAKCA.append(f"{en_iyi.get('ad') or en_iyi['baslik'].replace('File:', '')} — {en_iyi['yazar']} ({en_iyi['lisans']})")
        return son  # tarihte uydurma yüzlü çizim yerine orta puanlı gerçek görsel tercih edilir
    for d in range(2):  # çizim, gerekirse bir kez daha
        if ciz(sc, tur, ham, 1000 + i + d * 31):
            puan = alakali_mi(ham, sc["metin"], sc["nesne"])
            if puan is None:
                puan = 7
            if puan > en_puan:
                os.replace(ham, son); en_puan = puan
            if puan >= 6:
                break
    return son if os.path.exists(son) else None


TON = {"tarih": "", "dedektif": ",eq=saturation=0.35:contrast=1.18:brightness=-0.05,colorbalance=bs=0.08:bh=0.05,vignette=PI/4",
       "hikaye": ",eq=saturation=0.9:contrast=1.05,colorbalance=rs=0.05:rh=0.04,vignette=PI/5"}
TUR_AKTIF = "tarih"


def kadraj(src, hedef):
    """Dikey/kare resimleri kesmeden 16:9'a oturtur: arka plan bulanık, resim ortada."""
    calistir("-i", src, "-filter_complex",
             "[0:v]split[a][b];[a]scale=3200:1800:force_original_aspect_ratio=increase,crop=3200:1800,boxblur=30:3,"
             "eq=brightness=-0.15[bg];[b]scale=3200:1800:force_original_aspect_ratio=decrease[fg];"
             f"[bg][fg]overlay=(W-w)/2:(H-h)/2{TON[TUR_AKTIF]},format=yuvj420p", "-frames:v", "1", "-q:v", "3", hedef)


def calistir(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def sure(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).strip())


def ass_zaman(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def altyazi_parcala(metin, bas, son):
    cumleler = re.split(r"(?<=[.!?…])\s+", metin.strip())
    parcalar = []
    for c in cumleler:
        k = c.split()
        while len(k) > 14:
            parcalar.append(" ".join(k[:12])); k = k[12:]
        if k:
            parcalar.append(" ".join(k))
    toplam = sum(len(p.split()) for p in parcalar) or 1
    t, satirlar = bas, []
    for p in parcalar:
        d = (son - bas) * len(p.split()) / toplam
        satirlar.append((t, t + d, p)); t += d
    return satirlar


def resimli_kapak(s, tur, hedef):
    """24 Ara 2026: kapak konuya özel çizilir (tek büyük yüz ya da nesne + 2-3 kelime). Senaryoda:
    "kapak_cizim": kapağın İngilizce çizim tarifi (yüz ifadesi + elindeki nesne), "kapak_satirlar": [["48 GÜN","beyaz"],["SAKLANDI","sari"]],
    "kapak_etiket": küçük kırmızı şerit (isteğe bağlı). Tarif yoksa ilk sahnenin nesnesinden üretilir. Olmazsa False → eski kapak."""
    if tur != "tarih" or os.environ.get("RESIMLI_KAPAK", "1") == "0":
        return False
    try:
        import kapak_resimli as kr
        n = s["sahneler"][max(0, int(s.get("kapak_sahne") or 1) - 1)]["nesne"]
        tarif = s.get("kapak_cizim") or f"{n}, dramatic close-up, intense emotion on the face, looking at the viewer"
        satir = s.get("kapak_satirlar") or re.sub(r"\s+", " ", s.get("kapak_yazi", s["baslik"][:20])).strip()
        if kr.otomatik(lambda t, h, n_: ciz({"nesne": tarif.split(",")[0][:90], "gorsel": t}, tur, h, n_), tarif, satir, hedef,
                       etiket=s.get("kapak_etiket", ""), gecici=CIKTI):
            return True
        # 25 Ara 2026: çizim hakkı bitmişse kapak videonun ilk sahnelerinden yapılır (yüzü en net olan); kilit-taç şablonu konuyu anlatmıyordu
        import glob
        A = [(y,) + kr.yer_bul(y) for y in sorted(glob.glob(os.path.join(CIKTI, "r_*.jpg")))[:12]]
        if not A or max(a[2] for a in A) <= 0:
            return False
        y, plan, puan = max(A, key=lambda a: a[2])
        print(f"Kapak: videodan {os.path.basename(y)} (puan {puan:.2f})")
        kr.ciz(dict(plan, resim=os.path.abspath(y), satirlar=satir if isinstance(satir, list) else kr.satir_bol(satir),
                    etiket=s.get("kapak_etiket", "")), hedef)
        return True
    except Exception as e:
        print("Resimli kapak çizilemedi, eski kapak:", str(e)[:200])
        return False


def kapak(img, yazi, hedef, tur):
    # 27 Kas 2026: rakip araştırmasına göre yeni kapak (dev yazı, kontur, kırmızı kutu vurgusu, sembol) → kapak_seo.py
    try:
        import kapak_seo
        y = re.sub(r"\s+", " ", yazi).strip()
        kel = y.split()
        if len(kel) > 3:
            y = " ".join(kel[:3])
        yil = re.search(r"\b(1\d{3}|20\d{2})\b", y)
        if yil and len(y.replace(yil.group(1), "").split()) >= 2:   # yıl rozette dursun, yazıda tekrar etmesin
            y = re.sub(r"\s+", " ", y.replace(yil.group(1), "")).strip()
            kel = y.split()
        kapak_seo.ciz(img, y, hedef, {"tarih": "gizlitarih", "dedektif": "kasakurgu", "hikaye": "dramabite"}.get(tur, "gizlitarih"),
                      dikey=False, vurgu=max(kel[:3], key=len) if len(kel) > 1 else "",
                      sembol="soru" if y.endswith("?") else ("rozet" if yil else "yok"), rozet_yazi=yil.group(1) if yil else "")
        return
    except Exception as e:
        print("Yeni kapak çizilemedi, eski kapak:", str(e)[:150])
    renk = {"tarih": "0xF2C14E", "dedektif": "0xE63946", "hikaye": "0xFF9F1C"}[tur]
    k = yazi.upper().replace("'", "’").replace(":", " ").split()[:5]
    satirlar = [" ".join(k)] if len(" ".join(k)) <= 14 else [" ".join(k[:len(k) // 2 + len(k) % 2]), " ".join(k[len(k) // 2 + len(k) % 2:])]
    fs = min(130, int(1180 / (0.66 * max(len(x) for x in satirlar))))
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    vf = ("scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,eq=contrast=1.15:saturation=1.25,"
          f"drawbox=x=0:y=ih-{len(satirlar) * fs * 1.15 + 50:.0f}:w=iw:h=ih:color=black@0.55:t=fill")
    for j, sat in enumerate(satirlar):
        y = 720 - 30 - (len(satirlar) - j) * fs * 1.15
        vf += (f",drawtext=fontfile={font}:text='{sat}':fontsize={fs}:fontcolor={renk}:borderw=6:bordercolor=black:"
               f"x=(w-text_w)/2:y={y:.0f}")
    calistir("-i", img, "-vf", vf, "-frames:v", "1", "-q:v", "2", hedef)


# ---------- SES: Levent'in ElevenLabs klonu (v3) kredi bitene kadar; sonra Levent'in ÜCRETSİZ Chatterbox klonu ----------
# 24 Kas 2026 (Levent): ElevenLabs kredisi bitene kadar o, bitince tamamen ücretsiz Chatterbox klonuna geç.
# Ahmet (edge-tts) yalnızca Chatterbox da çalışmazsa son çare. Starter abonelik 5 Aralık 2026'da bitiyor.
ELEVEN_KEY = "".join(os.environ.get("ELEVENLABS_API_KEY", "").split())
SES_MOTOR = os.environ.get("BELGESEL_SES_MOTOR", "ahmet").strip() or "ahmet"   # klon / ahmet
# 1 Ara 2026: "Uyku modu" (haftalık 30–60 dk sakin tarih belgeseli, uyku_derle.py): yavaş anlatım, uzun duraklar,
# altyazısız, yavaş kamera, koyu-sıcak renk, kısık yavaş müzik, başta/sonda yumuşak geçiş.
UYKU = os.environ.get("BELGESEL_UYKU", "") == "1"
KLON_TEMPO = float(os.environ.get("KLON_TEMPO", "0.86" if UYKU else "0.92"))   # klon hızlı okuyor: belgesel için hafif yavaşlat
KLON_TARZ = os.environ.get("KLON_TARZ", "belgesel").strip() or "belgesel"   # ücretsiz klon tarzı: belgesel / gizemli


def eleven_kalan():
    try:
        r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": ELEVEN_KEY}, timeout=60)
        j = r.json()
        return j["character_limit"] - j["character_count"]
    except Exception as e:
        print("ElevenLabs kredi okunamadı:", str(e)[:100])
        return None


def klon_seslendir(metin, hedef, vid):
    for d in range(4):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}", headers={"xi-api-key": ELEVEN_KEY},
                          params={"output_format": "mp3_44100_128"}, timeout=300,
                          json={"text": metin, "model_id": "eleven_v3", "language_code": "tr",
                                "voice_settings": {"stability": 0.5, "similarity_boost": 0.85, "use_speaker_boost": True}})
        if r.ok and len(r.content) > 2000:
            open(hedef + ".ham.mp3", "wb").write(r.content)
            calistir("-i", hedef + ".ham.mp3", "-af", f"atempo={KLON_TEMPO},loudnorm=I=-18:TP=-2", "-ar", "44100",
                     "-b:a", "160k", hedef)
            return True
        print(f"ElevenLabs {r.status_code}: {r.text[:200]}")
        if r.status_code in (401, 402, 403) or "quota" in r.text.lower():
            return False
        time.sleep(5 * (d + 1))
    return False


def ucretsiz_seslendir(sahneler, yollar, tarz):
    """Levent'in ücretsiz Chatterbox klonuyla tüm sahneleri seslendirir. Başarısızsa False döner."""
    try:
        import ucretsiz_ses
    except Exception as e:
        print("Chatterbox yüklenemedi:", str(e)[:200])
        return False
    try:
        for sc, y in zip(sahneler, yollar):
            if os.path.exists(y):
                continue
            ham = y + ".ham.wav"
            ucretsiz_ses.oku(tarz, sc["metin"], ham)
            calistir("-i", ham, "-af", ("atempo=0.92," if UYKU else "") + "loudnorm=I=-18:TP=-2", "-ar", "44100",
                     "-b:a", "160k", y)
            os.remove(ham)
        if os.environ.get("KULAK_KONTROL") == "1":
            print("Kulak kontrolü:", "bütün okumalar metne uyuyor" if not ucretsiz_ses.SORUN else f"{len(ucretsiz_ses.SORUN)} parça tam uymuyor")
        return True
    except Exception as e:
        print("Chatterbox seslendirme hatası:", str(e)[:300])
        for x in yollar:
            if os.path.exists(x):
                os.remove(x)
        return False


def sesleri_hazirla(sahneler):
    """Tüm sahnelerin sesini baştan üretir. Video tek sesle çıkar (yarıda motor değişirse hepsi baştan)."""
    import edge_tts
    yollar = [os.path.join(CIKTI, f"s_{i:03d}.mp3") for i in range(1, len(sahneler) + 1)]
    motor = "ahmet"
    if SES_MOTOR == "klon":
        motor = "ucretsiz"
        klon = os.path.join(KOK, "sesler", "levent_klon.json")
        if ELEVEN_KEY and os.path.exists(klon) and dt.date.today() < dt.date(2026, 12, 5):
            gerek = sum(len(x["metin"]) for x in sahneler)
            kalan = eleven_kalan()
            print(f"ElevenLabs: gereken ≈ {gerek} kredi, kalan {kalan}")
            if kalan is not None and kalan >= gerek * 1.1 + 500:
                vid = json.load(open(klon))["voice_id"]
                motor = "klon"
                for sc, y in zip(sahneler, yollar):
                    if not os.path.exists(y) and not klon_seslendir(sc["metin"], y, vid):
                        print("ElevenLabs yarıda kaldı — tüm video ücretsiz klonla baştan seslendirilecek")
                        for x in yollar:
                            if os.path.exists(x):
                                os.remove(x)
                        motor = "ucretsiz"
                        break
            else:
                print("ElevenLabs kredisi yetmiyor ya da okunamadı — ücretsiz klon kullanılacak")
        if motor == "ucretsiz" and not ucretsiz_seslendir(sahneler, yollar, KLON_TARZ):
            print("Ücretsiz klon çalışmadı — son çare Ahmet sesi")
            motor = "ahmet"
    if motor == "ahmet":
        for sc, y in zip(sahneler, yollar):
            if not os.path.exists(y):
                asyncio.run(edge_tts.Communicate(sc["metin"], SES, rate="-14%" if UYKU else "-4%",
                                                 pitch="-4Hz" if UYKU else "+0Hz").save(y))
    print("Anlatım sesi:", {"klon": "Levent klonu (ElevenLabs v3)", "ucretsiz": f"Levent klonu (Chatterbox, ücretsiz, {KLON_TARZ})",
                            "ahmet": "Ahmet (edge-tts)"}[motor])
    return motor


def main(konu, dakika=10, tur="tarih"):
    os.makedirs(CIKTI, exist_ok=True)
    sahne = max(10, int(dakika * 60 / 10))
    yol = os.path.join(CIKTI, "senaryo.json")
    hazir = os.environ.get("SENARYO_DOSYA", "").strip()
    if hazir and os.path.exists(os.path.join(KOK, hazir)):
        import shutil
        shutil.copy(os.path.join(KOK, hazir), yol)
        print("Hazır senaryo kullanılıyor:", hazir)
    if os.path.exists(yol):
        s = json.load(open(yol, encoding="utf-8"))
    else:
        istem = TURLER[tur].format(konu=konu) + ORTAK_KURAL.format(dakika=dakika, kelime=int(dakika * 135), sahne=sahne)
        s = gemini([{"text": istem}]) or sys.exit("Senaryo yazılamadı (Gemini kotası?)")
        json.dump(s, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hedef_kelime = int(dakika * 135)
    kelime = lambda: sum(len(x.get("metin", "").split()) for x in s["sahneler"])
    tur_parca = 0
    while not hazir and kelime() < hedef_kelime * 0.85 and tur_parca < 5:
        tur_parca += 1
        kalan = hedef_kelime - kelime()
        son_metin = " ".join(x["metin"] for x in s["sahneler"][-6:])
        ek = gemini([{"text": TURLER[tur].format(konu=konu) + f"""
Aşağıdaki senaryo yarım kaldı. Şimdiye kadar {len(s['sahneler'])} sahne yazıldı. Başlık: {s['baslik']}
Özet için son sahneler: {son_metin}
Tüm anlatım şu ana kadar: {' '.join(x['metin'] for x in s['sahneler'])[:12000]}
DEVAM ET: yaklaşık {min(kalan, 900)} kelime daha yaz ({max(8, min(kalan, 900) // 25)} sahne, her sahne 20-30 kelime).
{"Bu son parça: hikâyeyi tamamla, çözüm ve kapanış çağrısıyla bitir." if kalan <= 1000 else "Henüz bitirme, gerilimi artırarak sürdür."}
Aynı karakterler, aynı isimler. Her sahnede "metin" (Türkçe), "nesne", "arama", "gorsel" (bu üçü İNGİLİZCE, somut nesne/mekân; logo, abone düğmesi, mikrofon gibi soyut şeyler YOK).
SADECE JSON: {{"sahneler": [...]}}"""}])
        if not ek or not ek.get("sahneler"):
            break
        s["sahneler"] += [x for x in ek["sahneler"] if isinstance(x, dict) and x.get("metin")]
        print(f"Senaryo uzatıldı: {len(s['sahneler'])} sahne, {kelime()} kelime")
        json.dump(s, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    birlesik = []
    for x in [x for x in s["sahneler"] if isinstance(x, dict) and x.get("metin")]:
        if birlesik and not hazir and len(birlesik[-1]["metin"].split()) < 20:  # hazır senaryoda sahneler bilerek kısa: birleştirme (resim/bölüm kayar)
            birlesik[-1]["metin"] += " " + x["metin"]
        else:
            birlesik.append(dict(x))
    s["sahneler"] = birlesik
    for x in s["sahneler"]:
        x.setdefault("nesne", (x.get("gorsel") or x.get("arama") or "cinematic scene")[:60])
        x.setdefault("gorsel", x["nesne"])
    global TUR_AKTIF
    TUR_AKTIF = tur
    print(s["baslik"], "|", len(s["sahneler"]), "sahne |", kelime(), "kelime")

    SES_KULLANILAN = sesleri_hazirla(s["sahneler"])
    parcalar, ass, zaman, eksik, baslangic = [], [], 0.0, [], {}
    onceki_src = None
    tekrar = []
    for i, sc in enumerate(s["sahneler"], 1):
        print(f"Sahne {i}: {sc['nesne']}")
        src = sahne_resmi(sc, tur, i)
        if not src and CIZIM_KAPALI["cf"] and os.environ.get("KOTA_DUR") == "1":
            # 25 Ara 2026: hak yarıda biterse video zayıf çizimle tamamlanmaz. Çizilenler önbellekte kalır, iş ertesi sabah sürer.
            open(os.path.join(CIKTI, "kota_bitti"), "w").close()
            raise SystemExit(f"KOTA: Cloudflare günlük hakkı {i}. sahnede bitti; çizilenler saklandı, yarın 07.05'ten sonra kaldığı yerden sürer")
        if not src and not onceki_src and UYKU:      # ilk sahnenin çizimi yoksa anlatım kaybolmasın: sakin, koyu bir zemin
            src = os.path.join(CIKTI, "zemin.jpg")
            calistir("-f", "lavfi", "-i", "color=c=0x1b1410:s=1920x1080", "-vf", "noise=alls=6:allf=t,vignette=PI/3.2",
                     "-frames:v", "1", "-q:v", "3", src)
            print(f"Sahne {i}: resim yok, sade zemin")
        if not src and onceki_src:  # resim bulunamazsa sahneyi atlama (anlatım kopar): önceki resimle devam et
            print(f"Sahne {i}: resim yok, önceki resim kullanılıyor")
            src = onceki_src
            tekrar.append(i)
        if not src:
            eksik.append(i)
            continue
        onceki_src = src
        img = os.path.join(CIKTI, f"k_{i:03d}.jpg")
        if not os.path.exists(img):
            kadraj(src, img)
        mp3 = os.path.join(CIKTI, f"s_{i:03d}.mp3")
        bosluk = 1.4 if UYKU else 0.6
        d = sure(mp3) + bosluk
        out = os.path.join(CIKTI, f"p_{i:03d}.mp4")
        kare = int(d * FPS) + 2      # 25 Ara 2026: tam eşit olunca zoompan son karede başa sarıyor, sahne sonunda bir karelik sıçrama oluyordu
        adim, tavan, kay = (0.00022, 1.07, 0.1) if UYKU else (0.0005, 1.12, 0.25)
        yon = [f"zoom+{adim}", f"zoom+{adim}", f"{tavan - 0.02:.2f}-{adim}*on"][i % 3]
        x = ["iw/2-(iw/zoom/2)", f"iw/2-(iw/zoom/2)+on*{kay}", f"iw/2-(iw/zoom/2)-on*{kay}"][i % 3]
        renk = ",eq=brightness=-0.05:saturation=0.82:gamma_r=1.04,vignette=PI/5" if UYKU else ""
        calistir("-loop", "1", "-i", img, "-i", mp3, "-filter_complex",
                 f"[0:v]zoompan=z='min(max({yon},1.0),{tavan})':x='{x}':y='ih/2-(ih/zoom/2)':"
                 f"d={kare}:s={W}x{H}:fps={FPS}{renk},format=yuv420p[v];[1:a]apad=pad_dur={bosluk}[a]",
                 "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", out)
        for a, b, p in ([] if UYKU else altyazi_parcala(sc["metin"], zaman + 0.1, zaman + d - 0.5)):
            ass.append(f"Dialogue: 0,{ass_zaman(a)},{ass_zaman(b)},Alt,,0,0,0,,{p}")
        baslangic[i] = zaman
        zaman += d
        parcalar.append(out)
    if eksik:
        print("Resmi bulunamayan sahneler (atlandı):", eksik)
    if len(tekrar) > max(2, len(s["sahneler"]) * 0.05):
        sys.exit(f"Çok fazla sahnede önceki resim tekrar ediyor ({len(tekrar)}: {tekrar}) — çizim kotası bitmiş olabilir, video durduruldu")
    if len(eksik) > len(s["sahneler"]) * 0.2:
        sys.exit(f"Çok fazla eksik resim ({len(eksik)}) — video kalitesiz olur, durduruldu")

    liste = os.path.join(CIKTI, "liste.txt")
    open(liste, "w").writelines(f"file '{p}'\n" for p in parcalar)
    govde = os.path.join(CIKTI, "govde.mp4")
    calistir("-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", govde)
    ass_yol = os.path.join(CIKTI, "alt.ass")
    open(ass_yol, "w", encoding="utf-8").write(
        f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding\n"
        "Style: Alt,Inter,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,160,160,60,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ass) + "\n")
    sys.path.insert(0, KOK)
    import muzik
    bpm = 54 if UYKU else {"tarih": 72, "dedektif": 64, "hikaye": 80}[tur]
    m = muzik.uret(sure(govde), os.path.join(CIKTI, "muzik.wav"), bpm=bpm, tohum=len(konu))
    ad = re.sub(r"[^A-Za-z0-9]+", "_", s["baslik"].translate(str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")))[:50]
    son = os.path.join(CIKTI, f"Uzun_{ad}.mp4")
    calistir("-i", govde, "-i", m, "-filter_complex",
             (f"[0:v]fade=t=in:d=2,fade=t=out:st={max(0, sure(govde) - 2.5):.2f}:d=2.5[v];[1:a]volume=0.06[m];"
              f"[0:a][m]amix=inputs=2:normalize=0:duration=first,afade=t=in:d=2,"
              f"afade=t=out:st={max(0, sure(govde) - 2.5):.2f}:d=2.5,alimiter=limit=0.9[a]") if UYKU else
             (f"[0:v]ass={ass_yol}[v];[1:a]volume=0.09[m];[0:a][m]amix=inputs=2:normalize=0:duration=first,"
              f"alimiter=limit=0.95[a]"), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", son)
    toplam = sure(son)
    print(f"Hazır: {son} ({toplam / 60:.1f} dk)")

    # Kapak: ilk sahnenin resmi + 3 kelime
    kapak_yol = os.path.join(CIKTI, "kapak.jpg")
    ilk = s.get("kapak_sahne") if s.get("kapak_sahne") in baslangic else next(iter(baslangic))
    if not resimli_kapak(s, tur, kapak_yol):
        kapak(os.path.join(CIKTI, f"k_{ilk:03d}.jpg"), s.get("kapak_yazi", s["baslik"][:20]), kapak_yol, tur)
        kapak_hazir = False
    else:
        kapak_hazir = True

    # Açıklama: kanca + bölümler + kaynaklar
    bolum = []
    for b in s.get("bolumler", []):
        t = baslangic.get(int(b.get("sahne", 0)))
        if t is not None:
            bolum.append(f"{int(t // 60):02d}:{int(t % 60):02d} {b['ad']}")
    if bolum and not bolum[0].startswith("00:00"):
        bolum.insert(0, "00:00 Giriş")
    aciklama = s.get("aciklama", "")
    if len(bolum) >= 3:
        aciklama += "\n\n📌 Bölümler\n" + "\n".join(bolum)
    if KAYNAKCA:
        aciklama += "\n\n🖼 Görseller (Wikimedia Commons, özgür lisans):\n" + "\n".join(KAYNAKCA[:40])
    aciklama += "\n\nAnlatım yapay zekâ seslendirmesidir; senaryo ve kurgu kanal ekibimize aittir."
    json.dump({"video": son, "kapak": kapak_yol, "kapak_hazir": kapak_hazir, "baslik": s["baslik"], "aciklama": aciklama,
               "etiketler": s.get("etiketler", []), "tur": tur, "sure_dk": round(toplam / 60, 1)},
              open(os.path.join(CIKTI, "yayin.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if TOKEN and not UYKU:   # uyku bölümleri tek tek gönderilmez; birleşik video uyku_derle.py'den gider
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendPhoto", timeout=120,
                      data={"chat_id": CHAT, "caption": f"🖼 Kapak: {s['baslik']}"},
                      files={"photo": open(kapak_yol, "rb")})
        tg = os.path.join(CIKTI, "telegram.mp4")
        hk = int(44 * 8 * 1024 / max(toplam, 1)) - 100
        calistir("-i", son, "-vf", "scale=854:480", "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{max(hk, 250)}k",
                 "-maxrate", f"{max(hk, 250)}k", "-bufsize", "2M", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", tg)
        try:
          with open(tg, "rb") as f:
            print(requests.post(f"https://api.telegram.org/bot{TOKEN}/sendVideo", timeout=900,
                                data={"chat_id": CHAT, "supports_streaming": "true",
                                      "caption": f"🎞 PİLOT [{tur}] ({'senin sesin' if SES_KULLANILAN == 'klon' else 'senin ücretsiz klon sesin' if SES_KULLANILAN == 'ucretsiz' else 'Ahmet sesi'}): {s['baslik']} · {toplam / 60:.1f} dk"},
                                files={"video": f}).json().get("ok"))
        except Exception as e:
            print("Telegram video gönderilemedi (önemsiz):", str(e)[:120])


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 10, sys.argv[3] if len(sys.argv) > 3 else "tarih")
