# Ücretsiz çizim servisleri (1 Ara 2026): AI Horde (gönüllü GPU ağı) + GitHub makinesinde yerel çizim.
# belgesel.py bunları Cloudflare'in yedeği olarak kullanır; sıra CIZIM_SIRA ile iş/kanal başına ayarlanır.
#   CIZIM_SIRA="cf,horde,yerel"   (varsayılan)  → günlük kısa/belgesel: önce kaliteli FLUX (Cloudflare)
#   CIZIM_SIRA="horde,yerel,cf"                 → uyku belgeseli: Cloudflare kotası günlük işlere kalsın
import os, re, subprocess, time

import requests

HORDE = "https://aihorde.net/api/v2"
HORDE_KEY = os.environ.get("HORDE_KEY", "").strip() or "0000000000"   # anonim anahtar: ücretsiz, düşük öncelik
AJAN = "dukkantv-reklam-fabrikasi:1.0:dukkan.tvstudio@gmail.com"
# Ticari kullanıma izin veren (OpenRAIL / Apache) iyi SDXL/FLUX modelleri; çalışan işçisi olan ilk ikisi istenir
HORDE_MODELLER = ["AlbedoBase XL (SDXL)", "Juggernaut XL", "ICBINP XL", "Flux.1-Schnell fp8 (Compact)",
                  "DreamShaper XL", "SDXL 1.0"]
KAPALI = {"horde": False, "yerel": False}
HORDE_ASIM = [0]   # üst üste zaman aşımı sayısı: 2 olunca bu çalıştırmada Horde kapanır (beklemekle vakit kaybolmasın)
_model_sec = None
OLCU = [(1024, 576, 20), (832, 448, 16), (704, 384, 14)]   # (en, boy, adım): 403 gelirse sıradakine iner


def donem(c):
    """25 Ara 2026: tarifte başlık yazmayınca çizim servisi Osmanlı askerine Roma miğferi ya da silindir şapka, padişaha Avrupa tacı
    giydiriyordu (Kafes videosu). Yalnız olumlu tarif eklenir; "no crown" gibi yasaklar o şeyi çağırabiliyor."""
    c = c.lower()
    if not re.search(r"ottoman|sultan|pasha|vizier|janissar", c): return ""
    if re.search(r"\bfez|nineteenth|19th|twentieth|20th", c): return " Men wear flat-topped cylindrical red fez hats with a black tassel and dark buttoned coats."
    n = ""
    if re.search(r"janissar|soldier|guard|army|troop|officer|commander", c) and "felt" not in c: n += " Ottoman soldiers and guards wear long red kaftans and tall white felt janissary caps."
    if not re.search(r"turban|\bcaps?\b|\bhats?\b|hood|headdress", c) and re.search(r"\bm[ae]n\b|prince|sultan|pasha|vizier|soldier|guard|official|father|brother|\bboy", c): n += " Men wear large round wrapped turbans and long kaftans."
    return n


def _modeller():
    global _model_sec
    if _model_sec is None:
        try:
            r = requests.get(f"{HORDE}/status/models?type=image", timeout=30, headers={"Client-Agent": AJAN})
            canli = {m["name"]: m.get("count", 0) for m in r.json()}
            _model_sec = [m for m in HORDE_MODELLER if canli.get(m, 0) > 0][:3]
            print("AI Horde modelleri:", _model_sec or "uygun model yok")
        except Exception as e:
            print("AI Horde model listesi alınamadı:", str(e)[:100])
            _model_sec = []
    return _model_sec


