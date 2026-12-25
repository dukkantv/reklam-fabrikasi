"""Telegram'daki TikTok paketi için dikey bölümler ve dikey kapaklar (25 Ara 2026).

Levent: "TikTok'ta paylaştığım için videolar uzun olsa da part part gönder, kapak ve videolar dikey olsun."
- 3 dakikayı aşan video yaklaşık 3'er dakikalık bölümlere ayrılır (en fazla 10 bölüm); kesim yeri konuşmanın durduğu ana kaydırılır.
- Yatay görüntü 1080x1920'ye oturtulur: arkada bulanık hâli, ortada videonun tamamı, üstte başlık ve "BÖLÜM 1/3".
"""
import os
import re
import subprocess
import textwrap

BOLUM_SN, EN_COK = 180, 10
SINIR = 45 * 1024 * 1024      # Telegram botu 50 MB'a kadar gönderebiliyor; kapakla aynı albümde gidiyor
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SAYFA = "1080:1920"


def boyut(yol):
    c = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0:s=x", yol], capture_output=True, text=True, check=True).stdout.strip()
    gen, yuk = c.split("x")[:2]
    return int(gen), int(yuk)


def _sessizlikler(video):
    c = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "silencedetect=n=-32dB:d=0.25",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    bas = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", c)]
    son = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", c)]
    return [(a + b) / 2 for a, b in zip(bas, son)]


def bolumler(video, sure):
    """[(başlangıç, uzunluk)]. 3 dk 20 sn'ye kadar tek parça."""
    if sure <= BOLUM_SN + 20:
        return [(0.0, sure)]
    n = min(EN_COK, max(2, round(sure / BOLUM_SN)))
    adim, sessiz = sure / n, _sessizlikler(video)
    kesim = [0.0]
    for i in range(1, n):
        hedef = i * adim
        yakin = [s for s in sessiz if abs(s - hedef) <= 12]
        kesim.append(min(yakin, key=lambda s: abs(s - hedef)) if yakin else hedef)
    kesim.append(sure)
    return [(a, b - a) for a, b in zip(kesim, kesim[1:])]


def _temiz(metin):
    metin = re.sub(r"#\w+", "", metin.split("|")[0])
    return " ".join("".join(c for c in metin if c.isalnum() or c in " ?!.,:;'’-–()%&").split())


def _yazi(metin, dosya, punto, renk, kutu, y):
    yardim = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=drawtext"], capture_output=True, text=True).stdout
    ortala = "text_align=C:" if "text_align" in yardim else ""      # eski ffmpeg'de yok
    with open(dosya, "w", encoding="utf-8") as f:
        f.write(metin)
    return (f"drawtext=fontfile={FONT}:textfile={dosya}:expansion=none:fontsize={punto}:fontcolor={renk}:line_spacing=14:"
            f"{ortala}box=1:boxcolor={kutu}:boxborderw=22:x=(w-text_w)/2:y={y}")


def _filtre(kaynak, baslik, etiket, kok):
    """Yatay görüntüyü dikey sayfaya oturtan filtre; dikey görüntüde yalnız boyut eşitlenir."""
    gen, yuk = boyut(kaynak)
    if yuk > gen:
        return f"scale={SAYFA}:force_original_aspect_ratio=decrease,pad={SAYFA}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    f = ("split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=8:2,eq=brightness=-0.12,"
         f"scale={SAYFA}[bg];[b]scale=1080:1500:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
    if os.path.exists(FONT):
        if baslik:
            satir = "\n".join(textwrap.wrap(_temiz(baslik), 24)[:3])
            f += "," + _yazi(satir, kok + ".baslik.txt", 60, "white", "black@0.55", 230)
        if etiket:
            f += "," + _yazi(etiket, kok + ".etiket.txt", 72, "black", "0xFFC43D", 1330)
    return f


def video_parcasi(video, bas, uzunluk, cikti, baslik="", etiket=""):
    hiz = min(2_600_000, int(SINIR * 0.9 * 8 / uzunluk) - 128_000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{bas:.2f}", "-t", f"{uzunluk:.2f}", "-i", video,
                    "-vf", _filtre(video, baslik, etiket, cikti), "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-b:v", str(hiz), "-maxrate", str(int(hiz * 1.4)), "-bufsize", str(hiz * 2),
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", cikti], check=True)
    if os.path.getsize(cikti) > 49 * 1024 * 1024:
        raise RuntimeError("bölüm Telegram sınırını aştı")
    return cikti


def kapak_dikey(kapak, cikti, etiket=""):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", kapak, "-vf", _filtre(kapak, "", etiket, cikti),
                    "-frames:v", "1", "-q:v", "3", cikti], check=True)
    return cikti
