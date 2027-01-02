# Gizli Tarih Dosyası — haftalık "Uyku Modu" belgeseli (30–60 dk). 1 Ara 2026, Levent'in isteği.
# Kanalın yayınlanmış belgesel senaryolarını (senaryolar/*.json) sakin bir "tek parça" gece belgeseline dönüştürür:
# kanca/abone çağrıları çıkarılır, yumuşak açılış + bölüm geçişleri + kapanış eklenir, bölümler belgesel.py ile
# BELGESEL_UYKU=1 modunda ayrı işlerde (paralel) üretilir, sonra birleştirilir.
# 1 Oca 2027: artık her belgesel SIFIRDAN yazılmış TEK konu: senaryolar/uyku-<konu>.json ("uyku_tek": true, "bolumler": [{sahne, ad}], sahneler).
# Haftalık iş yalnız yeni böyle bir senaryo varsa çalışır; eski belgeselleri birleştirme yalnız elle "senaryolar" yazılırsa yapılır
# (izleyici aynı hikâyeyi yeniden görüyordu; YouTube da tekrar kullanılan içeriği para kazanmada eler).
#   python uyku_derle.py plan          → cikti/uyku/plan.json + GitHub matris çıktısı (bolumler=[1,2,..])
#   python uyku_derle.py bolum N       → senaryolar/_uyku_bolum.json (N. bölümün temizlenmiş senaryosu)
#   python uyku_derle.py birlestir     → bölüm videolarını birleştirir, kapak/açıklama/yayin.json hazırlar
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
SEN = os.path.join(KOK, "senaryolar")
CIKTI = os.path.join(KOK, "cikti", "uyku")
KULLANILAN = os.path.join(SEN, "uyku_kullanilan.json")
HEDEF_KELIME, EN_AZ_KELIME, EN_COK_BOLUM = 3300, 2400, 6
OSMANLI = ("osmanlı", "padişah", "sultan", "kanuni", "fatih", "patrona", "topkapı", "kaşıkçı", "piri reis", "sadrazam",
           "saray", "yeniçeri", "lale devri")
CAGRI = re.compile(r"(abone|yorumlara|yorumda|beğen|bu videoda|videonun sonunda|kanalımız|takipte kal|takip et|görüşmek üzere|dosyası'nda buluş|"
                   r"sonraki dosya|sonraki video|başka bir video|ayrı bir video)", re.I)


def _cumleler(metin):
    return [c for c in re.split(r"(?<=[.!?…])\s+", metin.strip()) if c]


def temizle(sahneler):
    """Kanca/çağrı cümlelerini atar; boş kalan sahneyi siler."""
    out = []
    for sc in sahneler:
        if not isinstance(sc, dict) or not sc.get("metin"):
            continue
        kalan = [c for c in _cumleler(sc["metin"]) if not CAGRI.search(c) and not c.lower().startswith("sence")]
        if kalan:
            out.append(dict(sc, metin=" ".join(kalan)))
    return out


def ad(baslik):
    b = re.sub(r"\s*[|#].*$", "", baslik).strip()
    b = b.split(":")[0].strip()
    return b


def kullanilanlar(haric=()):
    return [x for x in (json.load(open(KULLANILAN, encoding="utf-8")) if os.path.exists(KULLANILAN) else []) if x not in haric]


def adaylar(elle=()):
    kullanilan = set(kullanilanlar(elle))
    out = []
    for f in sorted(glob.glob(os.path.join(SEN, "*.json"))):
        isim = os.path.basename(f)
        if isim.startswith("_") or isim.startswith("uyku") or isim in kullanilan or (elle and isim not in elle):
            continue
        try:
            s = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(s, dict) or not s.get("sahneler") or "katil" in s.get("baslik", "").lower():
            continue
        if s.get("tur") not in (None, "tarih"):
            continue
        metin = " ".join(x.get("metin", "") for x in s["sahneler"] if isinstance(x, dict))
        yil = re.search(r"\b(1[0-9]{3})\b", s["baslik"]) or re.search(r"\b(1[0-9]{3})\b", metin)
        konu = (s.get("baslik", "") + " " + " ".join(s.get("etiketler", []))).lower()
        out.append({"dosya": isim, "baslik": s["baslik"], "ad": ad(s["baslik"]),
                    "kelime": sum(len(x["metin"].split()) for x in temizle(s["sahneler"])),
                    "yil": int(yil.group(1)) if yil else 9999,
                    "grup": "osmanli" if any(k in konu for k in OSMANLI) else "gizem"})
    return out


