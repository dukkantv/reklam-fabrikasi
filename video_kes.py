"""Sürümdeki (release "kuyruk") hazır videodan zaman aralığı keser (25 Ara 2026: klon sesinin uydurduğu cümle, uzun sessizlik).
python3 video_kes.py <video.mp4> "104.1-117.4,300-302.5" <cikti.mp4> [yukle]
Görüntü o noktada duruyorsa kesik belli olmaz; seste 0,4 sn geçiş yapılır (fon müziği atlamasın). Kesilen yerin iki ucunda 0,2 sn konuşma olmamalı.
Sonra surumden_ekle.py ile kuyruğa girer (eski kayıt "kapat"). Açıklamadaki bölüm saatlerini kesilen süre kadar geri al."""
import os, subprocess, sys
KOK = os.path.dirname(os.path.abspath(__file__)); D = "/tmp/kes"; X = .2


def oku(f, akis, alan):
    return subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", akis, "-show_entries", f"stream={alan}", "-of", "csv=p=0", f]).decode().strip().split("\n")[0].strip(",")


def main():
    ad, araliklar, cikti = sys.argv[1:4]; os.makedirs(D, exist_ok=True); V = f"{D}/{ad}"; C = f"{D}/cikti-{cikti}"
    if not os.path.exists(V): subprocess.run([sys.executable, "kasa.py", "gh", "release", "download", "kuyruk", "-p", ad, "-D", D, "--clobber", "-R", os.environ["GITHUB_REPOSITORY"]], cwd=KOK, check=True)
    p, q = map(int, oku(V, "v", "r_frame_rate").split("/")); fps = p / q; kare = lambda t: round(t * fps) / fps
    K = sorted((kare(float(a)), kare(float(b))) for a, b in (x.split("-") for x in araliklar.replace(" ", "").split(",") if x)); uc = [0.] + [t for a, b in K for t in (a, b)] + [None]
    # görüntü tek zincirde kare numarasıyla atlanır (trim+concat bütün kareleri bellekte biriktiriyordu)
    F, n = ["[0:v]select='not(" + "+".join(f"between(n,{round(a * fps)},{round(b * fps) - 1})" for a, b in K) + f")',setpts=N/({fps:.6f}*TB)[v]"], len(uc) // 2; son = lambda t: "" if t is None else f":end={t:.5f}"
    for i in range(n):
        a, b = uc[2 * i], uc[2 * i + 1]
        F.append(f"[0:a]atrim=start={max(0, a - (X if i else 0)):.5f}{son(None if b is None else b + X)},asetpts=PTS-STARTPTS[a{i}]")
    o = "a0"
    for i in range(1, n): F.append(f"[{o}][a{i}]acrossfade=d={2 * X}:c1=tri:c2=tri[g{i}]"); o = f"g{i}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-filter_complex", ";".join(F), "-map", "[v]", "-map", f"[{o}]", "-r", f"{p}/{q}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", C], check=True)
    L = lambda f, s: float(oku(f, s, "duration")); print(f"kesildi: {L(V, 'v'):.2f} → {L(C, 'v'):.2f} sn (görüntü), ses {L(C, 'a'):.2f} sn, {os.path.getsize(C) / 1e6:.1f} MB")
    if "yukle" in sys.argv:
        os.replace(C, f"{D}/{cikti}"); subprocess.run([sys.executable, "kasa.py", "gh", "release", "upload", "kuyruk", f"{D}/{cikti}", "--clobber", "-R", os.environ["GITHUB_REPOSITORY"]], cwd=KOK, check=True)


if __name__ == "__main__": main()
