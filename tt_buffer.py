"""TikTok paylaşımını Buffer üzerinden yapmak için yardımcılar (24 Ara 2026).

Levent üç TikTok hesabını (İller Savaşı, Drama Bite, Gizli Tarih Dosyası) Buffer'ın ücretsiz planına bağladı. Paylaşımı
Claude, Buffer bağlayıcısıyla planlar; bu betik yalnız hazırlığı ve kaydı yapar, kendisi hiçbir yere paylaşım yapmaz.
Hesap ve kuruluş numaraları şifreli rapor/buffer.json dosyasında durur.

  python3 tt_buffer.py liste                              TikTok'a planlanmamış kısa videolar (saat önerisi ve yazısıyla)
  python3 tt_buffer.py hazirla <kayıt> [klasör]           videoyu indirir, sonuna kapak karesini ekler; yol, kapak anı, yazı
  python3 tt_buffer.py dosya <sürüm dosyası> <kapak|-> [klasör]   kuyruk kaydı olmayan dosya için aynı hazırlık
  python3 tt_buffer.py isaretle <kayıt> <buffer_id> <zaman>       kayda "TikTok'a planlandı" yazar (Telegram paketi gitmez)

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


def kapakli(video, kapak, cikti):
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
                    "-crf", "19", "-profile:v", "high", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-t", f"{sure + ek:.3f}", "-movflags", "+faststart", cikti], check=True)
    son = float(_probe(cikti, "stream=duration").split(",")[0])   # görüntünün süresi (ses birkaç ms uzun olabilir)
    return int((son - 0.1) * 1000)


def yazi(kayit):
    """TikTok yazısı: başlık + 1–2 cümle + 5 etiket (Telegram paketindekiyle aynı)."""
    if kayit.get("tiktok"):
        return kayit["tiktok"]
    from yt_kuyruk import tg_etiketler, tt_kisa_aciklama
    baslik = kayit["baslik"].replace("#shorts", "").replace("#Shorts", "").strip(" |")
    return "\n\n".join(x for x in (baslik, tt_kisa_aciklama(kayit.get("aciklama") or "", baslik), tg_etiketler(kayit, adet=5)) if x)


def kayit_oku(kid):
    return json.load(open(os.path.join(KUYRUK, f"{kid}.json"), encoding="utf-8"))


def bekleyenler():
    simdi = dt.datetime.now(TR)
    sonuc = []
    for p in sorted(glob.glob(os.path.join(KUYRUK, "*.json"))):
        k = json.load(open(p, encoding="utf-8"))
        if not isinstance(k, dict) or k.get("kanal") not in SAATLER or k.get("uzun") or k.get("tt_web") or k.get("tt_atla"):
            continue
        if k.get("durum") not in ("yuklendi", "onaylandi"):
            continue
        yayin = k.get("yayin") or k.get("sabit_yayin")
        if not yayin or dt.datetime.fromisoformat(yayin) < simdi - dt.timedelta(hours=26):
            continue
        sonuc.append(k)
    return sorted(sonuc, key=lambda k: (k["kanal"], k.get("yayin") or k.get("sabit_yayin")))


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
        for x in bekleyenler():
            print(f"{x['id']} | {x['kanal']} | YouTube {(x.get('yayin') or x.get('sabit_yayin'))[:16]} | "
                  f"öneri {SAATLER[x['kanal']]} | {x['baslik']}")
    elif k == "hazirla":
        x = kayit_oku(sys.argv[2])
        yol, an = hazirla(x["dosya"], x.get("kapak"), sys.argv[3] if len(sys.argv) > 3 else "/mnt/user-data/outputs")
        print(json.dumps({"yol": yol, "bayt": os.path.getsize(yol), "thumbnailOffset": an,
                          "channelId": ayar()["kanallar"].get(x["kanal"]), "yazi": yazi(x)}, ensure_ascii=False, indent=1))
    elif k == "dosya":
        yol, an = hazirla(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "/mnt/user-data/outputs")
        print(json.dumps({"yol": yol, "bayt": os.path.getsize(yol), "thumbnailOffset": an}, ensure_ascii=False, indent=1))
    elif k == "isaretle":
        x = kayit_oku(sys.argv[2])
        zaman = dt.datetime.fromisoformat(sys.argv[4])
        x.update(tt_web=zaman.isoformat(), tt_buffer=sys.argv[3])
        json.dump(x, open(os.path.join(KUYRUK, f"{x['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("işaretlendi:", x["id"], x["tt_web"])
    else:
        sys.exit(__doc__)
