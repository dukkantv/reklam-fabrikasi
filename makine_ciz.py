"""Çizimleri GitHub makinelerinde hazırlar (25 Ara 2026). Cloudflare'in günlük ücretsiz hakkı (~170 çizim) uzun belgesele gidince
kısa videolar çizimsiz kalıyordu. DreamShaper XL Turbo (SDXL, OpenRAIL++) makine başına ~8 dk'da bir görsel çizer: ücretsiz, sınırsız,
Osmanlı kıyafetlerini Cloudflare'dekinden doğru çiziyor. İş akışı: cizim-makine.yml
  plan kare                → sıradaki Drama Bite hikâyeleri + Gizli Tarih kısaları için önbellekte olmayan çizimler
  plan senaryolar/x.json   → uzun belgeselin eksik sahneleri (virgülle birden çok; YENIDEN="5,7" yalnız o sahneler)
  ciz <no> <kaç>           → listenin bu makineye düşen kısmı → /tmp/makine/cikti
  topla                    → çizimleri cikti/kare ya da cikti/onbellek klasörüne koyar (önbelleğe iş akışı kaydeder)"""
import ast, hashlib, json, os, re, sys, time
KOK = os.path.dirname(os.path.abspath(__file__)); D = "/tmp/makine"; C = D + "/cikti"; KARE = os.path.join(KOK, "cikti", "kare"); ONBELLEK = os.path.join(KOK, "cikti", "onbellek"); LISTE = D + "/liste.enc"
os.makedirs(C, exist_ok=True); oku = lambda y: json.load(open(os.path.join(KOK, y), encoding="utf-8")); md = lambda s: hashlib.md5(s.encode()).hexdigest()[:12]
YOK = "text, letters, watermark, signature, deformed hands, extra fingers, floating head, blurry, low quality"
# 2 Oca 2027: senaryodaki "NO electric lights" gibi yasaklar tarif kısalsın diye atılıyordu ama buraya eklenmemişti (Topkapı belgeselinde ampul, elektrik direği, fabrika bacası çıktı)
YOK_TARIH = ("light bulb, electric lamp, street lamp, power lines, pylon, factory, kerosene lantern, modern furniture, suit, hat, guitar, "
             "crucifix, monk, knight armor, modern clothes, crown, european uniform, " + YOK)
YOK_CIZGI = "photograph, realistic photo, " + YOK
# senaryolardaki bu kalıplar kısa tarif sınırını (77 birim) boşa harcar
BOS = re.compile(r",?\s*\b(historically accurate|main figures? centered|head fully visible|blank pages without readable text|oil painting still life)\b|,\s*(absolutely )?no\s+[^,.]*", re.I)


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


def belgesel(yollar):
    """uzun belgesel sahneleri; dosya adı belgesel.py ciz() önbellek anahtarıyla aynı, bu yüzden hem günlük belgesel hem uyku belgeseli hazır bulur"""
    import belgesel as B
    from cizim_servis import donem
    anahtar = lambda s, t: hashlib.sha1(f"{s['nesne']} clearly visible as the main subject. {s['gorsel']}. {B.STILLER['tarih']}. {B.ORTAK}|{t}".encode()).hexdigest()[:20]; L = []
    for yol in yollar.split(","):
        ad = os.path.splitext(os.path.basename(yol.strip()))[0]; S = oku(yol.strip())["sahneler"]; yeni = set(int(x) for x in re.findall(r"\d+", os.environ.get("YENIDEN", ""))); n = 0
        for i, s in enumerate(S, 1):
            s.setdefault("nesne", (s.get("gorsel") or s.get("arama") or "cinematic scene")[:60]); s.setdefault("gorsel", s["nesne"])
            if s.get("resim") or (yeni and i not in yeni): continue
            hazir = [os.path.join(ONBELLEK, anahtar(s, t) + ".jpg") for t in range(1001, 1160)]
            if not yeni and any(os.path.exists(y) and os.path.getsize(y) > 15000 and B.iyi_cizim(y) for y in hazir): continue
            n += 1; L.append(dict(dosya=anahtar(s, 1000 + i) + ".jpg", etiket=f"{ad} {i}", olumsuz=YOK_TARIH, w=1344, h=768,
                                  tarif=f"historical oil painting of {BOS.sub('', s['gorsel'])}.{donem(s['nesne'] + ' ' + s['gorsel'])} Dramatic chiaroscuro light, rich colors, museum quality"))
        print(ad, len(S), "sahne,", n, "eksik")
    return L


def plan(ne):
    import kasa
    if ne == "kare":
        a, b = drama(), tarih_kisa(); L = [x for i in range(max(len(a), len(b))) for g in (a, b) if i < len(g) for x in g[i]]; gor = set()
        L = [x for x in L if not (x["dosya"] in gor or gor.add(x["dosya"])) and not os.path.exists(os.path.join(KARE, x["dosya"]))][:int(os.environ.get("EN_COK") or 26)]
    else: L = belgesel(ne)
    L = L[:int(os.environ.get("EN_COK") or 26)]
    n = min(len(L), int(os.environ.get("MAKINE") or 13)); json.dump(L, open(D + "/liste.json", "w", encoding="utf-8"), ensure_ascii=False); kasa.dosya_sifrele(D + "/liste.json", LISTE)
    print(len(L), "eksik çizim,", n, "makine"); open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(f"isler={json.dumps(list(range(n)))}\nkac={n}\nsure={-(-len(L) // max(1, n)) * 13 + 15}\n")      # sure: bir makineye verilen dakika


