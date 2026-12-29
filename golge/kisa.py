# Kasa Kurgu günlük kısa vaka — Dedektif Gölge (dikey 1080x1920). katil-kim.yml çalıştırır.
#   python golge/kisa.py                        → sıradaki vaka (dedektif/vakalar_v2.json, state.json → v2_index)
#   SESSIZ_TEST=1 VAKA_NO=75 python golge/kisa.py kare 2 10 20   → test kareleri (golge/out)
import functools, json, os, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); DED = os.path.join(KOK, "dedektif"); OUT = os.path.join(BURA, "out"); sys.path.insert(0, BURA)
import cv2
import film, motor, senaryo
from cizgi import W, H

def sec():
    L = json.load(open(os.path.join(DED, "vakalar_v2.json"), encoding="utf-8")); D = json.load(open(os.path.join(DED, "state.json"), encoding="utf-8")); no = (os.environ.get("VAKA_NO") or "").strip()
    i = int(no) - 1 if no.isdigit() else D.get("v2_index", 0)
    if i >= len(L): sys.exit("Bekleyen vaka yok: sabah görevi yeni vaka yazmalı")
    return L[i], i, D, no
def kare(V, SL, DUR, T):
    S = next((s for s in reversed(SL) if s["bas"] <= T + 1e-6), SL[0]); return motor.ciz_kare(V, S, T - S["bas"], T, DUR)
def kapak(V, SL, v, yol, no=0):
    """29 Ara 2026 (Levent): renkli eski Kasa Kurgu kapağı; olmazsa videonun sahnesinden siyah-beyaz kapak"""
    try: import kapak_renkli; return kapak_renkli.kisa(v, SL[0], no, yol)
    except Exception as e: print("renkli kapak olmadı, Gölge kapağı kullanılıyor:", str(e)[:200]); kapak_golge(V, SL, v, yol)
def kapak_golge(V, SL, v, yol):
    """videonun kendi sahnesinden kapak: 3 şüpheli + vakanın nesnesi + konu (16 Ara 2026 kuralı: kapak konuyu göstersin)"""
    from motor import C, mekan, birles, supheli, nesne, zemin_kapat, text, KAG, AMB, KIR, harf, W
    g = v.get("golge") or {}; cv = C(); ana = g.get("kapak_nesne") or (SL[0].get("nesne") or [[senaryo.bul(v)]])[0][0]
    for i, x in enumerate((205, 540, 875)): supheli(cv, V.k[i], x, 1290, 1.5, 1.3, bx=(.8, 0, -.8)[i], by=-.9, kas=-.5, goz=1.2)
    zemin_kapat(cv, 1420); nesne(cv, ana, 540, 800, 470, "s", -.08, isik=1); [harf(cv, x, 1490, "ABC"[i], 1, r=54) for i, x in enumerate((205, 540, 875))]
    K = (g.get("kapak") or [motor.buyuk(v["baslik"]), "KİM YALAN SÖYLÜYOR?"]); text(cv, K[0], 540, 330, 170, KAG, ol=20, maxw=980); text(cv, K[1], 540, 490, 120, KIR, isik=.6, ol=18, maxw=980)
    cv2.imwrite(yol, birles(cv, mekan("perde"), 0), [1, 92])

def main():
    v, i, D, secili = sec(); os.makedirs(OUT, exist_ok=True); V = motor.Vaka(v); SL = senaryo.satirlar(v)
    DUR, oran = film.seslendir(SL, "/tmp/golge_ses"); print(f"Vaka {i + 1}: {v['baslik']} · {DUR:.1f} sn · " + " ".join(f"{S['s']}@{S['bas']:.1f}" for S in SL)); ciz = functools.partial(kare, V, SL, DUR)
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        for t in map(float, sys.argv[2:]): cv2.imwrite(f"{OUT}/k_{t:05.1f}.jpg", ciz(t), [1, 88])
        kapak(V, SL, v, f"{OUT}/kapak.jpg", i); return
    if sum(oran) / len(oran) < .6: sys.exit("Ses metinle uyuşmuyor, yayınlanmıyor")
    film.karistir(SL, DUR, f"{OUT}/a.wav"); hedef = os.path.join(DED, "gunun_vakasi.mp4"); film.render(ciz, SL, W, H, f"{OUT}/a.wav", hedef, f"{OUT}/p"); kp = os.path.join(DED, "gunun_kapagi.jpg"); kapak(V, SL, v, kp, i)
    s1 = {"katil": "Katil Kim?", "hirsiz": "Hırsız Kim?"}.get(v.get("tur"), "Suçlu Kim?")
    json.dump({"video": hedef, "kapak": kp, "baslik": (v.get("yt_baslik") or f"{v['baslik']}: {s1} 🕵️ #shorts")[:100],
               "aciklama": f"Dedektif Gölge · Dosya #{i + 1}: {v['baslik']}\n\nÜç şüpheli, bir yalan. Cevabı Dedektif Gölge'den önce bulabildin mi? Kaç saniyede çözdüğünü yoruma yaz 👇\n\n📂 Çok vakalı uzun bölümler her Salı ve Perşembe kanalda.\n\nBu hikâye kurgudur. 🕵️\n\n#katilkim #dedektif #gizem #shorts",
               "etiketler": "katil kim,hırsız kim,dedektif,dedektif bulmaca,gizem,vaka,zeka sorusu,bilmece,dikkat testi,animasyon"}, open(os.path.join(DED, "yayin.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if not secili.isdigit(): D["v2_index"] = i + 1; json.dump(D, open(os.path.join(DED, "state.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=4)
if __name__ == "__main__": main()
