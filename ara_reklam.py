"""Uzun videolarda kendi uygulamalarımızın kısa tanıtımı (28 Ara 2026, Levent: "uzun videoların arasına bizim uygulamaların reklamını koy").

- Yalnız YouTube'a giden kopyaya girer (yt_kuyruk.youtube_yukle). Kuyruktaki dosya temiz kalır: TikTok, Instagram, Facebook etkilenmez.
- Videonun ortasına en yakın bölüm geçişinde, sesin en sessiz anında araya girer; sonraki bölüm saatleri kaydırılır.
- Uyku belgesellerine, İngilizce kanallara ve 20 dakikayı aşan videolara reklam girmez (Türkçe olanların açıklamasında link yine olur).
- Hata olursa video reklamsız yüklenir. Bir video için kapatmak: kayıtta "ara_reklam": "yok". Tamamen kapatmak: ACIK = False.
- Reklam dosyaları: tanitim/ara-<uygulama>.mp4 (1920x1080, 30 fps, tam saniye, -18 LUFS).

Kullanım: python3 ara_reklam.py eski [en çok kaç video]   → yayındaki/planlı uzun videoların açıklamasına Play Store linki koyar.
"""
import array, datetime as dt, json, math, os, re, subprocess, sys, zlib

ACIK = True
KOK = os.path.dirname(os.path.abspath(__file__))
UYGULAMA = {
    "ezan": ("Ezan Vakti, Kaza, Borç Defteri", "tv.dukkan.borckaza"),
    "akil": ("Akıl Var Mı? bulmaca oyunu", "tv.dukkan.akilvarmi"),
    "dolmus": ("Dolmuş Durağı bulmaca oyunu", "tv.dukkan.dolmusduragi"),
}
KANAL = {"gizlitarih": ["ezan"], "kasakurgu": ["akil"], "dramabite": ["dolmus"], "ilturnuva": ["dolmus"],
         "dukkantv": ["ezan", "akil", "dolmus"]}
EN_KISA, EN_UZUN = 180, 20 * 60
SAAT = re.compile(r"^(\W*)((?:\d{1,2}:)?\d{1,2}:\d{2})(?=\s)", re.M)


def sec(kanal, anahtar):
    """Kanalın uygulaması; birden çoksa anahtara (kayıt/video id) göre dağılır. Kanal listede yoksa None."""
    L = KANAL.get(kanal)
    return L[zlib.crc32(anahtar.encode()) % len(L)] if L else None


def link(app):
    return "https://play.google.com/store/apps/details?id=" + UYGULAMA[app][1]


def satir(app):
    return f"📲 Uygulamamız: {UYGULAMA[app][0]} (ücretsiz) 👉 {link(app)}"


def aciklama_ekle(aciklama, app):
    """Play Store linkini ilk satıra koyar. Uygulama linki zaten varsa ya da 5000 bayt aşılacaksa dokunmaz."""
    if "play.google.com/store/apps" in aciklama:
        return aciklama
    yeni = satir(app) + "\n\n" + aciklama.lstrip()
    return yeni if len(yeni.encode("utf-8")) <= 5000 else aciklama


def _sn(s):
    t = 0
    for p in s.split(":"):
        t = t * 60 + int(p)
    return t


def _yaz(t, ornek):
    if t >= 3600:
        return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"
    return f"{t // 60:0{len(ornek.split(':')[0])}d}:{t % 60:02d}"


def bolumler(aciklama):
    return sorted({_sn(m.group(2)) for m in SAAT.finditer(aciklama)})


def saat_kaydir(aciklama, bolum, ek):
    """'bolum' saniyesinde ve sonrasında başlayan bölümleri ek saniye ileri alır."""
    return SAAT.sub(lambda m: m.group(1) + (_yaz(_sn(m.group(2)) + ek, m.group(2)) if _sn(m.group(2)) >= bolum
                                            else m.group(2)), aciklama)