def ciz(no, kac):
    import gc, kasa, torch
    from diffusers import DPMSolverSinglestepScheduler, StableDiffusionXLPipeline as P, UNet2DConditionModel
    kasa.dosya_coz(LISTE); L = json.load(open(LISTE, encoding="utf-8"))[no::kac]; torch.set_num_threads(os.cpu_count()); M = "Lykon/dreamshaper-xl-v2-turbo"
    # GitHub makinelerinin işlemcisi değişiyor: bf16 bilende yarı bellek ve ~2 kat hız; bilmeyende tam hassasiyet
    bf = bool(re.search(r"avx512_bf16|amx_bf16", open("/proc/cpuinfo").read())); tur = torch.bfloat16 if bf else torch.float32; print(len(L), "çizim ·", "bf16" if bf else "fp32", flush=True)
    p = P.from_pretrained(M, unet=None, vae=None, torch_dtype=torch.float32, variant="fp16")
    with torch.no_grad(): E = [[t.to(tur) for t in p.encode_prompt(x["tarif"], device="cpu", num_images_per_prompt=1, do_classifier_free_guidance=True, negative_prompt=x["olumsuz"])] for x in L]
    del p; gc.collect(); u = UNet2DConditionModel.from_pretrained(M, subfolder="unet", variant="fp16", torch_dtype=tur, low_cpu_mem_usage=True)
    p = P.from_pretrained(M, unet=u, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, torch_dtype=torch.float32, variant="fp16")
    p.scheduler = DPMSolverSinglestepScheduler.from_config(p.scheduler.config, use_karras_sigmas=True); p.vae.enable_tiling(); p.unet.to(tur)
    try: p.enable_attention_slicing()
    except Exception as e: print("dikkat dilimleme yok:", str(e)[:80])
    for x, (a, b, c, d) in zip(L, E):
        t0 = time.time(); t = int(hashlib.md5(x["tarif"].encode()).hexdigest()[:6], 16) % 90000 + int(os.environ.get("TOHUM_EK") or 0)
        z = p(prompt_embeds=a, negative_prompt_embeds=b, pooled_prompt_embeds=c, negative_pooled_prompt_embeds=d, num_inference_steps=7, guidance_scale=2.0, width=x["w"], height=x["h"],
              generator=torch.Generator("cpu").manual_seed(t), output_type="latent").images
        with torch.no_grad(): im = p.image_processor.postprocess(p.vae.decode(z.to(torch.float32) / p.vae.config.scaling_factor, return_dict=False)[0], output_type="pil")[0]
        if x["w"] > x["h"]: im = im.crop((0, 0, x["w"], round(x["w"] * 9 / 16)))      # tam 16:9
        im.save(f"{C}/{x['dosya']}", quality=94, subsampling=0); print("çizildi", x["dosya"], f"{time.time() - t0:.0f} sn", flush=True)


def topla():
    """çizimleri önbellek klasörlerine koyar; Claude baksın diye küçük önizleme sayfaları yapar (iş akışı belgesel_deneme/makine-kare ve makine-uzun klasörlerine koyar)"""
    import kasa, shutil
    from PIL import Image, ImageDraw
    os.makedirs(KARE, exist_ok=True); os.makedirs(ONBELLEK, exist_ok=True); kasa.dosya_coz(LISTE); L = [x for x in json.load(open(LISTE, encoding="utf-8")) if os.path.exists(f"{C}/{x['dosya']}") and os.path.getsize(f"{C}/{x['dosya']}") > 15000]
    for x in L:
        k = x["dosya"].endswith(".kare.jpg"); shutil.copy(f"{C}/{x['dosya']}", KARE if k else ONBELLEK)
        if not k: open(os.path.join(ONBELLEK, x["dosya"][:-4] + ".cf"), "w").close()      # "iyi çizim" işareti: belgesel.py yeniden çizmez
    O = "/tmp/makine/onizleme"; shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
    buyuk = len(L) <= 18; kac, sat = (9, 3) if buyuk else (20, 5)      # az çizimde büyük önizleme: yüz ve kıyafet seçilsin
    for n in range(0, len(L), kac):
        P = L[n:n + kac]; b = 640 if buyuk else 320; h = round(b * P[0]["h"] / P[0]["w"]); s = Image.new("RGB", (sat * b, -(-len(P) // sat) * h))
        for j, x in enumerate(P):
            im = Image.open(f"{C}/{x['dosya']}").convert("RGB").resize((b, h)); d = ImageDraw.Draw(im); y = x.get("etiket") or x["dosya"][:18]; d.rectangle((0, 0, 7 * len(y) + 6, 14), fill=(0, 0, 0)); d.text((3, 2), y, fill=(255, 255, 0)); s.paste(im, ((j % sat) * b, (j // sat) * h))
        s.save(f"{O}/sayfa_{n // kac + 1:02d}.jpg", quality=86)
    print(len(L), "çizim önbelleğe eklendi")


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "plan": plan(sys.argv[2])
    if k == "ciz": ciz(int(sys.argv[2]), int(sys.argv[3]))
    if k == "topla": topla()
