# Günlük üretim nöbetçisi (23 Kas 2026).
# GitHub'ın planlı tetiklemeleri (cron) üretimleri 7–8 saat geç başlatıyordu (ör. 12:07'lik Drama Bite 23:28'de
# çalıştı), bu yüzden videolar ya çok geç saate ya da ertesi güne kayıyordu. "YouTube Yayın" işi her çalıştığında bu
# betik çağrılır: hedef saati gelmiş ve bugün henüz çalışmamış üretim işlerini hemen başlatır (workflow_dispatch
# gecikmesiz çalışır). Böylece her kanalın videosu sabah hazırlanır, öğleden sonra/akşam yayına girer.
#
# Kullanım: python3 uretim_nobet.py          → gerekenleri başlatır
#           python3 uretim_nobet.py saatler  → bugünün kalan hedef saatlerini yazar (nobet.py kullanır)
import datetime as dt
import glob
import json
import os
import subprocess
import sys

TR = dt.timezone(dt.timedelta(hours=3))
KOK = os.path.dirname(os.path.abspath(__file__))
DEPO = os.environ.get("GITHUB_REPOSITORY", "dukkantv/reklam-fabrikasi")

# iş dosyası: (günlük hedef saatler (TR), dispatch girdileri)
# Saat sayısı = o iş için günde kaç çalışma isteniyor.
ISLER = {
    # Sıradaki kısa videoların çizimleri. 25 Ara 2026: günlükler ücretsiz hakkın 07.00'de yenilendiğini gösterdi (24 Ara 06.44
    # "hak bitti", 07.11 tamam; 25 Ara 06.51 "hak bitti", 07.03 tamam) → 03.20 yerine 07.04; ertesi günün videoları önbellekten çizilir.
    "cizim-gece.yml": (["07:04"], {}),
    "youtube-rapor.yml": (["08:00"], {}),       # sabah raporu + konu analizi (09:47 Claude raporundan önce hazır olsun)
    "ne-olur.yml":     (["06:30", "13:00"], {}),   # Gizli Tarih: günde 2 (12:30 ve 20:00)            # Gizli Tarih "Ne Olur?" (her gün; gerek yoksa iş kendisi atlar)
    # 23 Kas 2026 (Levent): odak kanallar Dükkan TV, Drama Bite, Gizli Tarih → Drama Bite günde 2 hikâye
    "drama-bite.yml":  (["07:00", "11:30"], {}),   # Drama Bite hikâyesi
    "katil-kim.yml":   (["07:20", "10:30"], {}),   # Kasa Kurgu: günde 2 Katil Kim? vakası
    "arena.yml":       (["07:40"], {}),            # 81 İl Turnuvası maçı
    # 24 Ara 2026: ilçe savaşı (savas/ilce/sira.json'daki günün maçı; yalnız TikTok paketi + Instagram + Facebook, YouTube'a gitmez)
    "ilce-yayin.yml":  (["09:25"], {}),
    # 26 Kas 2026: Dükkan TV "Doğru Bilinen Yanlışlar" neon bilgi serisi (günde 1, klon sesli)
    "dukkan-bilgi.yml": (["08:10"], {}),
    # 26 Kas 2026: Dükkan TV her gün 1 uzun eğitim videosu (üretim ~1–2 saat sürer, akşam 20:17'de yayında)
    "dukkan-uzun.yml": (["05:20"], {}),
    # 30 Kas 2026: küresel YouTube kanalları (History Maps + Ring Out Race); Pazar 30 dk render ~1 saat sürer
    "kuresel.yml": (["09:10"], {}),
    # 15 Ara 2026: GitHub cron'u bu işi 8–15 saat geç başlatıyordu (8 Ara 20:10, 10 Ara 00:20) → buradan başlatılır.
    # 23 Ara 2026: Lezzet Savaşı (yemek turnuvası). Oylar 10:00'da kapanır, video 16:00'da yayında; YouTube günlük okuma kotası 11:00’de (Pasifik gece yarısı) sıfırlandığı için sayım 11:12’de (28 Ara 10:07 sayımı kota dolu diye düşmüştü). 10:00’dan sonraki yorumlar yine sayılmaz
    "lezzet.yml": (["11:12"], {}),
    # 23 Ara 2026: ilk canlı yayın (Levent onayladı: 27 Aralık Pazar 20:00). İş 18:30'da başlar, 20:00'yi bekler (28 Ara 2026: iş en çok 6 saat sürer, geç başlayınca rövanşa yer kalıyor).
    "canli-yayin.yml": (["18:30"], {"mod": "planli"}),
    "dedektif-uzun.yml": (["08:40"], {}),      # Kasa Kurgu uzun Dedektif Dosyası (yalnız Salı + Perşembe, 20:43 yayın)
}
# Yalnız belirli günlerde çalışan işler (0 = Pazartesi)
GUNLER = {"dedektif-uzun.yml": (1, 3), "canli-yayin.yml": (4, 6)}      # 27 Ara 2026 (Levent onayladı): canlı yayın her Cuma ve Pazar 20.00
# Belirli tarihlerde bilerek atlanan işler. 16 Ara 2026 (Levent onayladı): 24 Ara Perşembe 20:43'te Dedektif Gölge uzun
# bölümü var; o günkü normal Dedektif Dosyası kendiliğinden sıradaki güne (29 Ara Salı) kayar. Elle başlatma!
# 23 Ara 2026: 81 İl top turnuvası, Lezzet Savaşı bitene kadar ara verir (kanalda günde 1 kısa). Sezon 4'ün ilk maçı 3 Ocak'ta üretilir.
LEZZET = {(dt.date(2026, 12, 24) + dt.timedelta(days=i)).isoformat() for i in range(11)}      # 24 Ara - 3 Oca
# 24 Ara 2026: Drama Bite'ın öğle hikâyesi (çorba 2. bölüm) sabah denemede üretildi ve sıraya kondu → 11:30 çalışması atlanır
ATLA = {"dedektif-uzun.yml": {"2026-12-24"}, "drama-bite.yml": {"2026-12-24"}, "arena.yml": (LEZZET | {"2026-12-23"}) - {"2027-01-03"}}
def _ilce_gunleri():
    try:
        return {x["gun"] for x in json.load(open(os.path.join(KOK, "savas", "ilce", "sira.json"), encoding="utf-8"))}
    except Exception:
        return set()


