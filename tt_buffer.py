"""TikTok paylaşımını Buffer üzerinden yapmak için yardımcılar (24 Ara 2026).

Levent üç TikTok hesabını (İller Savaşı, Drama Bite, Gizli Tarih Dosyası) Buffer'ın ücretsiz planına bağladı. Paylaşımı
Claude, Buffer bağlayıcısıyla planlar; bu betik yalnız hazırlığı ve kaydı yapar, kendisi hiçbir yere paylaşım yapmaz.
Hesap ve kuruluş numaraları şifreli rapor/buffer.json dosyasında durur.

  python3 tt_buffer.py liste                              TikTok'a planlanmamış kısa videolar (saat önerisi ve yazısıyla)
  python3 tt_buffer.py hazirla <kayıt> [klasör]           videoyu indirir, sonuna kapak karesini ekler; yol, kapak anı, yazı
  python3 tt_buffer.py bol <kayıt> <bölüm no> <klasör>    uzun videonun dikey hâli (10 dk'yı aşarsa bölümü) (yol, kapak anı, saat, yazı)
  python3 tt_buffer.py dosya <sürüm dosyası> <kapak|-> [klasör]   kuyruk kaydı olmayan dosya için aynı hazırlık
  python3 tt_buffer.py isaretle <kayıt> <buffer_id|web> <zaman>   kayda "TikTok'a planlandı" yazar (Telegram paketi gitmez)

Kanal Deneyi (dukkantv) Buffer'da değil; Levent'in Chrome'undan yüklenir (docs/tiktok-yukleme.md):
  python3 tt_buffer.py liste dukkantv                     TikTok'a planlanmamış Kanal Deneyi kısaları
  python3 tt_buffer.py kucuk <kayıt> <klasör>             3,7 MB altı video + kapak + yazı + plan saati

Kapak: Buffer'ın ücretsiz planı TikTok'a ayrı kapak resmi yükletmiyor. Kapak, videonun en sonuna 0,2 sn'lik kare olarak
eklenir ve gönderide "thumbnailOffset" ile o kare seçilir; videonun açılışı (kanca) bozulmaz.
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

import kasa

KOK = os.path.dirname(os.path.abspath(__file__))
KUYRUK = os.path.join(KOK, "kuyruk")
DEPO = "repos/dukkantv/reklam-fabrikasi"
TR = dt.timezone(dt.timedelta(hours=3))
# Saatler TikTok sonuçlarına göre (24 Ara 2026): Drama Bite'ın en çok izlenen altı videosu 16:06 ve 19:19–22:29 arasında,
# İller Savaşı'nınkiler 18:38–23:10 arasında paylaşılmıştı. Gizli Tarih'te saat farkı görünmüyor (hepsi 200–400).
SAATLER = {"dramabite": ["19:20", "21:45"], "ilturnuva": ["19:30", "21:20"], "gizlitarih": ["12:40", "21:05"]}


def ayar():
    return json.load(open(os.path.join(KOK, "rapor", "buffer.json"), encoding="utf-8"))


def _api(*a, ham=False):
    r = subprocess.run(["gh", "api", *a], capture_output=True)
    if r.returncode:
        raise SystemExit("GitHub hatası: " + r.stderr.decode()[:300])
    return r.stdout if ham else json.loads(r.stdout or b"{}")


def indir(ad, klasor):
    """"kuyruk" sürümündeki dosyayı REST ile indirir ve şifresini açar."""
    s = _api(f"{DEPO}/releases/tags/kuyruk")
    sayfa = 1
    while True:
        liste = _api(f"{DEPO}/releases/{s['id']}/assets?per_page=100&page={sayfa}")
        bul = next((x for x in liste if x["name"] == ad), None)
        if bul or len(liste) < 100:
            break
        sayfa += 1
    if not bul:
        raise SystemExit(f"{ad} kuyruk sürümünde yok")
    os.makedirs(klasor, exist_ok=True)
    yol = os.path.join(klasor, ad)
    with open(yol, "wb") as f:
        subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", f"{DEPO}/releases/assets/{bul['id']}"],
                       stdout=f, check=True)
    if kasa._sifreli_mi(yol):
        kasa.dosya_coz(yol)
    return yol


def _probe(yol, alan):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", alan, "-of", "csv=p=0", yol],
                          capture_output=True, text=True, check=True).stdout.strip()


def kapakli(video, kapak, cikti, tavan=None):
    """Videonun sonuna 0,2 sn kapak karesi ekler. Döndürür: kapağın milisaniye olarak yeri (thumbnailOffset)."""
    gen, yuk = [int(x) for x in _probe(video, "stream=width,height").split(",")[:2]]
    hiz = _probe(video, "stream=r_frame_rate").split(",")[0]
    pay, payda = [int(x) for x in hiz.split("/")]
    fps = pay / payda if payda else 30
    fps = fps if 23 <= fps <= 60 else 30
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                capture_output=True, text=True, check=True).stdout)
    ek = 0.2
    filtre = (f"[0:v]fps={fps:.3f},setsar=1,format=yuv420p[a];"
              f"[1:v]scale={gen}:{yuk}:force_original_aspect_ratio=increase,crop={gen}:{yuk},fps={fps:.3f},setsar=1,"
              f"format=yuv420p,trim=duration={ek}[b];[a][b]concat=n=2:v=1:a=0[v];[0:a]apad=pad_dur={ek}[s]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-loop", "1", "-t", str(ek + 0.2), "-i", kapak,
                    "-filter_complex", filtre, "-map", "[v]", "-map", "[s]", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "19", *(["-maxrate", str(tavan), "-bufsize", str(tavan * 2)] if tavan else []), "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-t", f"{sure + ek:.3f}", "-movflags", "+faststart", cikti], check=True)
    son = float(_probe(cikti, "stream=duration").split(",")[0])   # görüntünün süresi (ses birkaç ms uzun olabilir)
    return int((son - 0.1) * 1000)


def yazi(kayit):
    """TikTok yazısı: başlık + 1–2 cümle + 5 etiket (Telegram paketindekiyle aynı)."""
    if kayit.get("tiktok"):
        return kayit["tiktok"]
    from yt_kuyruk import tg_etiketler, tt_kisa_aciklama
    baslik = kayit["baslik"].replace("#shorts", "").replace("#Shorts", "").strip(" |")
    kisa = tt_kisa_aciklama(kayit.get("aciklama") or "", baslik)
    if kayit.get("kanal") == "dukkantv":      # TikTok'ta "kanal" YouTube'u anlatmıyor
        temiz = re.sub(r"\s*Tamamı kanalda\b[^.!?]*[.!?]?", "", kisa).strip()
        yeni = temiz.replace("kanaldaki uzun videoda", "YouTube'da, Kanal Deneyi'nde")
        kisa = (yeni + " Tamamı YouTube'da: Kanal Deneyi.").strip() if yeni == temiz != kisa else yeni
    return "\n\n".join(x for x in (baslik, kisa, tg_etiketler(kayit, adet=5)) if x)


def kayit_oku(kid):
    return json.load(open(os.path.join(KUYRUK, f"{kid}.json"), encoding="utf-8"))


def bekleyenler(kanallar=None):
    simdi = dt.datetime.now(TR)
    kanallar = kanallar or list(SAATLER)
    gecmis = dt.timedelta(minutes=-25) if kanallar == ["dukkantv"] else dt.timedelta(hours=50)   # web planı en az 20 dk ister
    sonuc = []
    for p in sorted(glob.glob(os.path.join(KUYRUK, "*.json"))):
        k = json.load(open(p, encoding="utf-8"))
        if not isinstance(k, dict) or k.get("kanal") not in kanallar or k.get("uzun") or k.get("tt_web") or k.get("tt_atla"):
            continue
        if k.get("yerine_gecen") or k.get("yerine_gecti"):      # 25 Ara 2026: yenisi yapıldı, eskisi paylaşılmaz
            continue
        if k.get("durum") not in ("yuklendi", "onaylandi"):
            continue
        if k.get("tg_paket") == "gonderildi":      # paketi Telegram'dan Levent'e gitmiş: kendisi paylaşmış olabilir
            continue
        yayin = k.get("yayin") or k.get("sabit_yayin")
        if not yayin or dt.datetime.fromisoformat(yayin) < simdi - gecmis:
            continue
        sonuc.append(k)
    return sorted(sonuc, key=lambda k: (k["kanal"], k.get("yayin") or k.get("sabit_yayin")))


# 27 Ara 2026: "Avrupa Kapışıyor" listeye girmediği için TikTok'a çıkmamıştı. Üç kanalın uzun videoları da artık burada.
def kayit_yolu(kid):
    yol = os.path.join(KUYRUK, f"{kid}.json")
    return yol if os.path.exists(yol) else os.path.join(KUYRUK, "arsiv", f"{kid}.json")


def uzun_bekleyenler(kanallar=None):
    """Bölümleri/tamamı TikTok'a planlanmamış uzun videolar: yayınına 24 saatten az kalan ya da son 2,5 günde yayınlanan."""
    simdi, sonuc = dt.datetime.now(TR), []
    for p in glob.glob(os.path.join(KUYRUK, "*.json")):
        k = json.load(open(p, encoding="utf-8"))
        if not isinstance(k, dict) or k.get("kanal") not in (kanallar or SAATLER) or not k.get("uzun"):
            continue
        if k.get("durum") != "yuklendi" or k.get("tg_paket") == "gonderildi" or not k.get("yayin"):
            continue
        if any(k.get(a) for a in ("tt_web", "tt_atla", "yt_atla", "yerine_gecen", "yerine_gecti")):
            continue
        if simdi - dt.timedelta(hours=60) <= dt.datetime.fromisoformat(k["yayin"]) <= simdi + dt.timedelta(hours=24):
            sonuc.append(k)
    return sorted(sonuc, key=lambda k: k["yayin"])


