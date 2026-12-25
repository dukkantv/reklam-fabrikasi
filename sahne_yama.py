"""Bitmiş uzun videoda seçilen sahnelerin resmini değiştirir; ses, süre ve altyazı aynı kalır (25 Ara 2026).
Ne zaman: belgesel üretildi, ses ve metin iyi ama birkaç çizim kusurlu (dönem dışı kıyafet, bedensiz baş...). Baştan üretmek 1,5 saat ve
günün çizim hakkını yer; bu iş 10 dakikada biter. Yayına koymaz: çıktı "kuyruk" sürümüne konur, sonra surumden_ekle.py ile sıraya alınır.
İstek (şifreli) rapor/yama.json: {"video": "2026...-gizlitarih.mp4", "senaryo": "senaryolar/x.json", "cikti": "x-son.mp4",
 "sahneler": {"14": "gorseller/x/14.jpg"}, "kapak": {"an": 19.2, "satirlar": [["KAPIYI","beyaz"],["AÇMADI","sari"]], "yan": "sol", ...}}
Birleşik videoda (uyku belgeseli, "uyku": true → altyazısız, koyu) sahne sınırı elle verilir: "14": {"resim": "gorseller/x/14.jpg" ya da "cizim:<önbellek anahtarı>", "bas_sn": 220.48, "son_sn": 233.48}
(ilk karenin ve sonraki sahnenin ilk karesinin gerçek zaman damgası; birleşik videoda bölüm araları yüzünden kare no/25 kayar). Altyazılıysa "metin" de.
"kapak" depodaki hazır resim de olabilir ("gorseller/uyku/x.jpg"); "kapak_adi" sürümdeki adıdır. "cikti" videonun kendi adıysa kuyruktaki dosyanın üstüne yazar."""
import json, os, subprocess, sys
import numpy as np
import belgesel as B
from PIL import Image, ImageOps
KOK = B.KOK; FPS, W, H = 25, 1920, 1080; D = "/tmp/yama_is"
STIL = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Alt,Inter,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,160,160,60,1")


