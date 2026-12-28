# -*- coding: utf-8 -*-
"""Rakip canlı yayın incelemesi (28 Ara 2026). YouTube Data API ile herkese açık bilgiler: başlık, izleyici, sohbet hızı, yayıncının/botun yazdıkları.
İzleyici adları okunmaz, saklanmaz; yalnız sayılar ve mesaj türleri çıkar.   python canli/uzman/rakip.py [olcum_dk]"""
import collections, json, os, re, statistics, sys, time, urllib.error, urllib.parse, urllib.request
A = "https://www.googleapis.com/youtube/v3/"; KEY = os.environ.get("YT_API_KEY", "").strip(); harc = 0
SORU = [("type your country live", "US", "en"), ("world map war live chat", "US", "en"), ("countryballs battle live", "US", "en"), ("country marble race live", "US", "en"), ("ai host live interactive game", "US", "en"),
        ("ülkeni yaz canlı yayın", "TR", "tr"), ("şehrini yaz canlı", "TR", "tr"), ("iller savaşı canlı", "TR", "tr"), ("ülkeler savaşı canlı", "TR", "tr")]
def al(yol, bedel, **p):
    global harc; harc += bedel; p["key"] = KEY
    try:
        with urllib.request.urlopen(A + yol + "?" + urllib.parse.urlencode(p), timeout=40) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: print("  !", yol, e.code, e.read()[:200].decode("utf-8", "ignore").replace("\n", " ")); return {}
def main():
    dk = float(sys.argv[1]) if len(sys.argv) > 1 else 6; V = {}
    for tur in ("live", "completed"):
        for q, b, d in (SORU if tur == "live" else SORU[:2] + SORU[5:8]):
            for x in al("search", 100, part="id", q=q, type="video", eventType=tur, order="viewCount" if tur == "completed" else "relevance", maxResults=25, regionCode=b, relevanceLanguage=d).get("items", []): V.setdefault(x["id"]["videoId"], (tur, q))
    L = []; ids = list(V)
    for i in range(0, len(ids), 50): L += al("videos", 1, part="snippet,liveStreamingDetails,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", [])
    K = {}; ks = list({x["snippet"]["channelId"] for x in L})
    for i in range(0, len(ks), 50):
        for c in al("channels", 1, part="statistics,snippet", id=",".join(ks[i:i + 50])).get("items", []): K[c["id"]] = (int(c["statistics"].get("subscriberCount", 0)), int(c["statistics"].get("videoCount", 0)), c["snippet"].get("country"))
    IL = re.compile(r"country|flag|map|war|battle|marble|race|chat|ülke|il |iller|şehr|savaş|harita|yarış|81|ai host|yapay", re.I)
    def ozet(x):
        s, l, t = x["snippet"], x.get("liveStreamingDetails", {}), x.get("statistics", {}); return {"id": x["id"], "ad": s["title"][:95], "kanal": s["channelTitle"][:30], "abone": K.get(s["channelId"], (0,))[0], "dil": s.get("defaultAudioLanguage"), "izleyen": int(l.get("concurrentViewers", 0)), "gorme": int(t.get("viewCount", 0)), "begeni": int(t.get("likeCount", 0)), "bas": l.get("actualStartTime"), "son": l.get("actualEndTime"), "sohbet": l.get("activeLiveChatId"), "acik": re.sub(r"\s+", " ", s.get("description", ""))[:900], "kid": s["channelId"], "kapak": (s["thumbnails"].get("maxres") or s["thumbnails"].get("high") or {}).get("url")}
    O = [ozet(x) for x in L if IL.search(x["snippet"]["title"] + " " + x["snippet"].get("description", "")[:300])]; C = sorted([o for o in O if o["izleyen"]], key=lambda o: -o["izleyen"])[:16]; B = sorted([o for o in O if o["son"]], key=lambda o: -o["gorme"])[:14]
    print("ARAMA", len(V), "video; harcanan birim", harc); print("\n== ŞU AN CANLI ==")
    for o in C: print(json.dumps({k: v for k, v in o.items() if k not in ("sohbet", "kid", "son")}, ensure_ascii=False))
    print("\n== BİTMİŞ, EN ÇOK İZLENEN ==")
    for o in B: print(json.dumps({k: v for k, v in o.items() if k not in ("sohbet", "kid", "kapak")}, ensure_ascii=False)[:900])
    # sohbet ölçümü
    S = {o["id"]: {"tok": None, "n": 0, "kisi": set(), "sahip": collections.Counter(), "tur": collections.Counter(), "uz": [], "bekle": 0., "izl": [o["izleyen"]], "sc": 0} for o in C if o["sohbet"]}; t0 = time.time()
    while time.time() - t0 < dk * 60 and harc < 2600:
        for o in C:
            z = S.get(o["id"]); 
            if not z or time.time() < z["bekle"]: continue
            r = al("liveChat/messages", 5, liveChatId=o["sohbet"], part="snippet,authorDetails", maxResults=500, **({"pageToken": z["tok"]} if z["tok"] else {}))
            if not r: z["bekle"] = 9e18; continue
            ilk = z["tok"] is None; z["tok"] = r.get("nextPageToken"); z["bekle"] = time.time() + max(20, r.get("pollingIntervalMillis", 5000) / 1000)
            for m in r.get("items", []):
                a, g = m["authorDetails"], m["snippet"]; y = g.get("displayMessage") or ""; bot = a.get("isChatOwner") or a.get("isChatModerator")
                if bot: z["sahip"][re.sub(r"@\S+", "@KİŞİ", y)[:160]] += 1; continue
                if ilk: continue
                z["n"] += 1; z["kisi"].add(hash(a["channelId"])); z["uz"].append(len(y)); z["sc"] += g["type"] in ("superChatEvent", "superStickerEvent", "giftEvent"); z["tur"]["selam" if re.search(r"\b(hi|hello|hey|selam|merhaba|salam|hola)\b", y, re.I) else "soru" if "?" in y else "emoji" if not re.search(r"\w", y) else "tek kelime" if len(y.split()) == 1 else "cümle"] += 1
        time.sleep(3)
    dd = (time.time() - t0) / 60; print("\n== SOHBET ÖLÇÜMÜ ==", round(dd, 1), "dk; toplam birim", harc)
    for o in C:
        z = S.get(o["id"])
        if z: print(json.dumps({"ad": o["ad"][:60], "izleyen": o["izleyen"], "mesaj_dk": round(z["n"] / dd, 1), "yazan_kisi": len(z["kisi"]), "100_izleyicide_yazan": round(100 * len(z["kisi"]) / max(1, o["izleyen"]), 1), "tur": dict(z["tur"]), "bagis_hediye": z["sc"], "yayinci_yazilari": z["sahip"].most_common(9)}, ensure_ascii=False))
    os.makedirs("rakip_kapak", exist_ok=True)
    for i, o in enumerate(C[:9]):
        try: urllib.request.urlretrieve(o["kapak"], f"rakip_kapak/{i}.jpg")
        except Exception as e: print("kapak", e)
main()
