# -*- coding: utf-8 -*-
"""Yayındaki videoların kapağını yeniler: kapaklar/<kanal>/<videoId>.jpg → YouTube. Eski kapağı kapaklar/eski/ altına saklar
(geri dönmek istersek). Kullanım: python kapak_yukle.py <kanal> [videoId ...]"""
import glob, os, sys, time, urllib.request
import yt_ortak
KOK = os.path.dirname(os.path.abspath(__file__))


def indir(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
    except Exception as e: print("indirilemedi", u, str(e)[:80]); return b""


def main():
    kanal, sec = sys.argv[1], sys.argv[2:]; tk = yt_ortak.erisim_anahtari(kanal); hata = 0
    for y in sorted(glob.glob(f"{KOK}/kapaklar/{kanal}/*.jpg")):
        v = os.path.basename(y)[:-4]
        if sec and v not in sec: continue
        d = yt_ortak.yt(tk, "videos", part="snippet,statistics", id=v).get("items") or []
        if not d: print("video bu kanalda bulunamadı:", v); hata += 1; continue
        t = d[0]["snippet"]["thumbnails"]; b = max(t.values(), key=lambda a: a.get("width", 0)); eski = indir(b["url"])
        if eski: os.makedirs(f"{KOK}/kapaklar/eski", exist_ok=True); open(f"{KOK}/kapaklar/eski/{v}.jpg", "wb").write(eski)
        k, _, c = yt_ortak.istek(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={v}", method="POST", ham=open(y, "rb").read(), headers={"Authorization": f"Bearer {tk}", "Content-Type": "image/jpeg"})
        print(v, "kapak", k, "tamam" if k == 200 else str(c)[:300], "|", d[0]["statistics"].get("viewCount"), "izlenme |", d[0]["snippet"]["title"][:70]); hata += k != 200; time.sleep(2)
    sys.exit(1 if hata else 0)
main()
