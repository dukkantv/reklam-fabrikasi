# Lezzet Savaşı: iller, tescilli yemekler, takvim, oy sayımı. (23 Ara 2026, Levent: "adaletli kurallar olsun, herkes önceden bilsin")
import datetime as dt, hashlib, json, os, re, sys, glob
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); TR = dt.timezone(dt.timedelta(hours=3)); DURUM = f"{BURA}/durum.json"
CAN, EN_COK = 100, 20
# il: ekran adı, konuşma adı, arama sözcükleri (yorumda), renk, yemekler (kod, ekran adı, konuşma adı, arama sözcükleri). Hepsi coğrafi işaret tescilli.
IL = {
 "adana": ("ADANA", "Adana", ["adana"], (230, 57, 50), [("adanakebap", "ADANA KEBABI", "Adana kebabı", ["adana keb", "kebap", "kebab"]), ("bicibici", "BİCİ BİCİ", "bici bici", ["bici"]), ("iclikofte", "İÇLİ KÖFTE", "içli köfte", ["içli", "icli"])]),
 "urfa": ("URFA", "Urfa", ["urfa", "şanlıurfa", "sanlıurfa"], (255, 170, 20), [("cigkofte", "ÇİĞ KÖFTE", "çiğ köfte", ["çiğ köf", "çiğköf", "cig kof", "cigkof"]), ("cigerkebabi", "CİĞER KEBABI", "ciğer kebabı", ["ciğer", "ciger"]), ("patlicankebap", "PATLICANLI KEBAP", "patlıcanlı kebap", ["patlıcan", "patlican"])]),
 "antep": ("ANTEP", "Antep", ["antep", "gaziantep", "g.antep"], (120, 185, 40), [("baklava", "BAKLAVA", "baklava", ["baklava"]), ("beyran", "BEYRAN", "beyran", ["beyran"]), ("lahmacun", "LAHMACUN", "lahmacun", ["lahmacun"])]),
 "hatay": ("HATAY", "Hatay", ["hatay", "antakya"], (150, 70, 220), [("kunefe", "KÜNEFE", "künefe", ["künefe", "kunefe"]), ("tepsikebabi", "TEPSİ KEBABI", "tepsi kebabı", ["tepsi"]), ("kaytaz", "KAYTAZ BÖREĞİ", "kaytaz böreği", ["kaytaz"])]),
 "bursa": ("BURSA", "Bursa", ["bursa"], (30, 150, 70), [("bursadoner", "BURSA DÖNER KEBABI", "Bursa döner kebabı", ["döner", "doner", "iskender"]), ("inegol", "İNEGÖL KÖFTE", "İnegöl köfte", ["inegöl", "inegol"]), ("kestane", "KESTANE ŞEKERİ", "kestane şekeri", ["kestane"])]),
 "kayseri": ("KAYSERİ", "Kayseri", ["kayseri"], (40, 110, 230), [("manti", "KAYSERİ MANTISI", "Kayseri mantısı", ["mantı", "manti"]), ("pastirma", "PASTIRMA", "pastırma", ["pastırma", "pastirma"]), ("yaglama", "YAĞLAMA", "yağlama", ["yağlama", "yaglama"])]),
 "trabzon": ("TRABZON", "Trabzon", ["trabzon"], (140, 25, 60), [("akcaabat", "AKÇAABAT KÖFTESİ", "Akçaabat köftesi", ["akçaabat", "akcaabat"]), ("kuymak", "KUYMAK", "kuymak", ["kuymak"]), ("sutlac", "HAMSİKÖY SÜTLACI", "Hamsiköy sütlacı", ["sütla", "sutla", "hamsiköy", "hamsikoy"])]),
 "rize": ("RİZE", "Rize", ["rize"], (20, 140, 170), [("muhlama", "MUHLAMA", "muhlama", ["muhlama", "mıhlama", "mihlama"]), ("fasulye", "ÇAYELİ KURU FASULYE", "Çayeli kuru fasulyesi", ["fasulye"]), ("rizesimidi", "RİZE SİMİDİ", "Rize simidi", ["simit", "simid"])])}
