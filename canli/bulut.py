# -*- coding: utf-8 -*-
# İller Savaşı canlı yayını buluttan (23 Ara 2026, Levent: "Kur"). Yayını YouTube'da açar, hazır maçları gönderir, bitince kapatır.
# Yayın anahtarını YouTube'dan kendisi alır; anahtar hiçbir yere yazılmaz ve ekrana basılmaz.
# GIZLILIK=private (varsayılan) | unlisted | public. public yalnız ONAY=yayinla ile açılır (gün ve saati Levent onaylar).
# DENEME=1: her maçtan 40 sn. BASLANGIC=2026-12-27T20:00:00+03:00: o saate kadar bekler (boşsa hemen).
import datetime as dt, os, subprocess, sys, threading, time
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [BURA, os.path.dirname(BURA)]
import yayin, yt_ortak
API = "https://www.googleapis.com/youtube/v3/"; yaz = yayin.yaz
BASLIK = "CANLI 🔴 81 İl Kapışıyor! " + ("Şehrini Yaz, İlin Güçlensin" if os.environ.get("DESTEK") == "1" else "Senin İlin Kazanacak mı?") + " | İller Savaşı"
ACIKLAMA = """7 bölge ve 81 il finali, toplam 8 maç! Hangi şehirdensin? Sohbete yaz, iline destek ol! 🔥

🗺️ Marmara, Ege, İç Anadolu, Akdeniz, Karadeniz, Güneydoğu, Doğu Anadolu ve büyük final: 81 il tek haritada.
⏳ Kum saati bitince toprağı en küçük olan il elenir. Son kalan şampiyon olur.

Maçlar önceden hazırlanmış oyun simülasyonudur, sonuçlar rastgeledir; sohbetteki yorumlar sonucu değiştirmez.

#illersavasi #81il #canlıyayın"""

DESTEK = os.environ.get("DESTEK") == "1"      # maç canlı hesaplanır, sohbete yazılan şehir güçlenir (27 Ara 2026)
if DESTEK: ACIKLAMA = ACIKLAMA.replace("Maçlar önceden hazırlanmış oyun simülasyonudur, sonuçlar rastgeledir; sohbetteki yorumlar sonucu değiştirmez.", "💪 Sohbete şehrini yazan herkes iline güç verir, sonuç yayında belli olur! Herkesin desteği eşittir, ücretsizdir. Aynı kişinin desteği 25 saniyede bir tam sayılır.\n\nBu bir oyundur; sonuçlar şans ve sohbetteki desteklerle oluşur. Sunucu yapay zekâdır.")

# 28 Ara 2026 (Levent: "rakipleri incele, sunucuyu geliştir"): dikey sahne + şehir atkısı + kişileri tanıyan, canlı konuşan sunucu (canli/uzman)
UZMAN = os.environ.get("UZMAN") == "1"
if UZMAN:
    BASLIK = "ŞEHRİNİ YAZ, ATKISINI TAKSIN! 🧣 CANLI 🔴 81 İl Kapışıyor | İller Savaşı"
    ACIKLAMA = """Şehrini sohbete yaz: sunucu şehrinin atkısını taksın, ilin haritada güçlensin! 🧣💪
Soru sor, sesli cevap versin. Memleketinden bir şey anlatsın.

🗺️ Önce 7 bölge, en sonda 81 il finali. Kum saati bitince toprağı en küçük il elenir, son kalan şampiyon olur.
⚡ Ortak hedef dolunca ALTIN DAKİKA: bütün destekler iki kat.
❓ Bilgi yarışı: cevabı sohbete yaz, sıralamaya gir; doğru bilenin ili güçlenir.
📅 Her Cuma ve Pazar 20:00

Herkesin desteği eşittir ve ücretsizdir; aynı kişinin desteği 25 saniyede bir tam sayılır. Bu bir oyundur, ödül yoktur; sonuçlar şans ve sohbetteki desteklerle oluşur.
🤖 Sunucu yapay zekâdır, sesi bilgisayarla üretilir. Yanılabilir.
🔒 "Beni hatırla" yazarsan görünen adın ve şehrin bir sonraki yayında seni tanımak için en çok 30 gün şifreli saklanır; "beni unut" yazınca silinir. Yazmayanların bilgisi saklanmaz. Lütfen sohbete telefon, adres, okul gibi özel bilgi yazma.

#81il #illersavasi #canlıyayın #şehriniyaz"""