YALNIZ = {"lezzet.yml": LEZZET, "ilce-yayin.yml": _ilce_gunleri()}


# Bir kerelik işler: iş → (gün, saat, girdiler). O gün, o saatten sonra iş hiç çalışmadıysa bir kez başlatılır; sonra satır silinebilir.
TEK_SEFER = {}


def bekleyen_belgesel():
    """25 Ara 2026: çizim hakkı yarıda biten belgesel (belgesel.yml bırakır). Hak yenilenince 07.05'te kaldığı yerden sürer."""
    yol = os.path.join(KOK, "rapor", "belgesel_bekleyen.json")
    if not os.path.exists(yol):
        return
    try:
        b = json.load(open(yol, encoding="utf-8"))
        TEK_SEFER["belgesel.yml"] = (b["gun"], "07:05", b["girdi"])
    except Exception as e:
        print("bekleyen belgesel okunamadı:", str(e)[:120])


# run-name eklenmeden önce yapılan denemeler (o günün sayımından düşülür)
DENEME_SAYISI = {"2026-12-24": {"ne-olur.yml": 1, "dukkan-bilgi.yml": 1}}


def gunu_mu(is_dosyasi, gun):
    return gun.weekday() in GUNLER.get(is_dosyasi, range(7)) and gun.isoformat() not in ATLA.get(is_dosyasi, ()) and (
        is_dosyasi not in YALNIZ or gun.isoformat() in YALNIZ[is_dosyasi])


def gh(*a):
    return subprocess.run(["gh", *a], capture_output=True, text=True)


def bugun_calisan(is_dosyasi, bugun):
    """Bugün (TR) başlatılmış, iptal edilmemiş çalışma sayısı."""
    bas = dt.datetime(bugun.year, bugun.month, bugun.day, tzinfo=TR).astimezone(dt.timezone.utc)
    r = gh("api", f"repos/{DEPO}/actions/workflows/{is_dosyasi}/runs?per_page=30&created=%3E%3D{bas:%Y-%m-%dT%H:%M:%SZ}")
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:200])
    kosular = json.loads(r.stdout).get("workflow_runs", [])
    # 15 Ara 2026: yedek cron "bugün üretildi" deyip ~20 sn'de çıkınca üretim sayılıyor, günün 2. Drama Bite'ı hiç
    # başlamıyordu → cron'la başlayıp 60 sn'den kısa sürede biten (hiçbir şey üretmeyen) çalışmalar sayılmaz.
    def bos(k):
        if k.get("event") != "schedule" or k.get("conclusion") != "success":
            return False
        z = [dt.datetime.fromisoformat(k[a].replace("Z", "+00:00")) for a in ("run_started_at", "updated_at")]
        return (z[1] - z[0]).total_seconds() < 60
    # 24 Ara 2026: deneme/prova çalışmaları günün üretimi sayılmaz (iş akışında run-name "deneme …" ile başlar)
    def deneme(k):
        return str(k.get("display_title") or "").lower().startswith(("deneme", "prova"))
    say = sum(1 for k in kosular if k.get("conclusion") not in ("cancelled", "skipped") and not bos(k) and not deneme(k))
    return max(0, say - DENEME_SAYISI.get(bugun.isoformat(), {}).get(is_dosyasi, 0))