TT_EN_UZUN = 590      # TikTok, dışarıdan yüklenen videoda en çok 10 dakika kabul ediyor


def bol(kayit, no, klasor):
    """Uzun videonun dikey hâli: 10 dakikaya kadar tek video, daha uzunu en az sayıda bölüm. Kapak son karede."""
    import tg_dikey
    os.makedirs(klasor, exist_ok=True)
    ara = "/tmp/tt_buffer"
    video, kapak = (os.path.join(ara, kayit[a]) for a in ("dosya", "kapak"))
    if no == 1 or not (os.path.exists(video) and os.path.exists(kapak)):
        indir(kayit["dosya"], ara), indir(kayit["kapak"], ara)
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                capture_output=True, text=True, check=True).stdout)
    hizlandir = sure / TT_EN_UZUN if TT_EN_UZUN < sure <= TT_EN_UZUN * 1.04 else 1.0      # 10:00'lık video bölünmesin
    parcalar = [(0.0, sure)] if hizlandir != 1.0 else tg_dikey.bolumler(video, sure, TT_EN_UZUN)
    n = len(parcalar)
    etiket = "" if n == 1 else f"BÖLÜM {no}/{n}"
    baslik = kayit["baslik"].strip()
    cikti = os.path.join(klasor, f"{kayit['id']}-bolum{no}.mp4")
    parca = tg_dikey.video_parcasi(video, *parcalar[no - 1], os.path.join(ara, f"b{no}.mp4"), baslik, etiket,
                                   sinir=250 * 1024 * 1024, hizlandir=hizlandir)
    dikey = tg_dikey.kapak_dikey(kapak, os.path.join(ara, f"k{no}.jpg"), etiket)
    uzunluk = parcalar[no - 1][1] / hizlandir
    an = kapakli(parca, dikey, cikti, tavan=min(4_000_000, int(88_000_000 * 8 / uzunluk) - 170_000))      # Buffer sınırı 100 MB
    if os.path.getsize(cikti) > 100_000_000:
        raise SystemExit("dosya 100 MB sınırını aştı")
    ek = "" if n == 1 else f" – Bölüm {no}/{n}" + (" (FİNAL)" if no == n else "")
    if kayit["kanal"] == "ilturnuva":
        metin = (baslik + ek + "\n\nSınırlar canlı savaşır. Kum saati bitince en küçük toprağı kalan elenir. "
                 + ("Şampiyonu doğru bildin mi?" if no == n > 1 else "Sen kimi tuttun?") + " Yoruma yaz 👇\n\n"
                 + "#illersavaşı #haritasavaşı #harita #kumsaati #keşfet")
    else:
        metin = yazi(kayit).replace(baslik, baslik + ek, 1)
    return cikti, an, n, metin