CEYREK = [("adana", "urfa"), ("antep", "hatay"), ("bursa", "kayseri"), ("trabzon", "rize")]
# (gün, tür, no) — hepsi 16:00'da yayında; oy, maç günü 10:00'da kapanır
TAKVIM = {"2026-12-23": ("lansman", 0)}
for i in range(4): TAKVIM[f"2026-12-{24 + i}"] = ("secim", i); TAKVIM[f"2026-12-{28 + i}"] = ("ceyrek", i)
TAKVIM.update({"2027-01-01": ("yari", 0), "2027-01-02": ("yari", 1), "2027-01-03": ("final", 0)})
GUN = {v: k for k, v in TAKVIM.items()}
KURAL = f"""📜 KURALLAR (baştan belli, turnuva boyunca değişmez)
1) 8 il, her ilden coğrafi işaret tescilli 3 yemek.
2) Oyunu YouTube veya Instagram yorumuna yaz. Bir videoda kişi başı 1 oy: ilk geçerli yorumun sayılır. Kanalın kendi yorumu sayılmaz.
3) İlinin en çok oy alan yemeği yarışır. Eşitlik olursa veya hiç oy gelmezse kura çekilir.
4) Her yemek {CAN} canla başlar. İline gelen her oy +1 can, en çok +{EN_COK}. Hız ve güç herkeste aynı.
   Sahaya rastgele acı biber (üç vuruş iki kat) ve ayran (can tazeler) çıkar, iki tabağa eşit uzaklıkta doğar. 24. saniyeden sonra bütün vuruşlar iki kat sayılır. 42 saniyede bitmezse canı çok olan kazanır, canlar eşitse tek vuruşluk uzatma oynanır.
5) Sonraki turlarda ilinin adını yaz, her oy yine +1 can. Can her turda sıfırdan hesaplanır.
6) Oylar maç günü saat 10:00'da kapanır.
7) Her maç bir kez oynanır. Sonuç ne çıkarsa o yayınlanır.

📅 TAKVİM (her gün 16:00)
24-27 Aralık: yemeğini seç
28-31 Aralık: çeyrek final
1-2 Ocak: yarı final
3 Ocak: BÜYÜK FİNAL

⚔️ EŞLEŞMELER: Adana-Urfa, Antep-Hatay, Bursa-Kayseri, Trabzon-Rize"""

