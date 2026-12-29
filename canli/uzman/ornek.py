import glob, subprocess, sys
sys.path.insert(0, "."); import kasa
T = glob.glob("parca/**/*.ogg", recursive=True); bul = lambda ad: [t for t in T if t.endswith("/" + ad + ".ogg")][0]
L = [bul(a + "-" + k) for k in ("tarih-0", "hikaye-0") for a in ("duz", "ritim+odasiz", "ritim+gizem")]
g = []; f = ""
for i, y in enumerate(L): g += ["-i", y]; f += f"[{i}:a]aresample=44100,loudnorm=I=-16:TP=-1.5,aresample=44100,apad=pad_dur=1.8[a{i}];"
f += "".join(f"[a{i}]" for i in range(len(L))) + f"concat=n={len(L)}:v=0:a=1"
subprocess.run(["ffmpeg", "-v", "error", "-y", *g, "-filter_complex", f, "-ar", "44100", "-b:a", "160k", "o.mp3"], check=True); kasa.dosya_sifrele("o.mp3", "sesler/deneme/anlatim_ornek.mp3.enc")
