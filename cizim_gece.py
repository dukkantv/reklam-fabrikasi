"""Sıradaki videoların çizimlerini gece hazırlar (24 Ara 2026). Cloudflare'in ücretsiz çizim hakkı her gün 07.00'de (TR) yenilenir;
gündüz uzun belgesel hakkı bitirse bile kısa videolar çizimsiz kalmasın. Çizimler cikti/kare klasöründe birikir (iş akışı önbelleği)."""
import json, os, subprocess, sys, time
KOK = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [KOK, os.path.join(KOK, "neolur")]; KARE = os.path.join(KOK, "cikti", "kare")


def main():
    import belgesel, tablo
    os.makedirs(KARE, exist_ok=True)
    for f in os.listdir(KARE):      # 25 günden eski çizimler silinir
        if time.time() - os.path.getmtime(os.path.join(KARE, f)) > 25 * 86400: os.remove(os.path.join(KARE, f))
    d = json.load(open(os.path.join(KOK, "neolur", "durum.json"), encoding="utf-8"))["sira"]; B = json.load(open(os.path.join(KOK, "neolur", "bolumler.json"), encoding="utf-8"))["bolumler"]
    for b in B[d:d + 3]:
        if sum(1 for s in b["sahneler"] if s.get("cizim")) >= 5: print("Gizli Tarih:", b["id"], flush=True); tablo.cizimler(b, yedek=False)
    m = json.load(open(os.path.join(KOK, "yeni_format", "durum.json"), encoding="utf-8")).get("mesaj", 0); n = len(json.load(open(os.path.join(KOK, "yeni_format", "mesaj_hikayeleri.json"), encoding="utf-8")))
    for i in range(m + 1, min(n, m + 4) + 1):
        if belgesel.CIZIM_KAPALI["cf"]: break
        subprocess.run([sys.executable, "drama_mesaj.py", "ciz"], cwd=os.path.join(KOK, "yeni_format"), env=dict(os.environ, HIKAYE_NO=str(i)))
    print("hazır kare:", len([f for f in os.listdir(KARE) if f.endswith(".kare.jpg")]))


if __name__ == "__main__": main()
