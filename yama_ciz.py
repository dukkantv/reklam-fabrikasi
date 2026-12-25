"""Uzun videodaki kusurlu sahneler için yeni çizim adayları (25 Ara 2026). Cloudflare'in günlük hakkı bitince başka ücretsiz yollarla çizer.
İstek (şifreli): rapor/yama_istek.json → {"stil": "...", "olumsuz": "...", "sahneler": [{"ad": "s14", "tarif": "..."}], "tohum": [11, 22]}
Kullanım: python yama_ciz.py <hf|horde|sdxl> <parça no> <parça sayısı>  → /tmp/yama/yama-<ad>-<servis>-<tohum>.jpg"""
import json, os, subprocess, sys, time
KOK = os.path.dirname(os.path.abspath(__file__)); D = "/tmp/yama"; os.makedirs(D, exist_ok=True); W, H = 1344, 768


def hf(isler):
    """Hugging Face'in herkese açık FLUX.1-schnell sayfası (üyeliksiz, günlük küçük bir hak)."""
    from gradio_client import Client
    import shutil
    from PIL import Image
    for alan in ("black-forest-labs/FLUX.1-schnell", "Tongyi-MAI/Z-Image-Turbo", "mrfakename/Z-Image-Turbo"):
        try:
            c = Client(alan); api = c.view_api(return_format="dict")["named_endpoints"]; print(alan, "→", {k: [p["parameter_name"] for p in v["parameters"]] for k, v in api.items()}, flush=True)
        except Exception as e: print(alan, "açılmadı:", str(e)[:200], flush=True); continue
        uc = next((k for k in api if k in ("/infer", "/generate", "/generate_image", "/predict")), None)
        if not uc: continue
        P = [p["parameter_name"] for p in api[uc]["parameters"]]; hata = 0
        for ad, tarif, t in list(isler):
            d = {"prompt": tarif, "seed": t, "randomize_seed": False, "width": W, "height": H, "num_inference_steps": 4 if "schnell" in alan else 9}
            try:
                r = c.predict(**{k: v for k, v in d.items() if k in P}, api_name=uc); r = r[0] if isinstance(r, (list, tuple)) else r; r = r.get("path") if isinstance(r, dict) else r
                Image.open(r).convert("RGB").save(f"{D}/yama-{ad}-hf-{t}.jpg", quality=94); isler.remove((ad, tarif, t)); print("çizildi", ad, t, flush=True)
            except Exception as e:
                hata += 1; print("olmadı", ad, str(e)[:200], flush=True)
                if hata >= 2: break
        if not isler: return


def horde(isler):
    import cizim_servis as cs
    print("modeller:", cs._modeller())
    for ad, tarif, t in isler: cs.resim_horde(tarif, f"{D}/yama-{ad}-horde-{t}.jpg", t)


def sdxl(isler):
    """GitHub makinesinde DreamShaper XL Turbo (SDXL, OpenRAIL++): görsel başına birkaç dakika, sınırsız ve ücretsiz."""
    import gc, torch
    from diffusers import DPMSolverSinglestepScheduler, StableDiffusionXLPipeline
    torch.set_num_threads(os.cpu_count()); model = "Lykon/dreamshaper-xl-v2-turbo"; I = json.load(open(f"{KOK}/rapor/yama_istek.json", encoding="utf-8"))
    p = StableDiffusionXLPipeline.from_pretrained(model, unet=None, vae=None, torch_dtype=torch.float32, variant="fp16"); E = {}
    with torch.no_grad():
        for ad, tarif, t in isler:
            if ad not in E: E[ad] = p.encode_prompt(tarif, prompt_2=tarif, device="cpu", num_images_per_prompt=1, do_classifier_free_guidance=True, negative_prompt=I.get("olumsuz", ""))
    del p; gc.collect()
    p = StableDiffusionXLPipeline.from_pretrained(model, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, torch_dtype=torch.float32, variant="fp16")
    p.scheduler = DPMSolverSinglestepScheduler.from_config(p.scheduler.config, use_karras_sigmas=True); p.enable_vae_tiling()
    for ad, tarif, t in isler:
        t0 = time.time(); a, b, c, d = E[ad]
        im = p(prompt_embeds=a, negative_prompt_embeds=b, pooled_prompt_embeds=c, negative_pooled_prompt_embeds=d, num_inference_steps=7, guidance_scale=2.0, width=W, height=H, generator=torch.Generator("cpu").manual_seed(t)).images[0]
        im.save(f"{D}/yama-{ad}-sdxl-{t}.jpg", quality=94); print("çizildi", ad, t, f"{time.time() - t0:.0f} sn", flush=True); yukle(f"{D}/yama-{ad}-sdxl-{t}.jpg")


def yukle(y):
    subprocess.run([sys.executable, "kasa.py", "gh", "release", "upload", "kuyruk", y, "--clobber", "-R", os.environ["GITHUB_REPOSITORY"]], cwd=KOK)


def main():
    servis, no, kac = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = json.load(open(f"{KOK}/rapor/yama_istek.json", encoding="utf-8"))
    isler = [(s["ad"], f"{s['tarif']}, {I['stil']}", t) for t in I["tohum"] for s in I["sahneler"]][no::kac]; print(servis, len(isler), "çizim", flush=True)
    {"hf": hf, "horde": horde, "sdxl": sdxl}[servis](isler)
    if servis != "sdxl":
        for f in sorted(os.listdir(D)):
            if f.startswith("yama-") and f.endswith(".jpg"): yukle(f"{D}/{f}")


if __name__ == "__main__": main()