def tek_konular():
    """Henüz yayına hazırlanmamış, sıfırdan yazılmış tek konulu uyku senaryoları (dosya adları, eskiden yeniye)."""
    kul, out = set(kullanilanlar()), []
    for f in sorted(glob.glob(os.path.join(SEN, "uyku-*.json"))):
        s = json.load(open(f, encoding="utf-8"))
        if s.get("uyku_tek") and os.path.basename(f) not in kul:
            out.append((s.get("yazildi", ""), os.path.basename(f)))
    return [x for _, x in sorted(out)]


def tek_plan(dosya):
    """Tek senaryoyu kendi bölümlerine ayırır; her bölüm ayrı işte üretilir."""
    s = json.load(open(os.path.join(SEN, dosya), encoding="utf-8"))
    b = s["bolumler"]; L = []
    for i, x in enumerate(b):
        bas, son = x["sahne"] - 1, (b[i + 1]["sahne"] - 1 if i + 1 < len(b) else len(s["sahneler"]))
        L.append({"dosya": dosya, "ad": x["ad"], "bas": bas, "son": son,
                  "kelime": sum(len(y["metin"].split()) for y in s["sahneler"][bas:son])})
    return {"no": len(kullanilanlar()) + 1, "ana": os.environ.get("UYKU_BASLIK", "").strip() or s["baslik"], "tek": True,
            "osmanli": bool(s.get("osmanli", True)), "bolumler": L, "kelime": sum(x["kelime"] for x in L), "tarih": dt.date.today().isoformat()}


def _bu_hafta_var(ana=None):
    """Yayın kuyruğunda henüz yayınlanmamış bir uyku belgeseli varsa adı (çift video olmasın). Tek konulu belgeselde yalnız AYNI ad sayılır:
    haftalık görev gelecek haftanınkini bu haftanınki yayınlanmadan hazırlayabilir (1 Oca 2027)."""
    import glob
    simdi = dt.datetime.now(dt.timezone.utc)
    for f in glob.glob(os.path.join(KOK, "kuyruk", "*.json")):
        try:
            k = json.load(open(f, encoding="utf-8"))
            if "Uyku İçin" in k.get("baslik", "") and k.get("durum") != "iptal" and (not ana or k["baslik"].startswith(ana + " |")) and \
                    dt.datetime.fromisoformat(k.get("yayin") or k.get("sabit_yayin") or "2000-01-01T00:00:00+00:00") > simdi:
                return k["baslik"]
        except Exception:
            continue
    return None


BASLIKLAR = {True: ["Osmanlı'nın Saklanan Sırları", "Osmanlı Sarayının Gizli Hikâyeleri", "Padişahların Bilinmeyen Anları", "Topkapı'da Sessiz Bir Gece",
                    "Osmanlı Sarayının Fısıltıları", "Padişahların Son Günleri", "Osmanlı'nın Unutulan Geceleri", "Saraydan Sakin Hikâyeler"],
             False: ["Tarihin Çözülemeyen Gizemleri", "Tarihin Saklanan Sayfaları", "Kayıp Medeniyetler ve Sırlar", "Tarihin Sessiz Tanıkları",
                     "Unutulan Şehirlerin Sırları", "Eski Dünyanın Gizemleri", "Zamanın Unuttuğu Hikâyeler", "Tarihten Sakin Hikâyeler"]}


def bos_baslik(osmanli, sayi):
    """Daha önce kullanılmamış ana başlık. 25 Ara 2026: 19 Aralık'taki belgeselle birebir aynı başlık çıkmıştı; yayın işi "bu zaten yüklendi"
    sanıp yeni videoyu hiç yüklemeyecekti."""
    eski = []
    for f in glob.glob(os.path.join(KOK, "kuyruk", "*.json")) + glob.glob(os.path.join(KOK, "kuyruk", "arsiv", "*.json")):
        try:
            k = json.load(open(f, encoding="utf-8"))
            eski.append(k.get("baslik", "") if k.get("durum") != "iptal" else "")
        except Exception:
            continue
    for x in BASLIKLAR[bool(osmanli)]:
        if not any(e.startswith(x) for e in eski):
            return x
    return f"{BASLIKLAR[bool(osmanli)][sayi % 8]} {sayi}"


