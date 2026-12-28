# -*- coding: utf-8 -*-
"""Rakip canlı yayınların ayrıntısı: dikey mi yatay mı, süre, görüntülenme hızı, sık yayın düzeni, tam açıklama (yalnız herkese açık bilgi)"""
import json, os, re, sys, datetime as dt, urllib.request, urllib.parse
A = "https://www.googleapis.com/youtube/v3/"; KEY = os.environ["YT_API_KEY"].strip()
def al(yol, **p): p["key"] = KEY; return json.loads(urllib.request.urlopen(A + yol + "?" + urllib.parse.urlencode(p), timeout=40).read())
ID = "8bP_kazajaw,EGyzlmgkvXc,kv3FzlCBE-k,ONRiBMyrWxo,bt5RgOGh2xs,pJiILqV2PPY,DL7kCiW4b2I,t69ksjLdruY,iaaLmiDMaac,fa3Ujjj_kgQ,46yD9xHEvvo,VvWzz0vo458,57Osl6TQ90o,GthNLW8XiGY,-YSpXzg5ks0,IDSvVhm9y2A,6pYEYrUfSUc,Bxz3zzQQPtk,ALro9Ms4f3U"
z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
V = al("videos", part="snippet,liveStreamingDetails,statistics,player,contentDetails", id=ID, maxHeight=1000)["items"]; ch = {}
for v in sorted(V, key=lambda v: -int(v["statistics"].get("viewCount", 0))):
    s, l, t, p = v["snippet"], v.get("liveStreamingDetails", {}), v["statistics"], v.get("player", {}); w, h = int(p.get("embedWidth", 0)), int(p.get("embedHeight", 0)); su = (z(l["actualEndTime"]) - z(l["actualStartTime"])).total_seconds() / 60 if l.get("actualEndTime") else None
    print("\n###", v["id"], s["title"], "|", s["channelTitle"], "| görüntülenme", t.get("viewCount"), "beğeni", t.get("likeCount"), "yorum", t.get("commentCount"), "|", "DİKEY" if h > w else "yatay", f"{w}x{h}", "| süre", round(su) if su else "canlı", "dk | dakikada", round(int(t.get("viewCount", 0)) / su) if su else "-", "| başlama", l.get("actualStartTime"), "| etiket", s.get("tags", [])[:12]); print("   ", re.sub(r"\s+", " ", s["description"])[:1700]); ch[s["channelId"]] = s["channelTitle"]
for c, ad in list(ch.items())[:9]:
    try:
        C = al("channels", part="contentDetails,statistics,snippet", id=c)["items"][0]; u = C["contentDetails"]["relatedPlaylists"]["uploads"]; P = [x["contentDetails"]["videoId"] for x in al("playlistItems", part="contentDetails", playlistId=u, maxResults=30)["items"]]; W = al("videos", part="snippet,liveStreamingDetails,statistics,player", id=",".join(P), maxHeight=1000)["items"]; Y = [w for w in W if w.get("liveStreamingDetails", {}).get("actualStartTime")]
        print("\n== KANAL", ad, "abone", C["statistics"].get("subscriberCount"), "açılış", C["snippet"]["publishedAt"][:10], "toplam görüntülenme", C["statistics"].get("viewCount"), "| son 30 yayının", len(Y), "tanesi canlı")
        for w in Y[:9]: q = w.get("player", {}); print("   ", w["liveStreamingDetails"]["actualStartTime"][:16], w["statistics"].get("viewCount"), "DİKEY" if int(q.get("embedHeight", 0)) > int(q.get("embedWidth", 0)) else "yatay", w["snippet"]["title"][:80])
    except Exception as e: print("kanal", ad, e)
os.makedirs("rakip_kapak", exist_ok=True)
for i, v in enumerate(V[:12]): urllib.request.urlretrieve(v["snippet"]["thumbnails"].get("maxres", v["snippet"]["thumbnails"]["high"])["url"], f"rakip_kapak/{v['id']}.jpg")