def cagir(yol, govde=None, method=None):
    k, _, c = yt_ortak.istek(API + yol, headers={"Authorization": "Bearer " + yt_ortak.erisim_anahtari("ilturnuva")}, json_govde=govde, method=method or ("POST" if govde is not None else "GET"))
    if k >= 300 or (isinstance(c, dict) and "error" in c):
        e = c.get("error", {}) if isinstance(c, dict) else {}; raise RuntimeError(f"YouTube {yol.split('?')[0]} {k}: {e.get('message')} {[x.get('reason') for x in e.get('errors', [])]}")
    return c
def olustur(gizlilik, bas):
    return cagir("liveBroadcasts?part=snippet,status,contentDetails", {"snippet": {"title": ("DENEME " if gizlilik == "private" else "") + BASLIK, "description": ACIKLAMA, "scheduledStartTime": bas.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
        "status": {"privacyStatus": gizlilik, "selfDeclaredMadeForKids": False}, "contentDetails": {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": True, "recordFromStart": True, "monitorStream": {"enableMonitorStream": False}, "latencyPreference": "low" if UZMAN else "normal"}})["id"]
def ac(y, yeni):
    """akış oluşturur, yayına bağlar → (akış kimliği, adres, anahtar)"""
    try:
        a = cagir("liveStreams?part=snippet,cdn,contentDetails", {"snippet": {"title": "İller Savaşı bulut"}, "cdn": {"ingestionType": "rtmp", "resolution": "variable" if UZMAN else "720p", "frameRate": "variable" if UZMAN else "30fps"}, "contentDetails": {"isReusable": False}})
        cagir(f"liveBroadcasts/bind?part=id&id={y}&streamId={a['id']}", {})
    except Exception:
        if yeni: sil(y)      # planlı (duyurulmuş) yayın asla silinmez
        raise
    i = a["cdn"]["ingestionInfo"]; return a["id"], i.get("rtmpsIngestionAddress") or i["ingestionAddress"], i["streamName"]
def sil(y):
    try: cagir("liveBroadcasts?id=" + y, method="DELETE")
    except Exception as e: yaz("silinemedi:", e)
def durum(y, a):
    b = cagir("liveBroadcasts?part=status&id=" + y)["items"][0]["status"]["lifeCycleStatus"]; s = cagir("liveStreams?part=status&id=" + a)["items"][0]["status"]; h = s.get("healthStatus", {}); return b, s.get("streamStatus"), h.get("status"), [x.get("type") for x in h.get("configurationIssues", [])]
def kapat(y):
    for _ in range(3):
        d = cagir("liveBroadcasts?part=status&id=" + y)["items"][0]["status"]["lifeCycleStatus"]
        if d == "complete": return d
        if d in ("live", "testing"):
            try: cagir(f"liveBroadcasts/transition?part=status&broadcastStatus=complete&id={y}", {})
            except Exception as e: yaz("kapatma:", e)
        time.sleep(BEKLE)
    return cagir("liveBroadcasts?part=status&id=" + y)["items"][0]["status"]["lifeCycleStatus"]
PLAN = os.path.join(BURA, "plan.json")
GUNLER = (4, 6)      # 27 Ara 2026 (Levent: "Uygun"): her Cuma ve Pazar 20:00, destekli yayın
def siradaki(simdi=None):
    """en az 6 saat sonraki ilk Cuma/Pazar 20:00"""
    tr = dt.timezone(dt.timedelta(hours=3)); s = (simdi or dt.datetime.now(tr)).astimezone(tr)
    for i in range(9):
        g = (s + dt.timedelta(days=i)).replace(hour=20, minute=0, second=0, microsecond=0)
        if g.weekday() in GUNLER and g - s > dt.timedelta(hours=6): return g
def planla():
    """herkese açık yayını önceden duyurur (izleyici hatırlatma kurabilir) → plan.json"""
    import json
    if os.environ.get("ONAY") != "yayinla": sys.exit("Levent'in onayı gerekir (ONAY=yayinla)")
    e = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    if e.get("id") and dt.datetime.fromisoformat(e["baslangic"]) > dt.datetime.now(dt.timezone.utc): yaz("Plan zaten var:", e["baslangic"]); return
    bas = dt.datetime.fromisoformat(os.environ["BASLANGIC"]) if os.environ.get("BASLANGIC") else siradaki()
    for x in cagir("liveBroadcasts?part=snippet,status&mine=true&maxResults=50").get("items", []):      # aynı saate ikinci duyuru açılmasın
        if x["status"]["privacyStatus"] == "public" and x["status"]["lifeCycleStatus"] in ("created", "ready") and abs((dt.datetime.fromisoformat(x["snippet"]["scheduledStartTime"].replace("Z", "+00:00")) - bas).total_seconds()) < 7200: json.dump({"id": x["id"], "baslangic": bas.isoformat()}, open(PLAN, "w")); yaz("Bu saatte duyurulmuş yayın var, plan ona bağlandı:", x["id"]); return
    y = olustur("public", bas); json.dump({"id": y, "baslangic": bas.isoformat()}, open(PLAN, "w")); yaz("Planlandı: https://youtube.com/live/" + y); kapak(y)
def kapak(y):
    k, _, c = yt_ortak.istek("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + y, method="POST", ham=open(os.path.join(BURA, "yayin-kapak.jpg"), "rb").read(), headers={"Authorization": "Bearer " + yt_ortak.erisim_anahtari("ilturnuva"), "Content-Type": "image/jpeg"}); yaz("Kapak:", k, "" if k == 200 else str(c)[:200])
def tazele():
    """duyurulmuş yayının başlığını, açıklamasını, gecikme ayarını ve kapağını güncel hâle getirir"""
    import json; e = json.load(open(PLAN)); x = cagir("liveBroadcasts?part=snippet,contentDetails,status&id=" + e["id"])["items"][0]
    if x["status"]["lifeCycleStatus"] not in ("created", "ready"): yaz("Yayın başlamış ya da bitmiş, dokunulmadı"); return
    cagir("liveBroadcasts?part=snippet", {"id": e["id"], "snippet": {"title": BASLIK, "description": ACIKLAMA, "scheduledStartTime": x["snippet"]["scheduledStartTime"]}}, "PUT"); yaz("Başlık ve açıklama yenilendi:", BASLIK); c = x["contentDetails"]
    try: cagir("liveBroadcasts?part=contentDetails", {"id": e["id"], "contentDetails": {**{k: c[k] for k in ("enableAutoStart", "enableAutoStop", "enableDvr", "recordFromStart", "enableEmbed", "enableContentEncryption", "enableClosedCaptions", "startWithSlate") if k in c}, "monitorStream": {"enableMonitorStream": False}, "latencyPreference": "low"}}, "PUT"); yaz("Düşük gecikme açıldı")
    except Exception as z: yaz("Gecikme ayarı değişmedi:", str(z)[:160])
    kapak(e["id"])
BEKLE = float(os.environ.get("CANLI_BEKLE", "15"))


def gonder(L, top, key, bas=0.):
    kop = 0
    while True:
        bitti, bas2, h = yayin.gonder(L, bas, key, top)
        if bitti: return True
        kop = kop + 1 if bas2 - bas < 20 else 1; bas = bas2
        if kop >= 8: yaz("Bağlanamadı:", h); return False
        yaz(f"  Bağlantı koptu, {4 * kop} sn sonra kaldığı yerden devam ({h})"); time.sleep(4 * kop)
def maclar(deneme):
    L = []
    for a in yayin.SIRA:
        y = os.path.join(BURA, "maclar", f"canli-{a}.mp4")
        if not os.path.exists(y): sys.exit("Eksik maç: " + a)
        if deneme: k = os.path.join(BURA, "maclar", f"kisa-{a}.mp4"); subprocess.run([yayin.FF, "-v", "error", "-y", "-i", y, "-t", "40", "-c", "copy", k], check=True); y = k
        L.append((a, y, yayin.sure(y)))
    return L
def sohbet_dene(y):
    """yalnız gizli denemede: kanalın kendi adıyla sohbete örnek mesaj yazar, okuma ve cevap uçtan uca sınanır"""
    time.sleep(45)
    try:
        k = cagir("liveBroadcasts?part=snippet&id=" + y)["items"][0]["snippet"]["liveChatId"]
        for m in (("Bursa", "Kahramanmaraş", "beni hatırla", "sen evli misin", "en sevdiğin yemek ne", "Karadeniz ne zaman", "bugün işten çok yorgun geldim", "Bursa kaçıncı", "dünyanın en uzun nehri hangisi", "Van", "bana bir fıkra anlat", "bursa") if UZMAN else ("Bursa", "Edirne", "Bursa kaçıncı", "Karadeniz ne zaman", "sen robot musun", "Trabzon", "Yalova") if DESTEK else ("selam Bursadan", "nasılsın", "Edirne kaçıncı", "sen robot musun", "iyi akşamlar", "Trabzonluyum")): cagir("liveChat/messages?part=snippet", {"snippet": {"liveChatId": k, "type": "textMessageEvent", "textMessageDetails": {"messageText": m}}}); yaz("  deneme mesajı:", m); time.sleep(25)
    except Exception as e: yaz("  deneme mesajı yazılamadı:", e)

def destekli(L, deneme, sira=None):
    if UZMAN:
        sys.path.insert(0, os.path.join(BURA, "uzman")); import sahne; d = sahne.UzmanYayin(sira or (["marmara", "karadeniz", "turkiye"] if deneme else None), hedef=110 if deneme else None, sayim=None if sira else 45 if deneme else 180, konusan=int(os.environ.get("KONUSAN") or 0)); d.uzun = {a: s for a, _, s in L}; d.son_an = float(os.environ.get("IS_BAS") or time.time()) + 328 * 60; return d
    import destek; d = destek.DestekYayin(sira or (["marmara", "karadeniz", "turkiye"] if deneme else None), hedef=110 if deneme else None, bekleme=None if sira else next(((y, t) for a, y, t in L if a == "bekleme"), None)); d.uzun = {a: s for a, _, s in L}; return d


def main():
    if os.environ.get("MOD") == "planla": planla(); return
    if os.environ.get("MOD") == "tazele": tazele(); return
    plan = None
    if os.environ.get("MOD") == "planli":
        import json; plan = json.load(open(PLAN)) if os.path.exists(PLAN) else None
        if not plan: yaz("Planlı yayın yok"); return
        kal = (dt.datetime.fromisoformat(plan["baslangic"]) - dt.datetime.now(dt.timezone.utc)).total_seconds(); z = cagir("liveBroadcasts?part=status&id=" + plan["id"]).get("items") or [{}]; z = z[0].get("status", {}).get("lifeCycleStatus")
        if z not in ("created", "ready"): yaz("Yayın zaten yapılmış ya da silinmiş:", z); return
        if kal > 3.7 * 3600 or kal < -2 * 3600: yaz("Yayın saati uygun değil, kalan sn:", int(kal)); return
    giz = os.environ.get("GIZLILIK") or "private"; deneme = os.environ.get("DENEME") == "1"
    if giz not in ("private", "unlisted", "public"): sys.exit("geçersiz gizlilik")
    if giz == "public" and not plan and (os.environ.get("ONAY") != "yayinla" or deneme): sys.exit("Herkese açık yayın için Levent'in gün ve saat onayı gerekir (ONAY=yayinla, DENEME kapalı)")
    if plan: giz, deneme = "public", False
    L = maclar(deneme); top = sum(s for _, _, s in L); yaz(f"{len(L)} bölüm, {yayin.dk(top)}, {giz}")
    sun = None
    if os.environ.get("SUNUCU") == "1":      # yapay zekâ sunucu + sohbet (27 Ara 2026). Hazırlanamazsa yayın sunucusuz, eski hâliyle çıkar
        try: sun = destekli(L, deneme) if DESTEK else __import__("sunucu_yayin").Yayin(L)
        except Exception as e: import traceback; traceback.print_exc(); yaz("Sunucu hazırlanamadı, sunucusuz devam:", e)
    simdi = dt.datetime.now(dt.timezone.utc); b = plan["baslangic"] if plan else os.environ.get("BASLANGIC"); bas = dt.datetime.fromisoformat(b) if b else simdi + dt.timedelta(seconds=60)
    if bas.tzinfo is None or (bas < simdi and not plan) or (bas - simdi).total_seconds() + top > 5.4 * 3600: sys.exit("Başlangıç geçmişte ya da çok ileride (iş en çok 6 saat sürebilir)")
    y = plan["id"] if plan else olustur(giz, bas); a, adres, key = ac(y, not plan); yaz("Yayın açıldı: https://youtube.com/live/" + y); yayin.ADRES = adres.rstrip("/") + "/"; g = os.environ.get("GITHUB_STEP_SUMMARY"); g and open(g, "a").write(f"https://youtube.com/live/{y} ({giz})\n")
    if hasattr(sun, "hazirla"): sun.hazirla()
    if b: time.sleep(max(0, (bas - dt.datetime.now(dt.timezone.utc)).total_seconds()))
    dur = threading.Event(); gor = []
    def izle():
        while not dur.wait(BEKLE * 2):
            try: d = durum(y, a); gor.append(d); yaz("  YouTube:", *d)
            except Exception as e: yaz("  durum okunamadı:", e)
    threading.Thread(target=izle, daemon=True).start()
    ok = False; gel = 0.
    if sun:
        try:
            sun.sohbet_ac(cagir, y)
            if os.environ.get("SOHBET_DENE") == "1" and giz == "private": threading.Thread(target=sohbet_dene, args=(y,), daemon=True).start()
            sun.calistir(key, yayin.ADRES); ok = True
        except Exception as e:
            import traceback; traceback.print_exc(); gel = getattr(sun, "t_yayin", 0.); sun.birak()
            if DESTEK:      # önce destekli hâliyle kaldığı maçtan bir kez daha dener
                try: os.environ.pop("BOZ", None); yaz("Destekli yayın yeniden başlıyor:", e); s2 = destekli(L, deneme, sun.sira[sun.no:]); UZMAN and s2.devral(sun); os.environ["KARE_BAS"] = "500"; s2.t_yayin = gel; sun = s2; sun.sohbet_ac(cagir, y); sun.calistir(key, yayin.ADRES, kum=gel); ok = True
                except Exception as e2: traceback.print_exc(); gel = getattr(sun, "t_yayin", gel); sun.birak(); e = e2
            if not ok: yaz("Sunuculu yayın durdu, sunucusuz devam:", e)
    try: ok = ok or gonder(L, top, key, gel)
    finally: dur.set(); time.sleep(min(20, BEKLE)); son = kapat(y); yaz("Son durum:", son)
    canli = any(d[0] == "live" for d in gor); yaz("YouTube'da canlı göründü:", canli)
    if not (ok and canli and son == "complete"): sys.exit("Yayın sorunsuz tamamlanmadı")
    yaz("TAMAM")
if __name__ == "__main__": main()