def _probe(yol, alan, akis=None):
    k = ["ffprobe", "-v", "error"] + (["-select_streams", akis] if akis else []) + ["-show_entries", alan, "-of", "csv=p=0", yol]
    return subprocess.run(k, capture_output=True, text=True, check=True).stdout.strip().split("\n")[0].strip(",")


def _sessiz_an(video, bas, son, hedef):
    """[bas, son] aralığında 0,3 sn'lik en sessiz yerin ortası; hedefe yakınlık küçük bir artı sayılır."""
    ham = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{bas:.3f}", "-t", f"{son - bas:.3f}", "-i", video, "-vn", "-ac", "1",
                          "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = array.array("h", ham[:len(ham) // 2 * 2])
    n = 160                                                           # 20 ms
    g = [sum(x * x for x in a[i:i + n]) / n for i in range(0, len(a) - n, n)]
    p = 15
    if len(g) <= p:
        return hedef
    en = min(range(len(g) - p), key=lambda i: 10 * math.log10(sum(g[i:i + p]) / p + 1)
             + 1.5 * abs(bas + (i + p / 2) * .02 - hedef))
    return bas + (en + p / 2) * .02


def yer_bul(video, aciklama, sure):
    """(kesme anı, bölüm saniyesi). Ortaya en yakın bölüm başı; bölüm yoksa ortadaki en sessiz an."""
    aday = [b for b in bolumler(aciklama) if .3 * sure <= b <= .72 * sure]
    if aday:
        b = min(aday, key=lambda x: abs(x - .48 * sure))
        return _sessiz_an(video, b - 1.2, b + 1.6, b + .1), b
    an = _sessiz_an(video, .42 * sure, .58 * sure, .5 * sure)
    return an, math.ceil(an)


def _ses_duzeyi(video):
    c = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", c)
    return float(m[-1]) if m else -18.0


def araya_koy(video, cikti, app, aciklama):
    """Reklamlı kopyayı yazar, bölüm saatleri düzeltilmiş açıklamayı ve kesme anını döndürür. Süre uygun değilse None."""
    reklam = os.path.join(KOK, "tanitim", f"ara-{app}.mp4")
    sure, rs = float(_probe(video, "format=duration")), round(float(_probe(reklam, "stream=duration", "v:0")))
    if not EN_KISA <= sure <= EN_UZUN:
        return None
    w, h, fps = _probe(video, "stream=width,height,r_frame_rate", "v:0").split(",")[:3]
    if int(w) < int(h):
        return None
    an, bolum = yer_bul(video, aciklama, sure)
    pay, payda = map(int, fps.split("/"))
    an = round(an * pay / payda) * payda / pay                         # tam kare
    kazanc = max(-8.0, min(6.0, _ses_duzeyi(video) + 18.0))
    v = f"scale={w}:{h}:flags=lanczos,fps={fps},format=yuv420p,setsar=1,settb=AVTB,setpts=PTS-STARTPTS"
    a = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS"
    f = (f"[0:v]{v}[v0];[0:a]{a},afade=t=out:st={max(0, an - .15):.3f}:d=0.15,apad,atrim=0:{an:.4f}[a0];"
         f"[1:v]{v}[v1];[1:a]{a},volume={kazanc:.1f}dB,apad,atrim=0:{rs}[a1];"
         f"[2:v]{v}[v2];[2:a]{a},afade=t=in:d=0.15[a2];"
         "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", f"{an:.4f}", "-i", video, "-t", str(rs), "-i", reklam,
                    "-ss", f"{an:.4f}", "-i", video, "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", cikti], check=True, timeout=15 * 60)
    yeni = float(_probe(cikti, "format=duration"))
    if abs(yeni - sure - rs) > 1:
        raise RuntimeError(f"süre tutmadı: {sure:.1f} + {rs} != {yeni:.1f}")
    return saat_kaydir(aciklama, bolum, rs), an


