# -*- coding: utf-8 -*-
"""YouTube'a bağlanmadan tam prova (28 Ara 2026): sahne, sesler, canlı konuşma, doğaçlama ve bilgi yarışı uydurma izleyicilerle gerçek zamanda sınanır; günlük sorgu hakkını yemez.
  python canli/uzman/prova.py <saniye>      → canli/kare/prova.mp4 (küçük), prova.txt (söylenenler ve duyulanlar)
  python canli/uzman/prova.py tam           → bütün maçlar, rövanş ve kapanış (yaklaşık 2 saat), sohbet hiç susmaz; dayanıklılık denemesi"""
import os, random, re, subprocess, sys, time
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [BURA, os.path.dirname(BURA), KOK]
import numpy as np, sahne
yaz = lambda *a: print(*a, flush=True)
# (yayın saniyesi, takma ad, mesaj) — uydurma kişiler
M = [(6, "@AyseKaya", "Bursa"), (14, "@mehmet_34", "selam herkese"), (24, "@Fatma", "Trabzon'dan selamlar"), (38, "@canberk", "işten yorgun geldim ya"), (52, "@AyseKaya", "bursa"), (60, "@Zeynep", "Kahramanmaraş"), (74, "@mehmet_34", "sen evli misin"), (88, "@Amine", "amin inşallah"),
     (100, "@hasan", "balıkesir"), (112, "@Fatma", "beni hatırla"), (126, "@Elif", "canım sıkıldı bir şey anlat"), (140, "@canberk", "Çanakkale"), (156, "@Zeynep", "maraşın dondurması mı güzel tarhanası mı"), (172, "@hasan", "balıkesir kaçıncı"), (190, "@AyseKaya", "annemle izliyoruz selam söyle"), (206, "@Kerem", "robot musun sen"),
     (224, "@Elif", "Eskişehir"), (240, "@mehmet_34", "istanbul"), (256, "@Fatma", "trabzon"), (270, "@Kerem", "yarın sınavım var dua edin"), (288, "@canberk", "hep edirne kazanıyor hile mi var"), (300, "@Zeynep", "sesin çok güzel abi"), (318, "@AyseKaya", "bursa bursa"), (336, "@hasan", "iyi geceler ben kaçtım")]
KISI = ["@AyseKaya", "@mehmet_34", "@Fatma", "@canberk", "@Zeynep", "@Amine", "@hasan", "@Elif", "@Kerem", "@oya77", "@Murat", "@SelinY", "@dede_ali", "@Berk", "@Nurcan", "@ÖmerFaruk"]
SOZ = ["selam", "iyi akşamlar", "nasılsın", "günün nasıl geçti", "çok güzel yayın", "yemekte ne var", "hava buz gibi", "Trabzon ne durumda", "bana bir şey anlat", "sen nerelisin", "yarın iş var ya", "çocuklar uyudu sonunda", "bizim şehir niye hep eleniyor", "Karadeniz ne zaman", "çayım bitti", "kaç kişi izliyor", "sence kim kazanır", "annem de selam söylüyor", "😂😂😂", "🔥🔥", "amin", "beni hatırla", "teşekkürler", "Erzurum'da kar var"]
class Prova(sahne.UzmanYayin):
    gunluk = []; tam = False
    def uret(s):
        """tam provada sohbet: 16 uydurma kişi, 5-22 saniyede bir mesaj"""
        if s.z < getattr(s, "_u", 40): return
        s._u = s.z + random.uniform(5, 22); a = random.choice(KISI); il = random.Random(a).choice(sorted(s.plaka)); m = s.G(il) if random.random() < .55 else random.choice(SOZ); s.mesaj(a, m, a)
    def isle(s):
        while M and s.z >= M[0][0]: _, a, m = M.pop(0); yaz(f"  [{s.z:.0f}] {a}: {m}"); s.mesaj(a, m, a)
        if s.sr and getattr(s, "_c", None) != s.sr["i"] and s.z > s.sr["bit"] - 40:      # soruyu iki kişi bilir
            s._c = s.sr["i"]; g = re.search(s.sr["re"].pattern, sahne.by.kat(s.sr["c"]))
            for a in random.sample(["@AyseKaya", "@Fatma", "@canberk", "@hasan"], 2): s.mesaj(a, "bence " + (g.group(0) if g else "bilmem"), a)
        if not getattr(s, "_h", 0) and s.z > 214 and s.S is not None: s._h = 1; s.hediye_geldi("@Zeynep", "@Zeynep", "hediye", 1, 1, ""); yaz("  hediye: Zeynep")
        if not getattr(s, "_h2", 0) and s.z > 262 and s.S is not None: s._h2 = 1; s.hediye_geldi("@hasan", "@hasan", "hediye", 1, 5, ""); yaz("  büyük hediye: hasan")
        if not getattr(s, "_i", 0) and s.z > 180 and s.S is not None and s.K.soz is None: s._i = 1; k = [x for x in s.C["hamle"]["hediye"] if x["k"] == "he5"][0]; s.soyle(4, ["he5"], 20, k["e"])
        s.tam and s.uret(); super().isle()
    def konusma(s, T):
        n = s.sayac["söz"]; b = s.bal; super().konusma(T)
        if s.sayac["söz"] != n and s.bal is not b and s.bal: s.gunluk.append((round(T, 1), s.bal[0], s.bal[1])); yaz(f"  [{T:.0f}] SUNUCU {'(' + s.bal[0] + ') ' if s.bal[0] else ''}{s.bal[1]}")