def resim_horde(prompt, hedef, tohum, bekle_dk=int(os.environ.get("HORDE_BEKLE_DK", "8"))):
    """AI Horde ile 1024x576 çizer (16:9), sonra 1920 genişliğe büyütülür. Kuyruk uzunsa bekle_dk kadar bekler."""
    if KAPALI["horde"]:
        return False
    modeller = _modeller()
    if not modeller:
        return False
    flux = any("Flux" in m for m in modeller[:1])
    w_, h_, adim = OLCU[0]
    govde = {"prompt": prompt[:1000] + " ### text, letters, watermark, signature, blurry, deformed",
             "params": {"width": w_, "height": h_, "steps": 6 if flux else adim, "n": 1,
                        "cfg_scale": 1 if flux else 6, "sampler_name": "k_euler" if flux else "k_euler_a",
                        "karras": not flux, "seed": str(tohum)},
             "models": modeller, "nsfw": False, "censor_nsfw": True, "r2": True, "slow_workers": True,
             "shared": False}
    try:
        r = requests.post(f"{HORDE}/generate/async", json=govde, timeout=60,
                          headers={"apikey": HORDE_KEY, "Client-Agent": AJAN})
        if r.status_code not in (200, 202):
            print("AI Horde", r.status_code, r.text[:200])
            # 24 Ara 2026: yoğun saatte üyeliksiz istekte iş büyüklüğü sınırlı → bir kez daha küçük boyla dene
            if r.status_code == 403 and "kudos" in r.text.lower() and len(OLCU) > 1:
                OLCU.pop(0)
                return resim_horde(prompt, hedef, tohum, bekle_dk)
            if r.status_code in (401, 403) or "kudos" in r.text.lower():
                KAPALI["horde"] = True
                print("AI Horde bu çalıştırmada kapatıldı")
            return False
        iid = r.json()["id"]
        son = time.time() + bekle_dk * 60
        while time.time() < son:
            time.sleep(8)
            c = requests.get(f"{HORDE}/generate/check/{iid}", timeout=30, headers={"Client-Agent": AJAN}).json()
            if c.get("faulted") or c.get("is_possible") is False:
                print("AI Horde iş yapılamadı:", c)
                break
            if c.get("done"):
                s = requests.get(f"{HORDE}/generate/status/{iid}", timeout=60, headers={"Client-Agent": AJAN}).json()
                g = (s.get("generations") or [{}])[0]
                if g.get("censored") or not g.get("img"):
                    print("AI Horde boş/sansürlü sonuç")
                    return False
                ham = hedef + ".horde.webp"
                open(ham, "wb").write(requests.get(g["img"], timeout=120).content)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-vf",
                                "scale=1920:-2:flags=lanczos,unsharp=5:5:0.6", "-q:v", "2", "-f", "image2", hedef],
                               check=True)
                HORDE_ASIM[0] = 0
                print(f"   AI Horde çizdi ({g.get('model')}, işçi: {g.get('worker_name', '?')[:30]})")
                return True
        requests.delete(f"{HORDE}/generate/status/{iid}", timeout=30, headers={"Client-Agent": AJAN})
        print("AI Horde zaman aşımı (kuyruk uzun)")
        HORDE_ASIM[0] += 1
        if HORDE_ASIM[0] >= 2:
            KAPALI["horde"] = True
            print("AI Horde üst üste 2 kez yetişmedi — bu çalıştırmada kapatıldı")
    except Exception as e:
        print("AI Horde hata:", str(e)[:150])
    return False


_sunucu = None


def resim_yerel(prompt, hedef, tohum):
    """GitHub makinesinde (CPU) SD 1.5 + LCM ile 768x432 çizer, 1920'ye büyütür. Kütüphaneler ayrı sanal ortamda
    (YEREL_PY), chatterbox'ın transformers sürümüyle çakışmasın diye; model bir kez yüklenir (yerel_ciz.py sunucusu)."""
    global _sunucu
    py = os.environ.get("YEREL_PY", "").strip()
    if KAPALI["yerel"]:
        return False
    if not py or not os.path.exists(py):
        KAPALI["yerel"] = True
        print("Yerel çizim ortamı yok (YEREL_PY) — atlanıyor")
        return False
    import json
    try:
        if _sunucu is None:
            _sunucu = subprocess.Popen([py, os.path.join(os.path.dirname(os.path.abspath(__file__)), "yerel_ciz.py")],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
            ilk = _sunucu.stdout.readline()
            if not ilk:
                raise RuntimeError("yerel çizim sunucusu açılamadı")
            print("   Yerel çizici hazır:", ilk.strip())
        t0 = time.time()
        ham = hedef + ".yerel.png"
        _sunucu.stdin.write(json.dumps({"prompt": prompt, "hedef": ham, "tohum": int(tohum)}) + "\n")
        _sunucu.stdin.flush()
        c = json.loads(_sunucu.stdout.readline() or "{}")
        if not c.get("ok"):
            print("Yerel çizim hata:", c.get("hata"))
            return False
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-vf",
                        "scale=1920:-2:flags=lanczos,unsharp=5:5:0.8", "-q:v", "2", "-f", "image2", hedef], check=True)
        print(f"   Yerel çizim ({time.time() - t0:.0f} sn)")
        return True
    except Exception as e:
        print("Yerel çizim hata:", str(e)[:200])
        KAPALI["yerel"] = True
    return False


def sira():
    return [s.strip() for s in os.environ.get("CIZIM_SIRA", "cf,horde,yerel").split(",") if s.strip()]