def hazirla(kayit, yerel, aciklama):
    """youtube_yukle çağırır: (yüklenecek dosya, açıklama). Sorun çıkarsa video olduğu gibi yüklenir."""
    app = kayit.get("ara_reklam") or sec(kayit["kanal"], kayit["id"])
    if not ACIK or not kayit.get("uzun") or app not in UYGULAMA:
        return yerel, aciklama
    dosya = yerel
    if "uyku" not in (kayit["baslik"] + " " + " ".join(kayit.get("etiketler", []))).lower():
        try:
            cikti = os.path.splitext(yerel)[0] + "-yt.mp4"
            s = araya_koy(yerel, cikti, app, aciklama)
            if s:
                aciklama, an = s
                dosya = cikti
                kayit.update(ara_reklam=app, ara_reklam_an=round(an, 2))
                print(f"Ara reklam: {app}, {an:.1f}. saniye")
        except Exception as e:
            print("Ara reklam eklenemedi, video reklamsız yükleniyor:", str(e)[:250])
    return dosya, aciklama_ekle(aciklama, app)


def eski(en_cok=200):
    """Kanallardaki uzun (3 dk üstü) videoların açıklamasına Play Store linkini koyar; başka hiçbir alan değişmez."""
    from yt_ortak import erisim_anahtari, istek, yt
    toplam, hatali = 0, 0
    for kanal in KANAL:
        try:
            token = erisim_anahtari(kanal)
            liste = yt(token, "channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        except Exception as e:
            print(kanal, "atlandı:", str(e)[:150]); hatali += 1
            continue
        idler, sayfa = [], None
        while True:
            v = yt(token, "playlistItems", part="contentDetails", playlistId=liste, maxResults=50, **({"pageToken": sayfa} if sayfa else {}))
            idler += [i["contentDetails"]["videoId"] for i in v.get("items", [])]
            sayfa = v.get("nextPageToken")
            if not sayfa:
                break
        uzun = eklendi = vardi = 0
        for i in range(0, len(idler), 50):
            for it in yt(token, "videos", part="snippet,contentDetails,status", id=",".join(idler[i:i + 50])).get("items", []):
                m = re.fullmatch(r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", it["contentDetails"].get("duration", ""))
                sn, st = it["snippet"], it["status"]
                sure = sum(int(x or 0) * c for x, c in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0
                if sure <= EN_KISA or sn.get("liveBroadcastContent", "none") != "none" or \
                        not (st["privacyStatus"] == "public" or st.get("publishAt")):
                    continue
                uzun += 1
                eski_a = sn.get("description", "")
                yeni = aciklama_ekle(eski_a, sec(kanal, it["id"]))
                if yeni == eski_a:
                    vardi += 1
                    continue
                if toplam >= en_cok:
                    continue
                g = {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}
                kod, _, c = istek("https://www.googleapis.com/youtube/v3/videos?part=snippet", method="PUT",
                                  headers={"Authorization": f"Bearer {token}"}, json_govde={"id": it["id"], "snippet": {**g, "description": yeni}})
                if kod != 200:
                    print("HATA", kod, kanal, it["id"], str(c)[:200]); hatali += 1
                    if "quota" in str(c).lower():
                        raise SystemExit(f"günlük kota doldu; {toplam} açıklama güncellendi, kalanı yarın")
                    continue
                toplam += 1; eklendi += 1
                print(kanal, it["id"], sec(kanal, it["id"]), sn["title"][:50], flush=True)
        print(f"== {kanal}: {uzun} uzun video, {eklendi} eklendi, {vardi} zaten vardı/uygun değil", flush=True)
    print(f"TOPLAM {toplam} açıklama güncellendi, {hatali} hata")


if __name__ == "__main__":
    if sys.argv[1:2] == ["eski"]:
        eski(int(sys.argv[2]) if len(sys.argv) > 2 else 200)
