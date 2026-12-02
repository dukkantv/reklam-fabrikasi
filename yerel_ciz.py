"""Yerel çizim sunucusu (ayrı sanal ortamda çalışır; chatterbox'ın kütüphane sürümleriyle çakışmasın diye).
stdin'den her satırda JSON {"prompt","hedef","tohum"} okur, PNG yazar, stdout'a {"ok":..} basar.
Model: SD 1.5 (CreativeML OpenRAIL-M) + LCM LoRA (OpenRAIL++) — ticari kullanım serbest."""
import json, os, sys, time

import torch
from diffusers import DiffusionPipeline, LCMScheduler

t0 = time.time()
boru = DiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float32,
                                         safety_checker=None, requires_safety_checker=False)
boru.scheduler = LCMScheduler.from_config(boru.scheduler.config)
boru.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
boru.fuse_lora()
torch.set_num_threads(os.cpu_count() or 4)
print(json.dumps({"hazir": round(time.time() - t0)}), flush=True)
for satir in sys.stdin:
    try:
        i = json.loads(satir)
        g = torch.Generator().manual_seed(int(i["tohum"]))
        im = boru(i["prompt"][:300], num_inference_steps=5, guidance_scale=1.0, width=768, height=432,
                  generator=g).images[0]
        im.save(i["hedef"])
        print(json.dumps({"ok": True}), flush=True)
    except Exception as e:
        print(json.dumps({"ok": False, "hata": str(e)[:200]}), flush=True)