# Kısaların saatleriyle (SAATLER) ve pazar 20:00 canlı yayınıyla çakışmaz
UZUN_SAATLER = {"ilturnuva": ["18:30", "20:20", "22:00", "22:40"], "gizlitarih": ["20:30", "22:10", "22:50"],
                "dramabite": ["18:15", "20:30", "22:30"]}


def bolum_saatleri(kayit, n):
    en_erken = max(dt.datetime.now(TR) + dt.timedelta(minutes=40), dt.datetime.fromisoformat(kayit["yayin"]) + dt.timedelta(minutes=20))
    gun, sonuc, dolu = en_erken.date(), [], dolu_saatler()
    while len(sonuc) < n:
        for s in UZUN_SAATLER[kayit["kanal"]]:
            if kayit["kanal"] == "ilturnuva" and gun.weekday() == 6 and s == "20:20":
                continue
            z = dt.datetime.combine(gun, dt.time.fromisoformat(s), TR)
            if z >= en_erken and len(sonuc) < n and (kayit["kanal"], z.isoformat()[:16]) not in dolu:
                sonuc.append(z.isoformat())
        gun += dt.timedelta(days=1)
    return sonuc


def dolu_saatler():
    """TikTok'a planlanmış bütün anlar: kuyruk kayıtları + il kapışması sırası. {(kanal, "2026-12-25T19:20")}"""
    dolu = set()
    for p in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        k = json.load(open(p, encoding="utf-8"))
        if isinstance(k, dict) and k.get("tt_web"):
            dolu.add((k["kanal"], str(k["tt_web"])[:16]))
    yol = os.path.join(KOK, "savas", "ilce", "sira.json")
    if os.path.exists(yol):
        for x in json.load(open(yol, encoding="utf-8")):
            if x.get("tt"):
                dolu.add(("ilturnuva", str(x["tt"])[:16]))
    return dolu


