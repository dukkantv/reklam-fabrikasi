"""Wikimedia Commons'ta arar; küçük önizleme + lisans bilgisini kaydeder (yalnız serbest lisanslılar)."""
import json, os, re, time, urllib.parse, urllib.request
UA = "GizliTarihPano/1.0 (https://github.com/dukkantv/reklam-fabrikasi)"
Q = ["Murad V Ottoman sultan", "Murad V portrait", "Ali Suavi", "Çırağan incident 1878", "Çırağan Palace 19th century", "Çırağan Sarayı Abdullah Frères", "Abdul Hamid II 1876 portrait photograph",
     "Abdul Hamid II young sultan", "Yedi Sekiz Hasan Paşa", "Constantinople Bosphorus map 19th century", "Bosphorus map 1870s Beşiktaş Üsküdar", "Constantinople refugees 1878", "Basiret gazetesi", "Yıldız Palace Malta Köşkü", "Çırağan Palace fire 1910 ruins", "Ottoman soldiers 1877 photograph"]
def al(u, n=3):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read()
        except Exception as e: print("tekrar", e); time.sleep(6 * (i + 1))
os.makedirs("pano/aday", exist_ok=True); R = {}
for q in Q:
    d = al("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 10, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1600}))
    for p in (json.loads(d).get("query", {}).get("pages", {}).values() if d else []):
        i = p["imageinfo"][0]; m = i.get("extmetadata", {}); g = lambda k: re.sub("<[^>]+>", "", m.get(k, {}).get("value", "")).strip()[:300]
        L = g("LicenseShortName")
        if p["title"] in R or not i.get("mime", "").startswith("image/") or not re.search(r"public domain|^pd|cc0|cc by|no restrictions", L, re.I) or i["width"] < 500: continue
        R[p["title"]] = {"q": q, "w": i["width"], "h": i["height"], "lisans": L, "sanatci": g("Artist"), "tarih": g("DateTimeOriginal"), "aciklama": g("ImageDescription"), "sayfa": i["descriptionurl"], "kucuk": i.get("thumburl") or i["url"]}
    time.sleep(1)
for n, (t, r) in enumerate(R.items()):
    b = al(r["kucuk"], 2)
    if b: r["dosya"] = f"{n:03d}.jpg"; open(f"pano/aday/{r['dosya']}", "wb").write(b)
    time.sleep(0.7)
json.dump(R, open("pano/aday/liste.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(R), "aday")