def arena_gerekli():
    """arena.yml'deki 'Bekleyen maç var mı?' kontrolünün aynısı (elle başlatma bu kontrolü atladığı için)."""
    simdi = dt.datetime.now(dt.timezone.utc)
    for p in glob.glob(os.path.join(KOK, "kuyruk", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if k.get("kanal") == "ilturnuva" and not k.get("yt_atla") and (not k.get("yayin") or
                                             dt.datetime.fromisoformat(k["yayin"]) > simdi + dt.timedelta(hours=8)):
            return False
    return os.path.exists(os.path.join(KOK, "tokens", "ilturnuva.enc"))


def saat(bugun, s):
    hh, mm = map(int, s.split(":"))
    return dt.datetime(bugun.year, bugun.month, bugun.day, hh, mm, tzinfo=TR)


def calistir():
    simdi = dt.datetime.now(TR)
    bugun = simdi.date()
    for is_dosyasi, (saatler, girdi) in ISLER.items():
        if not gunu_mu(is_dosyasi, bugun):
            continue
        gecen = sum(1 for s in saatler if saat(bugun, s) <= simdi)
        if not gecen:
            continue
        try:
            n = bugun_calisan(is_dosyasi, bugun)
        except Exception as e:
            print(f"{is_dosyasi}: çalışmalar okunamadı ({e})")
            continue
        if n >= gecen:
            print(f"{is_dosyasi}: bugün {n} çalışma var, tamam")
            continue
        if is_dosyasi == "arena.yml" and not arena_gerekli():
            print("arena.yml: yarına planlı maç zaten var, atlandı")
            continue
        ek = [x for k, v in girdi.items() for x in ("-f", f"{k}={v}")]
        r = gh("workflow", "run", is_dosyasi, "--ref", "main", "-R", DEPO, *ek)
        print(f"{is_dosyasi}: başlatıldı ({n}/{gecen})" if r.returncode == 0 else f"{is_dosyasi}: başlatılamadı {r.stderr[:200]}")
    for is_dosyasi, (gun, s, girdi) in TEK_SEFER.items():
        if gun != bugun.isoformat() or simdi < saat(bugun, s):
            continue
        try:
            if bugun_calisan(is_dosyasi, bugun):
                continue
        except Exception as e:
            print(f"{is_dosyasi}: çalışmalar okunamadı ({e})")
            continue
        r = gh("workflow", "run", is_dosyasi, "--ref", "main", "-R", DEPO, *[x for k, v in girdi.items() for x in ("-f", f"{k}={v}")])
        print(f"{is_dosyasi}: bir kerelik iş " + ("başlatıldı" if r.returncode == 0 else f"başlatılamadı {r.stderr[:200]}"))


def kalan_saatler():
    """nobet.py için: bugün ve yarın sabah gelecek hedef saatler."""
    simdi = dt.datetime.now(TR)
    sonuc = []
    for gun in (0, 1):
        g = (simdi + dt.timedelta(days=gun)).date()
        for is_dosyasi, (saatler, _) in ISLER.items():
            if not gunu_mu(is_dosyasi, g):
                continue
            for s in saatler:
                z = saat(g, s) + dt.timedelta(minutes=2)
                if z > simdi:
                    sonuc.append(z)
        for gun_, s, _ in TEK_SEFER.values():
            if gun_ == g.isoformat() and saat(g, s) + dt.timedelta(minutes=2) > simdi:
                sonuc.append(saat(g, s) + dt.timedelta(minutes=2))
    return sorted(sonuc)


if __name__ == "__main__":
    bekleyen_belgesel()
    if len(sys.argv) > 1 and sys.argv[1] == "saatler":
        print("\n".join(z.isoformat() for z in kalan_saatler()))
    else:
        calistir()
