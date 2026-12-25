"""Çizimleri GitHub makinelerinde hazırlar (25 Ara 2026). Cloudflare'in günlük ücretsiz hakkı (~170 çizim) uzun belgesele gidince
kısa videolar çizimsiz kalıyordu. DreamShaper XL Turbo (SDXL, OpenRAIL++) makine başına ~8 dk'da bir görsel çizer: ücretsiz, sınırsız,
Osmanlı kıyafetlerini Cloudflare'dekinden doğru çiziyor. İş akışı: cizim-makine.yml
  plan kare                → sıradaki Drama Bite hikâyeleri + Gizli Tarih kısaları için önbellekte olmayan çizimler
  plan senaryolar/x.json   → uzun belgeselin bütün sahneleri (hazır "resim"i olanlar hariç)
  ciz <no> <kaç>           → listenin bu makineye düşen kısmı → /tmp/makine/cikti
  topla                    → çizimleri cikti/kare klasörüne koyar (önbelleğe iş akışı kaydeder)"""
import ast, hashlib, json, os, re, sys, time
KOK = os.path.dirname(os.path.abspath(__file__)); D = "/tmp/makine"; C = D + "/cikti"; KARE = os.path.join(KOK, "cikti", "kare"); LISTE = D + "/liste.enc"
os.makedirs(C, exist_ok=True); oku = lambda y: json.load(open(os.path.join(KOK, y), encoding="utf-8")); md = lambda s: hashlib.md5(s.encode()).hexdigest()[:12]
YOK = "text, letters, watermark, signature, deformed hands, extra fingers, floating head, blurry, low quality"
YOK_TARIH = "modern clothes, crown, military cap, european uniform, " + YOK
YOK_CIZGI = "photograph, realistic photo, " + YOK
# senaryolardaki bu kalıplar kısa tarif sınırını (77 birim) boşa harcar
BOS = re.compile(r",?\s*\b(historically accurate|main figures? centered|head fully visible|no (modern|electric|text|faces?|fighting|people)[^,.]*|blank pages without readable text)\b", re.I)


def drama():
    """[(dosya, tarif)...] hikâye hikâye; adlar yeni_format/drama_mesaj.py ciz() ile aynı"""
    s = open(os.path.join(KOK, "yeni_format", "drama_mesaj.py"), encoding="utf-8").read(); S = {}
    for n in ast.parse(s).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("STIL", "STIL_FOTO"): S[n.targets[0].id] = ast.literal_eval(n.value)
    H = oku("yeni_format/mesaj_hikayeleri.json"); m = oku("yeni_format/durum.json").get("mesaj", 0); L = []
    for h in H[m:m + 4]:
        x = [(t, "STIL", f"3D animated family film still, stylized cartoon character: {t}, warm cinematic soft light, expressive face, main face large in the upper half, simple darker lower part") for t in (h.get("cizim"), h.get("cizim_son")) if t]
        x += [(t, "STIL_FOTO", f"3D animated film still, {t}, warm soft natural light, main subject centered") for t in (h.get("fotolar") or {}).values() if isinstance(t, str)]
        L.append([dict(dosya=f"ciz_{md(t + S[st] + '3b')}.jpg.kare.jpg", tarif=p, olumsuz=YOK_CIZGI, w=1024, h=1024) for t, st, p in x if not os.path.isfile(os.path.join(KOK, t))])
    return L


def tarih_kisa():
    from cizim_servis import donem
    d = oku("neolur/durum.json")["sira"]; B = oku("neolur/bolumler.json")["bolumler"]
    return [[dict(dosya=f"tablo_{md(s['cizim'])}.jpg.kare.jpg", tarif=f"historical oil painting of {s['cizim']}.{donem(s['cizim'])} Dramatic chiaroscuro light, rich deep colors, face in the upper half, dark lower part",
                  olumsuz=YOK_TARIH, w=1024, h=1024) for s in b["sahneler"] if s.get("cizim")] for b in B[d:d + 3]]