def main():
    os.environ.pop("BOZ", None)      # "boz" burada süredir, bilerek bozma değil
    tam = len(sys.argv) > 1 and sys.argv[1] == "tam"; sn = None if tam else float(sys.argv[1]) if len(sys.argv) > 1 else 360; os.environ.setdefault("HEDIYE_ACIK", "1"); y = Prova(None if tam else ["marmara", "turkiye"], sayim=60 if tam else 20, platform="youtube", konusan=int(os.environ.get("KONUSAN") or 0)); y.Y2.son["soru"] = -150; y.tam = tam; y.son_an = float(os.environ.get("IS_BAS") or time.time()) + 300 * 60
    if y.konusan:      # canlı konuşma makineleri bağlanana kadar bekle (yayında geri sayım bu işi görür)
        import konusmaci; y.canli = konusmaci.Istek(y.konusan); t = time.time()
        while not y.canli.secildi and time.time() - t < 480: time.sleep(2)
        yaz("konuşmacılar:", sorted(y.canli.hazir), f"{time.time() - t:.0f} sn beklendi")
    os.makedirs(f"{KOK}/canli/kare", exist_ok=True); os.environ["KARE"] = f"{KOK}/canli/kare"; h = "/tmp/prova.mp4"; y.calistir(None, h, gercek=True, rapor=60 if tam else 30, bitis=sn)
    k = f"{KOK}/canli/kare/prova.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-ss", "5400", "-t", "240"] if tam else []), "-i", h, "-vf", "scale=540:-2", "-r", "24", "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-c:a", "aac", "-b:a", "80k", "-movflags", "+faststart", k], check=True); yaz("video", round(os.path.getsize(k) / 1e6, 1), "MB")
    L = [f"[{t}] {('(' + b + ') ') if b else ''}{m}" for t, b, m in y.gunluk]
    if tam: open(f"{KOK}/canli/kare/prova.txt", "w", encoding="utf-8").write("\n".join(L)); yaz("PROVA TAMAM"); return
    try:      # bütün sesler karışımda da anlaşılıyor mu: baştan sona dinle
        import ses; Q = ses.Kulak(os.environ.get("KULAK_PROVA", "large-v3-turbo")); x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", h, "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"], stdout=subprocess.PIPE).stdout, np.float32); D = [f"[{q.start:.1f}] {q.text.strip()}" for q in Q.M.transcribe(x, language="tr", beam_size=1, condition_on_previous_text=False)[0]]; L += ["", "DUYULAN"] + D
    except Exception as e: yaz("dinlenemedi:", str(e)[:200])
    open(f"{KOK}/canli/kare/prova.txt", "w", encoding="utf-8").write("\n".join(L)); yaz("PROVA TAMAM")
if __name__ == "__main__": main()
