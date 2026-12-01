# Ücretsiz çizim servisleri (1 Ara 2026): AI Horde (gönüllü GPU ağı) + GitHub makinesinde yerel çizim.
# belgesel.py bunları Cloudflare'in yedeği olarak kullanır; sıra CIZIM_SIRA ile iş/kanal başına ayarlanır.
#   CIZIM_SIRA="cf,horde,yerel"   (varsayılan)  → günlük kısa/belgesel: önce kaliteli FLUX (Cloudflare)
#   CIZIM_SIRA="horde,yerel,cf"                 → uyku belgeseli: Cloudflare kotası günlük işlere kalsın
import os, subprocess, time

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
    govde = {"prompt": prompt[:1000] + " ### text, letters, watermark, signature, blurry, deformed",
             "params": {"width": 1024, "height": 576, "steps": 6 if flux else 28, "n": 1,
                        "cfg_scale": 1 if flux else 6, "sampler_name": "k_euler" if flux else "k_dpmpp_2m",
                        "karras": not flux, "seed": str(tohum)},
             "models": modeller, "nsfw": False, "censor_nsfw": True, "r2": True, "slow_workers": True,
             "shared": False}
    try:
        r = requests.post(f"{HORDE}/generate/async", json=govde, timeout=60,
                          headers={"apikey": HORDE_KEY, "Client-Agent": AJAN})
        if r.status_code not in (200, 202):
            print("AI Horde", r.status_code, r.text[:200])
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


_boru = None


def resim_yerel(prompt, hedef, tohum):
    """GitHub makinesinde (CPU) SD 1.5 + LCM LoRA ile 4 adımda 768x432 çizer, 1920'ye büyütür.
    Lisans: SD 1.5 CreativeML OpenRAIL-M, LCM LoRA OpenRAIL++ (ticari kullanım serbest). Kalite FLUX'tan düşük;
    son çaredir. Gerekli: pip install diffusers transformers accelerate peft torch(cpu)."""
    global _boru
    if KAPALI["yerel"]:
        return False
    try:
        import torch
        from diffusers import DiffusionPipeline, LCMScheduler
        if _boru is None:
            t0 = time.time()
            _boru = DiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5",
                                                      torch_dtype=torch.float32, safety_checker=None)
            _boru.scheduler = LCMScheduler.from_config(_boru.scheduler.config)
            _boru.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
            _boru.fuse_lora()
            torch.set_num_threads(os.cpu_count() or 4)
            print(f"   Yerel çizici hazır ({time.time() - t0:.0f} sn)")
        t0 = time.time()
        g = torch.Generator().manual_seed(int(tohum))
        im = _boru(prompt[:300], negative_prompt=None, num_inference_steps=5, guidance_scale=1.0,
                   width=768, height=432, generator=g).images[0]
        ham = hedef + ".yerel.png"
        im.save(ham)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ham, "-vf",
                        "scale=1920:-2:flags=lanczos,unsharp=5:5:0.8", "-q:v", "2", "-f", "image2", hedef], check=True)
        print(f"   Yerel çizim ({time.time() - t0:.0f} sn)")
        return True
    except ImportError:
        KAPALI["yerel"] = True
        print("Yerel çizim kütüphaneleri kurulu değil — atlanıyor")
    except Exception as e:
        print("Yerel çizim hata:", str(e)[:200])
    return False


def sira():
    return [s.strip() for s in os.environ.get("CIZIM_SIRA", "cf,horde,yerel").split(",") if s.strip()]