def plan():
    os.makedirs(CIKTI, exist_ok=True)
    secili = [x.strip() for x in os.environ.get("UYKU_SENARYO", "").split(",") if x.strip().startswith("uyku-")] or \
        ([] if os.environ.get("UYKU_SENARYO", "").strip() else tek_konular())
    var = _bu_hafta_var(json.load(open(os.path.join(SEN, secili[0]), encoding="utf-8"))["baslik"] if secili else None)
    if var and os.environ.get("ZORLA") != "1":
        print("Bu hafta için uyku belgeseli zaten kuyrukta:", var, "— atlandı")
        open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("bolumler=[]\nzaten=1\n")
        return
    elle = [x.strip() for x in os.environ.get("UYKU_SENARYO", "").split(",") if x.strip()]      # aynı seçimi yeniden üretmek için
    tek = [x for x in elle if x.startswith("uyku-")] or ([] if elle else tek_konular())
    if tek or not elle:
        if not tek:
            print("Yeni tek konulu uyku senaryosu yok (senaryolar/uyku-*.json) — bu hafta atlandı; eski belgeseller birleştirilmez")
            open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("bolumler=[]\n")
            return
        p = tek_plan(tek[0])
        json.dump(p, open(os.path.join(CIKTI, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Uyku belgeseli (tek konu): {p['ana']} · {len(p['bolumler'])} bölüm · {p['kelime']} kelime (~{p['kelime'] / 100:.0f} dk)")
        open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(
            f"bolumler={json.dumps(list(range(1, len(p['bolumler']) + 1)))}\nsenaryolar=senaryolar/{tek[0]}\n")
        return
    hepsi = adaylar(elle)
    gruplar = {}
    for a in hepsi:
        gruplar.setdefault(a["grup"], []).append(a)
    # en çok malzemesi olan grup; yetmezse karışık
    secim = []
    for g in sorted(gruplar.values(), key=lambda x: -sum(a["kelime"] for a in x)) + [hepsi]:
        secim, toplam = [], 0
        for a in sorted(g, key=lambda a: a["yil"]):
            if toplam >= HEDEF_KELIME or len(secim) >= EN_COK_BOLUM:
                break
            secim.append(a); toplam += a["kelime"]
        if toplam >= EN_AZ_KELIME:
            break
    toplam = sum(a["kelime"] for a in secim)
    if toplam < EN_AZ_KELIME:
        print(f"Uyku belgeseli için yeterli yeni senaryo yok ({toplam} kelime) — bu hafta atlandı")
        open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write("bolumler=[]\n")
        return
    secim.sort(key=lambda a: a["yil"])
    sayi = len(kullanilanlar(elle)) // 4 + 1
    osmanli = all(a["grup"] == "osmanli" for a in secim)
    ana = os.environ.get("UYKU_BASLIK", "").strip() or bos_baslik(osmanli, sayi)
    p = {"no": sayi, "ana": ana, "osmanli": osmanli, "bolumler": secim, "kelime": toplam,
         "tarih": dt.date.today().isoformat()}
    json.dump(p, open(os.path.join(CIKTI, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Uyku belgeseli #{sayi}: {ana} · {len(secim)} bölüm · {toplam} kelime (~{toplam / 115 + len(secim) * 0.8:.0f} dk)")
    for a in secim:
        print("  -", a["dosya"], a["kelime"], "kelime")
    open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(
        f"bolumler={json.dumps(list(range(1, len(secim) + 1)))}\nsenaryolar={','.join('senaryolar/' + a['dosya'] for a in secim)}\n")


GECIS = [
    "Şimdi yavaşça başka bir zamana geçelim.",
    "Nefesini yavaşlat. Sıradaki hikâye, bambaşka bir yüzyılda bizi bekliyor.",
    "Biraz daha derine inelim, hiç acele etmeden.",
    "Işıklar sönerken, tarihin bir başka sessiz köşesine uğruyoruz.",
    "Acele etmeden, bir sonraki sayfayı çevirelim.",
]


def bolum(n):
    p = json.load(open(os.path.join(CIKTI, "plan.json"), encoding="utf-8"))
    b = p["bolumler"][n - 1]
    s = json.load(open(os.path.join(SEN, b["dosya"]), encoding="utf-8"))
    if p.get("tek"):      # açılış, geçiş ve kapanış senaryonun kendisinde yazılı
        sahneler = s["sahneler"][b["bas"]:b["son"]]
        json.dump({"baslik": f"{p['ana']} · Bölüm {n}: {b['ad']}", "kapak_yazi": "UYKU İÇİN TARİH", "aciklama": "",
                   "etiketler": s.get("etiketler", []), "bolumler": [], "sahneler": sahneler},
                  open(os.path.join(SEN, "_uyku_bolum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Bölüm {n}: {b['ad']} → {len(sahneler)} sahne, {b['kelime']} kelime")
        return
    sahneler = temizle(s["sahneler"])
    ilk = sahneler[0]
    gorsel = {k: ilk[k] for k in ("nesne", "arama", "gorsel", "resim") if ilk.get(k)}
    ad_ = b["ad"].rstrip(".")
    if n == 1:
        acilis = (f"Hoş geldin. Işıkları biraz kıs, kendine rahat bir yer bul. Bu gece seninle tarihin sessiz "
                  f"koridorlarında, acele etmeden, sakin bir yolculuğa çıkacağız. Toplam {len(p['bolumler'])} hikâye var. "
                  f"Uykun gelirse hiç direnme; hikâyeler burada, seni bekleyecek.")
        sahneler.insert(0, dict(gorsel, metin=acilis))
    giris = f"{'İlk' if n == 1 else GECIS[(n - 2) % len(GECIS)]} {'hikâyemiz' if n == 1 else 'Sıradaki hikâyemiz'}: {ad_}."
    sahneler.insert(1 if n == 1 else 0, dict(gorsel, metin=giris))
    if n == len(p["bolumler"]):
        son = sahneler[-1]
        sahneler.append({k: son[k] for k in ("nesne", "arama", "gorsel", "resim") if son.get(k)} | {"metin": (
            "Ve bu gecenin hikâyeleri burada sona eriyor. Yüzyıllar önce yaşanan bu olayların sesi artık çok uzaklardan "
            "geliyor. Şimdi gözlerini dinlendir, nefesini yavaşlat. Bir sonraki gece, tarihin başka bir sessiz sayfasında "
            "yine buluşacağız. İyi uykular.")})
    out = {"baslik": f"{p['ana']} · Bölüm {n}: {ad_}", "kapak_yazi": "UYKU İÇİN TARİH", "aciklama": "",
           "etiketler": s.get("etiketler", []), "bolumler": [], "sahneler": sahneler}
    json.dump(out, open(os.path.join(SEN, "_uyku_bolum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Bölüm {n}: {b['dosya']} → {len(sahneler)} sahne, {sum(len(x['metin'].split()) for x in sahneler)} kelime")


def sure(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip() or 0)


def _kisa(ad_, sinir=30):
    """Etiket: soru/alt başlık olmadan, kelime ortasından kesmeden en fazla 30 harf."""
    k = re.split(r"[?:(]", ad_)[0].strip().replace("İ", "i").replace("I", "ı").lower().replace("ııı.", "üçüncü").replace("ıı.", "ikinci")
    while len(k) > sinir and " " in k:
        k = k.rsplit(" ", 1)[0]
    return k


def kapak_yap(p, parcalar, dk, kapak):
    """25 Ara 2026: kapak videodan bir sahneyle yapılır (yüzü en net kare + o hikâyenin kapak yazısı); eskisi siyah üstüne yazıydı.
    UYKU_KAPAK doluysa depodaki o resim kullanılır."""
    elle = os.environ.get("UYKU_KAPAK", "").strip()
    if elle and os.path.exists(os.path.join(KOK, elle)):
        subprocess.run(["cp", os.path.join(KOK, elle), kapak], check=True)
        return
    try:
        sys.path.insert(0, KOK)
        import kapak_resimli as kr
        A = []
        if p.get("tek"):      # konuyu gösteren açılış sahnesi (ilk 10 sn); en canlı ve net kare seçilir
            import numpy as np
            from PIL import Image
            s = json.load(open(os.path.join(SEN, p["bolumler"][0]["dosya"]), encoding="utf-8"))
            satir = s.get("kapak_satirlar") or kr.satir_bol(s.get("kapak_yazi") or p["ana"])
            for k in range(3, 10, 2):      # yalnız ilk sahne: konunun mekânı (2 Oca 2027: en renkli kare mumlu yazma çıkmıştı, sarayı anlatmıyordu)
                y = os.path.join(CIKTI, f"aday_tek_{k:02d}.jpg")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(k), "-i", parcalar[0], "-frames:v", "1",
                                "-vf", "eq=brightness=0.06:saturation=1.3", "-q:v", "2", y], check=True)
                h = np.asarray(Image.open(y).convert("HSV").resize((160, 90)), dtype=float)
                A.append((h[..., 2].std() / 64 + h[..., 1].mean() / 255 + h[..., 2].mean() / 400, y, kr.yer_bul(y)[0], satir))
        for n, (b, v) in enumerate([] if p.get("tek") else zip(p["bolumler"], parcalar)):
            s = json.load(open(os.path.join(SEN, b["dosya"]), encoding="utf-8"))
            satir = s.get("kapak_satirlar") or kr.satir_bol(s.get("kapak_yazi") or b["ad"])
            T, adet = sure(v), 24
            for k in range(adet):
                y = os.path.join(CIKTI, f"aday_{n}_{k:02d}.jpg")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T * (k + .5) / adet:.1f}", "-i", v, "-frames:v", "1",
                                "-vf", "eq=brightness=0.05:saturation=1.2", "-q:v", "2", y], check=True)
                plan_, puan = kr.yer_bul(y)
                A.append((puan, y, plan_, satir))
        puan, y, plan_, satir = max(A, key=lambda a: a[0])
        print(f"Kapak: {os.path.basename(y)} (puan {puan:.2f}) · {' '.join(a for a, _ in satir)}")
        kr.ciz(dict(plan_, resim=os.path.abspath(y), satirlar=satir, etiket=f"UYKU İÇİN TARİH · {dk}"), kapak)
    except Exception as e:
        print("Resimli kapak yapılamadı:", str(e)[:150])


def birlestir():
    p = json.load(open(os.path.join(CIKTI, "plan.json"), encoding="utf-8"))
    var = _bu_hafta_var(p["ana"] if p.get("tek") else None)
    if var and os.environ.get("ZORLA") != "1":
        sys.exit(f"Bu haftanın uyku belgeseli zaten kuyrukta: {var} — ikinci kopya eklenmedi")
    parcalar, zaman, bolum_satir = [], 0.0, []
    for n, b in enumerate(p["bolumler"], 1):
        v = os.path.join(CIKTI, f"bolum_{n}.mp4")
        if not os.path.exists(v):
            sys.exit(f"Bölüm {n} videosu yok — birleştirme durduruldu")
        bolum_satir.append(f"{int(zaman // 3600)}:{int(zaman % 3600 // 60):02d}:{int(zaman % 60):02d} {b['ad']}"
                           if zaman >= 3600 else f"{int(zaman // 60):02d}:{int(zaman % 60):02d} {b['ad']}")
        zaman += sure(v)
        parcalar.append(v)
    liste = os.path.join(CIKTI, "liste.txt")
    open(liste, "w").writelines(f"file '{x}'\n" for x in parcalar)
    son = os.path.join(CIKTI, "uyku_belgeseli.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy",
                    "-movflags", "+faststart", son], check=True)
    dk = sure(son) / 60
    print(f"Uyku belgeseli hazır: {dk:.1f} dk")
    if dk < 25:
        sys.exit(f"Video çok kısa ({dk:.1f} dk) — uyku formatı için en az 25 dk gerekir, yayınlanmadı")
    baslik = f"{p['ana']} | Uyku İçin Sakin Tarih Belgeseli ({round(dk / 5) * 5} dk)"
    konular = ", ".join(b["ad"] for b in p["bolumler"])
    aciklama = (f"Bu gece {len(p['bolumler'])} hikâye var: {konular}.\n\n"
                "Uyumadan önce, çalışırken ya da yolda dinlemek için hazırlanmış sakin anlatımlı uzun tarih belgeseli. "
                "Ani ses, yüksek müzik ya da reklam arası hissi yok; yavaş anlatım, kısık fon müziği.\n\n"
                "📌 Bölümler\n" + "\n".join(bolum_satir) +
                "\n\nAnlatılan bilgiler genel kabul görmüş tarih kaynaklarına dayanır; rivayetler ayrıca belirtilir. "
                "Görseller temsilidir. Anlatım yapay zekâ destekli seslendirmedir; senaryo ve kurgu kanalımıza aittir.\n\n"
                "#uykuiçintarih #tarihbelgeseli #gizlitarihdosyasi")
    if p.get("tek"):
        s = json.load(open(os.path.join(SEN, p["bolumler"][0]["dosya"]), encoding="utf-8"))
        aciklama = (s["aciklama"].strip() + "\n\nUyumadan önce, çalışırken ya da yolda dinlemek için sakin anlatımlı, tek konulu uzun belgesel. "
                    "Ani ses yok; yavaş anlatım, kısık fon müziği.\n\n📌 Bölümler\n" + "\n".join(bolum_satir) +
                    "\n\n" + s.get("kaynaklar", "") + "\n\nGörseller temsilidir. Anlatım yapay zekâ destekli seslendirmedir; senaryo ve kurgu kanalımıza aittir."
                    "\n\n#uykuiçintarih #tarihbelgeseli #gizlitarihdosyasi").strip()
    etiket = ["uyku için tarih", "uyku belgeseli", "tarih belgeseli", "sakin anlatım", "uyurken dinle",
              "sesli tarih", "osmanlı tarihi" if p["osmanli"] else "tarihin gizemleri", "gizli tarih dosyası",
              "uzun belgesel", "tarih dinle"]
    if p.get("tek"):
        etiket = (s.get("etiketler") or []) + etiket[:-2]
    for b in ([] if p.get("tek") else p["bolumler"][:5]):      # her hikâyenin kendi senaryosundaki ilk etiketi (aranan ad); yoksa kısaltılmış başlığı
        e = json.load(open(os.path.join(SEN, b["dosya"]), encoding="utf-8")).get("etiketler") or [_kisa(b["ad"])]
        etiket.append(e[0])
    kapak = os.path.join(CIKTI, "kapak.jpg")
    kapak_yap(p, parcalar, f"{round(dk / 5) * 5} DK", kapak)
    json.dump({"video": son, "kapak": kapak if os.path.exists(kapak) else "", "baslik": baslik[:100],
               "aciklama": aciklama, "etiketler": etiket, "sure_dk": round(dk, 1)},
              open(os.path.join(CIKTI, "yayin.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    yeni = list(dict.fromkeys(b["dosya"] for b in p["bolumler"])); kul = kullanilanlar(yeni)
    json.dump(kul + yeni, open(KULLANILAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def eskiyi_kapat():
    """Yeniden üretilen belgesel sıraya girince aynı haftanın yüklenmemiş eski kopyası kapanır (çift video olmasın)."""
    L = []
    for f in glob.glob(os.path.join(KOK, "kuyruk", "*.json")):
        k = json.load(open(f, encoding="utf-8"))
        if isinstance(k, dict) and "Uyku İçin" in k.get("baslik", "") and k.get("durum") == "onaylandi" and not k.get("video_id"):
            L.append((k["id"], f, k))
    L.sort(key=lambda x: x[0])
    ana = lambda k: k["baslik"].split(" |")[0]
    for i, f, k in L[:-1]:
        if ana(k) != ana(L[-1][2]):      # 1 Oca 2027: başka konu = kopya değil, kendi haftasında yayınlanır
            continue
        k.update(durum="iptal", yerine_gecen=L[-1][0])
        json.dump(k, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("eski kopya kapandı:", i, "→", L[-1][0])


def yayin_zamani():
    """Bu haftanın Cumartesi 22:13'ü (geçtiyse gelecek Cumartesi). Uyku içeriği gece izlenir."""
    tr = dt.timezone(dt.timedelta(hours=3))
    simdi = dt.datetime.now(tr)
    gun = simdi + dt.timedelta(days=(5 - simdi.weekday()) % 7)
    z = gun.replace(hour=22, minute=13, second=0, microsecond=0)
    if z < simdi + dt.timedelta(hours=1):
        z += dt.timedelta(days=7)
    print(z.isoformat())


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if k == "plan":
        plan()
    elif k == "bolum":
        bolum(int(sys.argv[2]))
    elif k == "birlestir":
        birlestir()
    elif k == "eskiyi_kapat":
        eskiyi_kapat()
    elif k == "zaman":
        yayin_zamani()
