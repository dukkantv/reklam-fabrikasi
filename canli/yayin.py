# -*- coding: utf-8 -*-
# İller Savaşı canlı yayın programı. Maçlar hazır olduğu için bilgisayar görüntü çizmez, yalnız YouTube'a gönderir.
# Bağlantı koparsa kaldığı yerden devam eder. Ek kurulum gerekmez.
import os, subprocess, sys, threading, time
KOK = os.path.dirname(os.path.abspath(__file__)); WIN = os.name == "nt"
FF = os.path.join(KOK, "ffmpeg.exe") if WIN else "ffmpeg"
ADRES = os.environ.get("CANLI_ADRES", "rtmps://a.rtmps.youtube.com:443/live2/")
SIRA = ["bekleme", "marmara", "ege", "icanadolu", "akdeniz", "karadeniz", "guneydogu", "doguanadolu", "turkiye"]
AD = dict(bekleme="Geri sayım", marmara="Marmara", ege="Ege", icanadolu="İç Anadolu", akdeniz="Akdeniz", karadeniz="Karadeniz", guneydogu="Güneydoğu", doguanadolu="Doğu Anadolu", turkiye="81 il finali")
GIZLI = 0x08000000 if WIN else 0


def yaz(*a): print(*a, flush=True)
def dk(s): return "%d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)
def sure(yol):
    r = subprocess.run([FF, "-hide_banner", "-i", yol], stderr=subprocess.PIPE, creationflags=GIZLI).stderr.decode("utf-8", "ignore")
    h, m, s = r.split("Duration: ")[1].split(",")[0].split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def uyuma(ac):
    """yayın boyunca bilgisayar uykuya geçmesin"""
    if WIN:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if ac else 0x80000000)
def anahtar():
    if os.environ.get("CANLI_ANAHTAR"): return os.environ["CANLI_ANAHTAR"]
    yol = os.path.join(KOK, "anahtar.txt")
    if os.path.exists(yol):
        a = open(yol, encoding="utf-8-sig").read().strip()
        if a: return a
    yaz("\nYouTube Studio'daki 'Yayın anahtarı'nı kopyala, bu pencereye SAĞ TIKLA (yapışır) ve Enter'a bas.\nAnahtar yalnız bu bilgisayarda saklanır. Kimseye gönderme, Claude'a da yazma.\n")
    a = input("Yayın anahtarı: ").strip().split("/")[-1]
    if len(a) < 12: yaz("Bu anahtara benzemiyor, programı kapatıp yeniden aç."); sys.exit(1)
    open(yol, "w", encoding="utf-8").write(a); return a


def gonder(L, bas, key, toplam):
    """bas: yayının kaçıncı saniyesinden. Döner: (bitti mi, gelinen saniye, son hata)"""
    t = 0.; liste = os.path.join(KOK, "liste.txt")
    with open(liste, "w", encoding="utf-8") as f:
        for ad, yol, s in L:
            if t + s <= bas + .5: t += s; continue
            f.write("file '%s'\n" % yol.replace("\\", "/").replace("'", "'\\''"))
            if bas > t: f.write("inpoint %.3f\n" % (int((bas - t) // 2) * 2)); bas = t + int((bas - t) // 2) * 2
            t += s
    p = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", "-nostats", "-progress", "pipe:1", "-re", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", "-f", "flv", "-flvflags", "no_duration_filesize", ADRES + key], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, creationflags=GIZLI)
    hata = []; durum = {"son": time.time()}
    threading.Thread(target=lambda: [hata.append(x.decode("utf-8", "ignore").strip().replace(key, "****")) for x in p.stderr], daemon=True).start()
    def bekci():      # internet donarsa 40 sn sonra yeniden bağlan
        while p.poll() is None:
            if time.time() - durum["son"] > 40: p.kill(); return
            time.sleep(2)
    threading.Thread(target=bekci, daemon=True).start()
    t0 = time.time(); an = 0.; gos = 0; yavas = 0
    try:
        for x in p.stdout:
            k, _, v = x.decode("utf-8", "ignore").strip().partition("=")
            if k == "out_time_us" and v.lstrip("-").isdigit():
                y = max(0, int(v) / 1e6)
                if y > an: an = y; durum["son"] = time.time()
                if time.time() - gos > 10 and an > 1:
                    gos = time.time(); y = bas + an; q = 0; ad = ""
                    for a, _, s in L:
                        if y < q + s: ad = a; break
                        q += s
                    geri = (time.time() - t0) - an; yavas = yavas + 1 if geri > 12 else 0
                    yaz("  YAYINDA  %s / %s   %s%s" % (dk(y), dk(toplam), AD.get(ad, ad), "   ! İnternet yetişemiyor (%d sn geride)" % geri if yavas > 1 else ""))
        r = p.wait()
    except KeyboardInterrupt: p.kill(); raise
    time.sleep(.3); return r == 0 and bas + an > toplam - 8, bas + an, " ".join(hata[-2:])[:300]


def main():
    yaz("=" * 58 + "\n   İLLER SAVAŞI  -  CANLI YAYIN\n" + "=" * 58)
    L = []
    for a in SIRA:
        y = os.path.join(KOK, "maclar", "canli-%s.mp4" % a)
        if os.path.exists(y): L.append((a, y, sure(y)))
    if not L: yaz("'maclar' klasöründe video yok. Claude'a haber ver."); return
    top = sum(s for _, _, s in L); yaz("%d bölüm hazır, toplam %s:  %s" % (len(L), dk(top), ", ".join(AD.get(a, a) for a, _, _ in L)))
    key = anahtar(); 
    if not os.environ.get("CANLI_ANAHTAR"): input("\nHazırsan Enter'a bas, yayın başlasın. (Durdurmak için bu pencereyi kapat.)\n")
    uyuma(True); bas = 0.; kop = 0
    try:
        while True:
            bitti, bas2, h = gonder(L, bas, key, top)
            if bitti: yaz("\nYayın bitti. YouTube Studio'da 'Yayını sonlandır'a bas."); break
            kop = kop + 1 if bas2 - bas < 20 else 1; bas = bas2
            if kop >= 8: yaz("\nBağlanamadı: " + (h or "internet yok") + "\nAnahtar yanlışsa anahtar.txt dosyasını sil, programı yeniden aç."); break
            yaz("  Bağlantı koptu, %d sn sonra kaldığı yerden devam ediyor... %s" % (min(30, 4 * kop), h)); time.sleep(min(30, 4 * kop))
    except KeyboardInterrupt: yaz("\nYayın durduruldu.")
    finally: uyuma(False)
if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: pass
    if WIN: input("\nKapatmak için Enter'a bas.")
