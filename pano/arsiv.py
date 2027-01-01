"""Wikipedia maddelerindeki ve Commons kategorilerindeki serbest lisanslı görselleri listeler, önizlemeleri indirir."""
import json, os, re, time, urllib.parse, urllib.request, urllib.error
UA = "GizliTarihPano/1.0 (https://github.com/dukkantv/reklam-fabrikasi; dukkan.tvstudio@gmail.com)"
MAD = ["Çırağan incident", "Murad V", "Abdul Hamid II", "Çırağan Palace", "Ali Suavi", "Yedi Sekiz Hasan Pasha", "Yıldız Palace"]
KAT = ["Murad V", "Çırağan Palace", "Historical images of Çırağan Palace", "Çırağan incident", "Abdul Hamid II", "Portrait photographs of Abdul Hamid II", "Yedi Sekiz Hasan Pasha"]
def al(u, n=5):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read()
        except urllib.error.HTTPError as e: print("HTTP", e.code, u[:90], flush=True); time.sleep(int(e.headers.get("Retry-After") or 8 * (i + 1)))
        except Exception as e: print("hata", e, flush=True); time.sleep(5)
ORT = {"action": "query", "format": "json", "redirects": 1, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1600}
R = {}
def isle(d, q):
    for p in (json.loads(d).get("query", {}).get("pages", {}).values() if d else []):
        if not p.get("imageinfo"): continue
        i = p["imageinfo"][0]; m = i.get("extmetadata", {}); g = lambda k: re.sub("<[^>]+>", "", m.get(k, {}).get("value", "")).strip()[:300]
        L = g("LicenseShortName")
        if p["title"] in R or i.get("mime") not in ("image/jpeg", "image/png") or not re.search(r"public domain|^pd|cc0|cc by|no restrictions", L, re.I) or i["width"] < 380: continue
        R[p["title"]] = {"q": q, "w": i["width"], "h": i["height"], "lisans": L, "sanatci": g("Artist"), "tarih": g("DateTimeOriginal"), "aciklama": g("ImageDescription"), "sayfa": i["descriptionurl"], "kucuk": i.get("thumburl") or i["url"]}
for t in MAD:
    isle(al("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**ORT, "generator": "images", "titles": t, "gimlimit": 50})), t); time.sleep(2)
for k in KAT:
    isle(al("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**ORT, "generator": "categorymembers", "gcmtitle": "Category:" + k, "gcmtype": "file", "gcmlimit": 40})), "K:" + k); time.sleep(2)
os.makedirs("pano/aday2", exist_ok=True)
for n, (t, r) in enumerate(R.items()):
    b = al(r["kucuk"], 3)
    if b: r["dosya"] = f"{n:03d}.jpg"; open(f"pano/aday2/{r['dosya']}", "wb").write(b)
    time.sleep(1.2)
json.dump(R, open("pano/aday2/liste.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(R), "aday", sum("dosya" in r for r in R.values()), "indi")
