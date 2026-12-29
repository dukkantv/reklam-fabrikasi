import glob, os, subprocess, sys
e, m = sys.argv[1:3]
def bul(k, ad): return glob.glob(f"{k}/**/{ad}.ogg", recursive=True)[0]
L = [bul(e, "eski-00-0"), bul(m, "metin-00-0"), bul(e, "eski-03-1"), bul(m, "metin-03-1"), bul(e, "eski-08-2"), bul(m, "metin-08-2"), bul(m, "metin-05-1"), bul(m, "metin-14-0")]
g = []; f = ""
for i, y in enumerate(L): g += ["-i", y]; f += f"[{i}:a]aresample=44100,apad=pad_dur={0.7 if i % 2 == 0 else 1.6}[a{i}];"
f += "".join(f"[a{i}]" for i in range(len(L))) + f"concat=n={len(L)}:v=0:a=1,loudnorm=I=-16:TP=-1.5"
subprocess.run(["ffmpeg", "-v", "error", "-y", *g, "-filter_complex", f, "-ar", "44100", "-b:a", "160k", "sesler/deneme/turkce_ornek.mp3"], check=True)
sys.path.insert(0, "."); import kasa; kasa.dosya_sifrele("sesler/deneme/turkce_ornek.mp3", "sesler/deneme/turkce_ornek.mp3.enc")