def belgesel(yol):
    from cizim_servis import donem
    return [dict(dosya=f"r_{i:03d}.jpg", tarif=f"historical oil painting of {BOS.sub('', s.get('gorsel') or s['nesne'])}.{donem(s['nesne'] + ' ' + (s.get('gorsel') or ''))} Dramatic chiaroscuro light, rich colors, museum quality",
                 olumsuz=YOK_TARIH, w=1344, h=768) for i, s in enumerate(oku(yol)["sahneler"], 1) if not s.get("resim")]


def plan(ne):
    import kasa
    if ne == "kare":
        a, b = drama(), tarih_kisa(); L = [x for i in range(max(len(a), len(b))) for g in (a, b) if i < len(g) for x in g[i]]; gor = set()
        L = [x for x in L if not (x["dosya"] in gor or gor.add(x["dosya"])) and not os.path.exists(os.path.join(KARE, x["dosya"]))][:int(os.environ.get("EN_COK") or 26)]
    else: L = belgesel(ne)
    n = min(len(L), int(os.environ.get("MAKINE") or 13)); json.dump(L, open(D + "/liste.json", "w", encoding="utf-8"), ensure_ascii=False); kasa.dosya_sifrele(D + "/liste.json", LISTE)
    print(len(L), "eksik çizim,", n, "makine"); open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(f"isler={json.dumps(list(range(n)))}\nkac={n}\n")


def ciz(no, kac):
    import gc, kasa, torch
    from diffusers import DPMSolverSinglestepScheduler, StableDiffusionXLPipeline as P
    kasa.dosya_coz(LISTE); L = json.load(open(LISTE, encoding="utf-8"))[no::kac]; print(len(L), "çizim", flush=True)
    torch.set_num_threads(os.cpu_count()); M = "Lykon/dreamshaper-xl-v2-turbo"; ort = dict(torch_dtype=torch.float32, variant="fp16")
    p = P.from_pretrained(M, unet=None, vae=None, **ort)
    with torch.no_grad(): E = [p.encode_prompt(x["tarif"], device="cpu", num_images_per_prompt=1, do_classifier_free_guidance=True, negative_prompt=x["olumsuz"]) for x in L]
    del p; gc.collect(); p = P.from_pretrained(M, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, **ort)
    p.scheduler = DPMSolverSinglestepScheduler.from_config(p.scheduler.config, use_karras_sigmas=True); p.vae.enable_tiling()
    for x, (a, b, c, d) in zip(L, E):
        t0 = time.time(); t = int(hashlib.md5(x["tarif"].encode()).hexdigest()[:6], 16) % 90000 + int(os.environ.get("TOHUM_EK") or 0)
        im = p(prompt_embeds=a, negative_prompt_embeds=b, pooled_prompt_embeds=c, negative_pooled_prompt_embeds=d, num_inference_steps=7, guidance_scale=2.0, width=x["w"], height=x["h"],
               generator=torch.Generator("cpu").manual_seed(t)).images[0]
        if x["w"] > x["h"]: im = im.crop((0, 0, x["w"], round(x["w"] * 9 / 16)))      # tam 16:9
        im.save(f"{C}/{x['dosya']}", quality=94, subsampling=0); print("çizildi", x["dosya"], f"{time.time() - t0:.0f} sn", flush=True)


def topla():
    import shutil
    os.makedirs(KARE, exist_ok=True); n = 0
    for f in os.listdir(C):
        if f.endswith(".kare.jpg") and os.path.getsize(f"{C}/{f}") > 15000: shutil.copy(f"{C}/{f}", KARE); n += 1
    print(n, "çizim önbelleğe eklendi; toplam", len([f for f in os.listdir(KARE) if f.endswith(".kare.jpg")]))


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "plan": plan(sys.argv[2])
    if k == "ciz": ciz(int(sys.argv[2]), int(sys.argv[3]))
    if k == "topla": topla()