def kesimler(video, adet):
    """sahne başlangıç kareleri: en belirgin (adet-1) görüntü değişimi, aralarında en az 1,5 sn"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=64:36,format=gray", "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    A = np.frombuffer(r, np.uint8).reshape(-1, 36, 64).astype(np.int16); d = np.abs(np.diff(A, axis=0)).mean((1, 2)); K = []
    for n in np.argsort(-d):
        if all(abs(n + 1 - k) > 37 for k in K): K.append(int(n) + 1)
        if len(K) == adet - 1: break
    print("en zayıf kesim %.1f" % min(d[k - 1] for k in K)); return [0] + sorted(K) + [len(A)]


def main():
    import shutil
    I = json.load(open(os.path.join(KOK, "rapor", "yama.json"), encoding="utf-8")); B.TUR_AKTIF = I.get("tur", "tarih")
    for k in ("giris", "cikti"): os.makedirs(f"{D}/{k}", exist_ok=True)
    V = f"{D}/giris/{I['video']}"; C = f"{D}/cikti/{I['cikti']}"
    if not os.path.exists(V): subprocess.run([sys.executable, "kasa.py", "gh", "release", "download", "kuyruk", "-p", I["video"], "-D", f"{D}/giris", "--clobber", "-R", os.environ["GITHUB_REPOSITORY"]], cwd=KOK, check=True)
    elle = all(isinstance(v, dict) for v in I["sahneler"].values()); S = [] if elle else json.load(open(os.path.join(KOK, I["senaryo"]), encoding="utf-8"))["sahneler"]
    bas = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=start_time", "-of", "csv=p=0", V]).strip())
    if elle: Y = {int(k): (v["resim"], v["bas_sn"], v["son_sn"], v.get("metin", "")) for k, v in I["sahneler"].items()}
    else: N = kesimler(V, len(S)); Y = {int(k): (v, bas + N[int(k) - 1] / FPS, bas + N[int(k)] / FPS, S[int(k) - 1]["metin"]) for k, v in I["sahneler"].items()}
    giris, zincir = ["-i", V], ["[0:v]null[z0]"]; renk = ",eq=brightness=-0.05:saturation=0.82:gamma_r=1.04,vignette=PI/5" if I.get("uyku") else ""
    for n, i in enumerate(sorted(Y), 1):
        resim, a, b, metin = Y[i]; d = b - a; kare = round(d * FPS) + 1
        resim = os.path.join(KOK, "cikti", "onbellek", resim[6:] + ".jpg") if resim.startswith("cizim:") else os.path.join(KOK, resim); im = ImageOps.exif_transpose(Image.open(resim)).convert("RGB")
        if 1.6 < im.width / im.height < W / H - .002: im = im.crop((0, 0, im.width, round(im.width * H / W)))      # 1344x768 → tam 16:9
        im.save(f"{D}/r.jpg", quality=96); B.kadraj(f"{D}/r.jpg", f"{D}/k.jpg"); adim, tavan, kay = (0.00022, 1.07, 0.1) if I.get("uyku") else (0.0005, 1.12, 0.25)      # belgesel.py ile aynı
        yon = [f"zoom+{adim}", f"zoom+{adim}", f"{tavan - 0.02:.2f}-{adim}*on"][i % 3]; x = ["iw/2-(iw/zoom/2)", f"iw/2-(iw/zoom/2)+on*{kay}", f"iw/2-(iw/zoom/2)-on*{kay}"][i % 3]
        alt = "\n".join(f"Dialogue: 0,{B.ass_zaman(p)},{B.ass_zaman(q)},Alt,,0,0,0,,{m}" for p, q, m in ([] if I.get("uyku") else B.altyazi_parcala(metin, .1, d - .5)))
        open(f"{D}/a.ass", "w", encoding="utf-8").write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n[V4+ Styles]\n{STIL}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n{alt}\n")
        out = f"{D}/p_{i:03d}.mp4"
        B.calistir("-loop", "1", "-i", f"{D}/k.jpg", "-filter_complex", f"[0:v]zoompan=z='min(max({yon},1.0),{tavan})':x='{x}':y='ih/2-(ih/zoom/2)':d={kare}:s={W}x{H}:fps={FPS}{renk},ass={D}/a.ass,format=yuv420p[v]",
                   "-map", "[v]", "-frames:v", str(kare), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out)
        giris += ["-itsoffset", f"{a:.3f}", "-i", out]      # zamanı baştan kaydırılır: kareler sırası gelene kadar bellekte birikmesin
        zincir += [f"[z{n - 1}][{n}:v]overlay=enable='between(t,{a - .02:.3f},{b - .02:.3f})':eof_action=pass[z{n}]"]; print(f"sahne {i}: {a:.2f}-{b:.2f}", flush=True)
    B.calistir(*giris, "-filter_complex", ";".join(zincir), "-map", f"[z{len(Y)}]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", C)
    print("hazır:", C, os.path.getsize(C), "bayt", f"{B.sure(V):.2f} → {B.sure(C):.2f} sn"); cik = [C]
    if I.get("kapak"):
        j = f"{D}/cikti/" + (I.get("kapak_adi") or os.path.splitext(I["cikti"])[0] + ".jpg"); cik.append(j)
        if isinstance(I["kapak"], str): shutil.copy(os.path.join(KOK, I["kapak"]), j)
        else:
            import kapak_resimli as kr
            k = dict(I["kapak"]); kare = f"{D}/kapak_kare.png"; B.calistir("-ss", str(k.pop("an")), "-i", C, "-frames:v", "1", kare); kr.ciz(dict(k, resim=kare), j)
    if "yukle" in sys.argv:
        for f in cik: subprocess.run([sys.executable, "kasa.py", "gh", "release", "upload", "kuyruk", f, "--clobber", "-R", os.environ["GITHUB_REPOSITORY"]], cwd=KOK, check=True)


if __name__ == "__main__": main()