def bos_saat(kayit, dolu):
    """YouTube gününde kanalın ilk boş TikTok saati (en az 25 dk sonrası); o gün doluysa ertesi gün."""
    gun = dt.datetime.fromisoformat(kayit.get("yayin") or kayit.get("sabit_yayin")).astimezone(TR).date()
    en_erken = dt.datetime.now(TR) + dt.timedelta(minutes=25)
    gun = max(gun, en_erken.date())
    for _ in range(8):
        saatler = SAATLER[kayit["kanal"]]
        if kayit["kanal"] == "ilturnuva" and gun.weekday() == 6:      # Pazar 20:00'de canlı yayın var
            saatler = ["17:30", "21:20"]
        for s in saatler:
            z = dt.datetime.combine(gun, dt.time.fromisoformat(s), TR)
            if z >= en_erken and (kayit["kanal"], z.isoformat()[:16]) not in dolu:
                return z.isoformat()
        gun += dt.timedelta(days=1)
    return None


def web_saati(yayin):
    """TikTok web planı 5 dakikalık adım ister: 12:47 → 12:45, 18:13 → 18:15."""
    z = dt.datetime.fromisoformat(yayin).astimezone(TR)
    return (z.replace(minute=0, second=0, microsecond=0) + dt.timedelta(minutes=5 * round((z.minute + z.second / 60) / 5)))


def kucuk(kayit, klasor, sinir=3_700_000):
    """Chrome eklentisi tek dosyada 3,8 MB kabul ediyor: video iki geçişle bu boyuta sığdırılır, kapak ayrı .jpg olur."""
    os.makedirs(klasor, exist_ok=True)
    video, kapak = indir(kayit["dosya"], "/tmp/tt_buffer"), indir(kayit["kapak"], "/tmp/tt_buffer")
    sure = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                capture_output=True, text=True, check=True).stdout)
    cikti, jpg = os.path.join(klasor, f"{kayit['id']}.mp4"), os.path.join(klasor, f"{kayit['id']}-kapak.jpg")
    if os.path.getsize(video) <= sinir:
        subprocess.run(["cp", video, cikti], check=True)
    else:
        ses = 96_000
        for oran in (0.94, 0.86, 0.78):
            hiz = int(sinir * 8 * oran / sure) - ses
            olcek = "scale=1080:-2" if hiz >= 900_000 else "scale=720:-2"
            ort = ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", olcek, "-c:v", "libx264", "-preset", "slow",
                   "-b:v", str(hiz), "-maxrate", str(int(hiz * 1.6)), "-bufsize", str(hiz * 2), "-pix_fmt", "yuv420p"]
            gecis = os.path.join("/tmp/tt_buffer", kayit["id"])
            subprocess.run(ort + ["-pass", "1", "-passlogfile", gecis, "-an", "-f", "null", "/dev/null"], check=True)
            subprocess.run(ort + ["-pass", "2", "-passlogfile", gecis, "-c:a", "aac", "-b:a", str(ses), "-movflags",
                                  "+faststart", cikti], check=True)
            if os.path.getsize(cikti) <= sinir:
                break
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", kapak, "-vf", "scale=1080:-2", "-q:v", "4", jpg], check=True)
    return cikti, jpg


