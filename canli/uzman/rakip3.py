# -*- coding: utf-8 -*-
"""Bütün kanallar için canlı yayın rakipleri: her konuda en çok izlenen canlılar, dikey/yatay, dakikada görüntülenme (yalnız herkese açık bilgi)"""
import json, os, re, statistics, urllib.request, urllib.parse, datetime as dt
A = "https://www.googleapis.com/youtube/v3/"; KEY = os.environ["YT_API_KEY"].strip(); harc = 0
def al(yol, bedel=1, **p):
    global harc; harc += bedel; p["key"] = KEY
    try: return json.loads(urllib.request.urlopen(A + yol + "?" + urllib.parse.urlencode(p), timeout=40).read())
    except Exception as e: print("  !", yol, str(e)[:120]); return {}
z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")); son90 = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
S = {"Kasa Kurgu (dedektif)": [("katil kim canlı yayın bilmece", "TR"), ("murder mystery live chat solve", "US")], "Gizli Tarih Dosyası": [("osmanlı tarihi canlı yayın", "TR"), ("tarih bilgi yarışması canlı", "TR")], "Drama Bite (hikâye)": [("hikaye anlatımı canlı yayın", "TR"), ("reddit stories live 24/7", "US")],
     "Kanal Deneyi": [("youtube kanal inceleme canlı yayın", "TR"), ("yapay zeka canlı yayın sohbet", "TR")], "Ring Out Race": [("type your country live marble race", "US"), ("countryballs live elimination", "US")], "History Maps": [("history map live stream empire", "US"), ("guess the country live quiz", "US")], "Bilgi yarışması": [("bilgi yarışması canlı yayın", "TR"), ("live trivia quiz chat answers", "US")]}
V = {}
for k, L in S.items():
    for q, b in L:
        for tur in ("completed", "live"):
            for x in al("search", 100, part="id", q=q, type="video", eventType=tur, order="viewCount", maxResults=15, regionCode=b, **({"publishedAfter": son90} if tur == "completed" else {})).get("items", []): V.setdefault(x["id"]["videoId"], (k, tur))
ids = list(V); W = []
for i in range(0, len(ids), 50): W += al("videos", part="snippet,liveStreamingDetails,statistics,player", id=",".join(ids[i:i + 50]), maxHeight=1000).get("items", [])
for k in S:
    print("\n=====", k); L = []
    for v in W:
        if V[v["id"]][0] != k or not v.get("liveStreamingDetails", {}).get("actualStartTime"): continue
        l, t, p = v["liveStreamingDetails"], v["statistics"], v.get("player", {}); g = int(t.get("viewCount", 0)); su = (z(l["actualEndTime"]) - z(l["actualStartTime"])).total_seconds() / 60 if l.get("actualEndTime") else None; w, h = int(p.get("embedWidth", 0)), int(p.get("embedHeight", 0)); L.append((int(l.get("concurrentViewers", 0)), g, "DİKEY" if h > w > 0 else "yatay" if w else "?", round(su) if su else None, v))
    for iz, g, yon, su, v in sorted(L, key=lambda x: -x[1])[:7]: print(f"  {g:>9} görüntülenme | {yon} | {su or 'canlı'} dk | izleyen {iz} | {v['snippet']['channelTitle'][:26]} | {v['snippet']['title'][:88]} | {re.sub(chr(10), ' ', v['snippet']['description'])[:150]}")
    d = [g for _, g, y, _, _ in L if y == "DİKEY"]; ya = [g for _, g, y, _, _ in L if y == "yatay"]; print("  -> dikey", len(d), "ortanca", round(statistics.median(d)) if d else "-", "| yatay", len(ya), "ortanca", round(statistics.median(ya)) if ya else "-")
print("\nharcanan birim", harc)