def oku(): return json.load(open(DURUM, encoding="utf-8")) if os.path.exists(DURUM) else {"yapilan": {}, "secilen": {}, "kazanan": {}}
def yaz(d): json.dump(d, open(DURUM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def rakipler(d, tur, no):
    if tur in ("secim", "ceyrek"): return CEYREK[no]
    if tur == "yari": return d["kazanan"][f"ceyrek{2 * no}"], d["kazanan"][f"ceyrek{2 * no + 1}"]
    return d["kazanan"]["yari0"], d["kazanan"]["yari1"]
def kucuk(s): return s.replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")
def _var(m, L): m2 = m.replace("ı", "i"); return any(re.search(r"(?<![a-zçğıöşü])" + re.escape(a), m) or re.search(r"(?<![a-zçğıöşü])" + re.escape(a.replace("ı", "i")), m2) for a in L)
def secim_oyu(metin, cift):
    """1-6 rakamı veya yemek adı → (il, yemek sırası); yalnız il adı → (il, None): can verir ama yemek seçmez; belirsizse None"""
    m = kucuk(metin); r = set(re.findall(r"(?<!\d)[1-6](?!\d)", m)); s = set()
    if len(r) == 1: k = int(r.pop()) - 1; return cift[k // 3], k % 3
    if len(r) > 1: return None
    for i in cift:
        for j, y in enumerate(IL[i][4]):
            if _var(m, y[3]): s.add((i, j))
    if len(s) > 1 and ("adana", 0) in s and "adana" not in m: s.discard(("adana", 0))      # "ciğer kebabı" Adana kebabı sayılmaz
    if len(s) == 1:
        x = s.pop()
        if x == ("adana", 0) and "urfa" in m and "adana" not in m: return "urfa", None
        return x
    if s: return None
    k = [i for i in cift if _var(m, IL[i][2])]; return (k[0], None) if len(k) == 1 else None
def destek_oyu(metin, iller, secilen):
    m = kucuk(metin); k = [i for i in iller if _var(m, IL[i][2])]
    if not k: k = [i for i in iller if _var(m, [a for a in IL[i][4][secilen[i]][3] if a not in ("kebap", "kebab")])]
    return k[0] if len(k) == 1 else None
def yorumlar(kid, son):
    """[(kişi, metin)] zaman sırasıyla. Okunamazsa HATA verir: okunamayan oy sıfır sayılmaz."""
    sys.path.insert(0, KOK); from yt_ortak import erisim_anahtari, istek; from ig_ortak import API, ig_hesap; import urllib.parse as up
    p = next((q for q in (f"{KOK}/kuyruk/{kid}.json", f"{KOK}/kuyruk/arsiv/{kid}.json") if os.path.exists(q)), None)
    if not p: raise RuntimeError("kuyruk kaydı yok: " + kid)
    k = json.load(open(p, encoding="utf-8")); R = []; t0 = lambda z: dt.datetime.fromisoformat(z.replace("Z", "+00:00").replace("+0000", "+00:00"))
    if not k.get("video_id"): raise RuntimeError("video YouTube'a yüklenmemiş: " + kid)
    h = {"Authorization": "Bearer " + erisim_anahtari("ilturnuva")}; kod, _, v = istek("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true", headers=h); biz = v["items"][0]["id"]; say = ""
    while True:
        kod, _, v = istek(f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={k['video_id']}&maxResults=100&textFormat=plainText&order=time" + (f"&pageToken={say}" if say else ""), headers=h)
        if kod != 200: raise RuntimeError(f"YouTube yorumları okunamadı {kod} {str(v)[:200]}")
        for x in v.get("items", []):
            s = x["snippet"]["topLevelComment"]["snippet"]; a = (s.get("authorChannelId") or {}).get("value")
            if a and a != biz: R.append((t0(s["publishedAt"]), "yt:" + a, s.get("textDisplay", "")))
        say = v.get("nextPageToken")
        if not say: break
    if k.get("ig_id"):
        g = ig_hesap("ilturnuva"); u = f"{API}/{k['ig_id']}/comments?fields={up.quote('text,username,timestamp', safe=',')}&limit=50&access_token={g['token']}"
        while u:
            kod, _, v = istek(u)
            if kod != 200: raise RuntimeError(f"Instagram yorumları okunamadı {kod}")
            for x in v.get("data", []):
                if x.get("username") and x["username"] != g.get("kullanici"): R.append((t0(x["timestamp"]), "ig:" + x["username"], x.get("text", "")))
            u = (v.get("paging") or {}).get("next")
    return [(a, m) for t, a, m in sorted(R) if t < son]
def kapanis(gun): return dt.datetime.fromisoformat(gun + "T10:00:00+03:00")
def tohum(*a): return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8], 16)
def ceyrek_say(Y, cift):
    """→ {il: [oy, oy, oy]}, {il: toplam can oyu}"""
    oy = {i: [0, 0, 0] for i in cift}; top = {i: 0 for i in cift}; gor = set()
    for a, m in Y:
        if a in gor: continue
        x = secim_oyu(m, cift)
        if x: gor.add(a); top[x[0]] += 1
        if x and x[1] is not None: oy[x[0]][x[1]] += 1
    return oy, top
def destek_say(YL, iller, secilen):
    """her videoda kişi başı bir oy"""
    top = {i: 0 for i in iller}
    for Y in YL:
        gor = set()
        for a, m in Y:
            if a in gor: continue
            x = destek_oyu(m, iller, secilen)
            if x: gor.add(a); top[x] += 1
    return top
def yemek_sec(oy, il, gun):
    m = max(oy); a = [j for j in range(3) if oy[j] == m]; return (a[0], False) if len(a) == 1 else (a[tohum("kura", gun, il, *oy) % len(a)], True)
