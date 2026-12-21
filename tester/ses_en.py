# zaman: en iyi kaydi secer, metinle hizalar; mix: ses+muzik+efekt
import json, sys, difflib, re, numpy as np, subprocess
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format")
import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/tester_en"; M = json.load(open(K + "/metin.json"))
SAYI = {"14": "fourteen", "1": "one", "2": "two", "3": "three"}
def sade(w): w = re.sub(r"[^a-z0-9]", "", w.lower()); return SAYI.get(w, w)
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def kirp(i, s, w):
    x = oku(f"{K}/s{i}_{s}.flac"); son = w[-1][2]; n = SR // 50
    e = [np.sqrt((x[j:j+n]**2).mean()) for j in range(0, len(x)-n, n)]; mx = max(e); k = int((son - .05) * 50)
    while k < len(e) and e[k] > mx * .045 and k < (son + .35) * 50: k += 1
    x = x[:min(len(x), (k + 3) * n)]; n = SR // 100
    e = np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0, len(x)-n, n)]); on = np.where(e > max(.012, e.max()*.05))[0]
    a = max(0, on[0]-4)*n; b = min(len(x), (on[-1]+10)*n); y = x[a:b].copy(); f = n; y[:f] *= np.linspace(0,1,f); y[-4*f:] *= np.linspace(1,0,4*f)
    y *= .12 / np.sqrt((y[np.abs(y) > .01]**2).mean()); return np.tanh(y * 1.1) / 1.1, a / SR
def hizala(i, w):
    B = M[i].split(); a = [sade(q) for q in B]; d = [sade(q[0]) for q in w]; T = [None] * len(B)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, a, d, autojunk=False).get_opcodes():
        if op == "equal":
            for q in range(a1 - a0): T[a0 + q] = (w[b0 + q][1], w[b0 + q][2])
        elif op == "replace":
            s0, s1 = w[b0][1], w[b1 - 1][2]; n = a1 - a0
            for q in range(n): T[a0 + q] = (s0 + (s1 - s0) * q / n, s0 + (s1 - s0) * (q + 1) / n)
    for q in range(len(T)):
        if T[q] is None: p = T[q - 1][1] if q else 0; T[q] = (p, p + .05)
    return [[b, *t] for b, t in zip(B, T)]
if sys.argv[1] == "liste":
    z = json.load(open(K + "/zaman.json"))
    for i in range(7):
        a = [sade(q) for q in M[i].split()]
        for s in range(4):
            w = z[f"{i}_{s}"]; print(i, s, round(difflib.SequenceMatcher(None, a, [sade(q[0]) for q in w]).ratio(), 2), round(np.mean([q[3] for q in w]), 2), "sn", round(w[-1][2] - w[0][1], 1), " ".join(q[0] for q in w))
elif sys.argv[1] == "zaman":
    SEC = list(map(int, sys.argv[2])); z = json.load(open(K + "/zaman.json"))
    bas, sure, kel, sesl = [], [], [], []; t = 0.
    ON = [.12] + [.25] * 6; AR = [.35, .45, 1.0, .9, .75, .5, 1.1]
    for i, s in enumerate(SEC):
        w = z[f"{i}_{s}"]; y, at = kirp(i, s, w); d = round((ON[i] + len(y) / SR + AR[i]) * 30) / 30
        bas.append(t); sure.append(d); sesl.append(y); kel.append([[q[0], max(0, q[1] - at) + ON[i], q[2] - at + ON[i]] for q in hizala(i, w)]); t += d
    env = np.zeros(int(t * 30) + 10)
    for i, y in enumerate(sesl):
        for f in range(len(env)):
            a = int((f / 30 - bas[i] - ON[i]) * SR)
            if 0 <= a < len(y): env[f] = np.sqrt((y[a:a + SR // 30]**2).mean())
    env = np.clip(env / np.percentile(env[env > 0], 90) - .12, 0, 1)
    json.dump(dict(bas=bas, sure=sure, kelime=kel, env=[round(float(v), 3) for v in env], sec=SEC, on=ON), open("zaman.json", "w")); print("sure", round(t, 2), [round(b, 1) for b in bas])
else:
    import tester_en as T
    src = open("ses.py").read()
    z = json.load(open("zaman.json")); bas, ON, SEC = z["bas"], z["on"], z["sec"]; DUR = T.DUR; Z = json.load(open(K + "/zaman.json"))
    m = kit.Mix(DUR); v = kit.Mix(DUR)
    for i, s in enumerate(SEC):
        y, _ = kirp(i, s, Z[f"{i}_{s}"]); m.add(y, bas[i] + ON[i]); v.add(y, bas[i] + ON[i])
    a = src.index("    mz = kit.Mix(DUR)"); b = src.index("    fx(sfx_ding(), .1, 1.0)")
    exec("if 1:\n" + src[a:b])      # muzik + yardimcilar: Turkce surumle ayni
    d, e = T.dw, T.ds
    fx(sfx_ding(), .1, 1.); fx(sfx_pop(700, .12), .35, 1.2)
    for j in range(3): fx(sfx_pop(800 + 150 * j, .1), G(0, d(0, 4 + j) - .1), .8)
    fx(sfx_pop(1000, .12), G(0, d(0, 8))); fx(sfx_pop(1300, .12), G(0, d(0, 11))); fx(sfx_ding(), G(0, d(0, 11)), .7)
    for i in range(1, 7): fx(sfx_whoosh(.4), bas[i] - .05, .8)
    t0, t1 = d(1, 11) - .1, e(1, 15) + .1
    for j in range(14): fx(sfx_pop(600 + 40 * j, .07), G(1, t0 + j * (t1 - t0) / 14 + .05), .6)
    fx(sfx_type(int((d(2, 11) - d(2, 5)) / .07), .07), G(2, d(2, 5)), .6); fx(sfx_type(int((e(2, 22) - d(2, 17)) / .07), .07, 1), G(2, d(2, 17)), .6)
    g_ = G(2, e(2, 22) + .22); fx(sfx_pop(1100, .1), g_, 1.2); fx(sfx_whoosh(.3), g_ + .05, .7); fx(sfx_ding(), g_ + .25, .8)
    fx(sfx_ding(), G(3, .1), .7)
    for q in (e(3, 7), e(3, 10), d(3, 13) + .35, d(3, 18) + .25): fx(sfx_pop(1100, .1), G(3, q), 1.2)
    fx(sfx_ding(), G(3, d(3, 18) + .45))
    fx(sfx_pop(1100, .1), G(4, d(4, 2) + .15), 1.2); fx(sfx_pop(1100, .1), G(4, e(4, 7)), 1.2); fx(sfx_thud(.5), G(4, d(4, 9))); fx(sfx_ding(), G(4, d(4, 9)) + .05)
    fx(sfx_thud(.4), G(5, d(5, 5) - .1), .8); fx(sfx_thud(.5), G(5, d(5, 7) + .15)); fx(sfx_pop(900, .12), G(5, d(5, 11) - .1))
    fx(sfx_pop(800, .12), G(6, .05)); fx(sfx_pop(1200, .12), G(6, d(6, 4) - .15)); fx(sfx_ding(), G(6, d(6, 20) - .1))
    m.save("out/a.wav"); print("tamam", DUR)