def hazirla(ad, kapak_adi, klasor):
    video = indir(ad, "/tmp/tt_buffer")
    kapak = None
    if kapak_adi and kapak_adi != "-":      # sürümdeki dosya adı ya da yerel yol olabilir
        kapak = kapak_adi if os.path.exists(kapak_adi) else indir(kapak_adi, "/tmp/tt_buffer")
    os.makedirs(klasor, exist_ok=True)
    cikti = os.path.join(klasor, "tiktok-" + ad)
    if kapak:
        an = kapakli(video, kapak, cikti)
    else:
        subprocess.run(["cp", video, cikti], check=True)
        an = 0
    return cikti, an


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    if k == "liste":
        dolu, bekleyen = dolu_saatler(), bekleyenler(sys.argv[2:] or None)
        for x in bekleyen:
            y = x.get("yayin") or x.get("sabit_yayin")
            plan = bos_saat(x, dolu) if x["kanal"] in SAATLER else web_saati(y).isoformat()
            dolu.add((x["kanal"], str(plan)[:16]))
            print(f"{x['id']} | {x['kanal']} | YouTube {y[:16]} | TikTok {plan} | {x['baslik']}")
        uzunlar = uzun_bekleyenler(sys.argv[2:]) if sys.argv[2:] != ["dukkantv"] else []
        for x in uzunlar:
            print(f"{x['id']} | UZUN (docs/tiktok-buffer.md 3B) | YouTube {x['yayin'][:16]} | {x['baslik']}")
        if not bekleyen and not uzunlar:
            print("Planlanacak video yok.")
    elif k == "kucuk":
        x = kayit_oku(sys.argv[2])
        yol, jpg = kucuk(x, sys.argv[3])
        print(json.dumps({"video": yol, "bayt": os.path.getsize(yol), "kapak": jpg, "kapak_bayt": os.path.getsize(jpg),
                          "plan": web_saati(x["yayin"]).isoformat(), "yazi": yazi(x)}, ensure_ascii=False, indent=1))
    elif k == "hazirla":
        x = kayit_oku(sys.argv[2])
        yol, an = hazirla(x["dosya"], x.get("kapak"), sys.argv[3] if len(sys.argv) > 3 else "/mnt/user-data/outputs")
        print(json.dumps({"yol": yol, "bayt": os.path.getsize(yol), "thumbnailOffset": an,
                          "channelId": ayar()["kanallar"].get(x["kanal"]), "yazi": yazi(x)}, ensure_ascii=False, indent=1))
    elif k == "bol":
        x, no = json.load(open(kayit_yolu(sys.argv[2]), encoding="utf-8")), int(sys.argv[3])
        yol, an, n, metin = bol(x, no, sys.argv[4])
        print(json.dumps({"yol": yol, "bolum": f"{no}/{n}", "thumbnailOffset": an, "channelId": ayar()["kanallar"][x["kanal"]],
                          "saat": bolum_saatleri(x, n)[no - 1], "yazi": metin}, ensure_ascii=False, indent=1))
    elif k == "dosya":
        yol, an = hazirla(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "/mnt/user-data/outputs")
        print(json.dumps({"yol": yol, "bayt": os.path.getsize(yol), "thumbnailOffset": an}, ensure_ascii=False, indent=1))
    elif k == "isaretle":
        yol = kayit_yolu(sys.argv[2])      # uzun video arşive taşınmış olabilir
        x = json.load(open(yol, encoding="utf-8"))
        zaman = dt.datetime.fromisoformat(sys.argv[4])
        x.update(tt_web=zaman.isoformat(), tt_buffer=sys.argv[3])
        json.dump(x, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("işaretlendi:", x["id"], x["tt_web"])
    else:
        sys.exit(__doc__)
