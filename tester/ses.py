# 1) her satir icin en iyi kaydi secer, zaman.json kurar  2) sesi + muzigi + efektleri miksler (out/a.wav)
import json, sys, subprocess, difflib, re, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format")
import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/tester"
BEK = ["Yeni oyunlarımızı herkesten önce ücretsiz denemek ister misin",
       "Google Play yeni bir oyunu yayınlamadan önce on dört gün test istiyor Bunun için senin yardımın lazım",
       "Bir Telefonunda Play Store'da açık olan Gmail hesabından bize bir mail at Konuya tester olmak istiyorum yaz",
       "İki Sana bir mail göndereceğiz İçindeki linklere sırayla dokun ve test kullanıcısı olun butonuna bas",
       "Üç Oyunu Play Store'dan indir Hepsi bu kadar",
       "Tek ricamız şu On dört gün boyunca oyunu silme Ara sıra aç birkaç dakika oyna",
       "Bir hata görürsen bize yaz oyunu birlikte geliştirelim Mail adresimiz ekranda Bekliyoruz"]
def sade(s): return re.sub(r"[^a-zçğıöşü ]", "", s.lower().replace("I", "ı").replace("İ", "i"))
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def kirp(x):
    n=SR//100; e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); on=np.where(e>max(.012,e.max()*.05))[0]
    a=max(0,on[0]-4)*n; b=min(len(x),(on[-1]+10)*n); y=x[a:b].copy(); f=n; y[:f]*=np.linspace(0,1,f); y[-4*f:]*=np.linspace(1,0,4*f); return y,a/SR

if sys.argv[1] == "zaman":
    z = json.load(open(K + "/zaman.json"))
    SEC = []
    for i in range(7):
        sk = []
        for s in range(3):
            w = z[f"{i}_{s}"]; duy = " ".join(q[0] for q in w)
            r = difflib.SequenceMatcher(None, sade(duy), sade(BEK[i])).ratio(); p = np.mean([q[3] for q in w])
            sk.append((r + .15 * p, s, duy))
        sk.sort(reverse=True); SEC.append(sk[0][1] if i != 2 else 1)
        print(i, "secilen", sk[0][1], round(sk[0][0], 3), "|", sk[0][2]); [print("   ", round(a, 3), b, c) for a, b, c in sk[1:]]
    bas, sure, kel, sesl = [], [], [], []; t = 0.0
    ON = [.12, .25, .25, .25, .25, .25, .25]; AR = [.35, .45, .75, .80, .55, .5, 1.1]
    for i, s in enumerate(SEC):
        x = oku(f"{K}/s{i}_{s}.flac"); w = z[f"{i}_{s}"]; son = w[-1][2]
        n = SR // 50; e = [np.sqrt((x[j:j+n]**2).mean()) for j in range(0, len(x)-n, n)]; m = max(e)
        k = int((son - .05) * 50)
        while k < len(e) and e[k] > m * .045 and k < (son + .35) * 50: k += 1
        y, at = kirp(x[:min(len(x), (k + 3) * n)]); y *= .12 / np.sqrt((y[np.abs(y) > .01]**2).mean()); y = np.tanh(y * 1.1) / 1.1
        d = round((ON[i] + len(y) / SR + AR[i]) * 30) / 30
        bas.append(t); sure.append(d); sesl.append(y); kel.append([[q[0], max(0, q[1] - at) + ON[i], q[2] - at + ON[i]] for q in w]); t += d
    DUR = t; env = np.zeros(int(DUR * 30) + 10)
    for i, y in enumerate(sesl):
        for f in range(len(env)):
            a = int((f / 30 - bas[i] - ON[i]) * SR)
            if 0 <= a < len(y): env[f] = np.sqrt((y[a:a + SR // 30]**2).mean())
    env = np.clip((env / (np.percentile(env[env > 0], 90))) - .12, 0, 1)
    json.dump(dict(bas=bas, sure=sure, kelime=kel, env=[round(float(v), 3) for v in env], sec=SEC, on=ON), open("zaman.json", "w"), ensure_ascii=False)
    print("sure", round(DUR, 2))
else:
    import tester as T
    z = json.load(open("zaman.json")); bas, ON, SEC = z["bas"], z["on"], z["sec"]; DUR = T.DUR
    m = kit.Mix(DUR); v = kit.Mix(DUR)
    for i, s in enumerate(SEC):
        x = oku(f"{K}/s{i}_{s}.flac"); w = json.load(open(K + "/zaman.json"))[f"{i}_{s}"]; son = w[-1][2]
        n = SR // 50; e = [np.sqrt((x[j:j+n]**2).mean()) for j in range(0, len(x)-n, n)]; mx = max(e); k = int((son - .05) * 50)
        while k < len(e) and e[k] > mx * .045 and k < (son + .35) * 50: k += 1
        y, at = kirp(x[:min(len(x), (k + 3) * n)]); y *= .12 / np.sqrt((y[np.abs(y) > .01]**2).mean()); y = np.tanh(y * 1.1) / 1.1
        m.add(y, bas[i] + ON[i]); v.add(y, bas[i] + ON[i])
    # muzik: ozgun neseli pizzicato dongusu (joje ile ayni aile), konusmada kisilir
    mz = kit.Mix(DUR); b = 60 / 120; ak = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]; mel = [76, None, 72, 74, 76, None, 79, None, 77, None, 74, 72, 74, None, 71, None]
    n = 0; tt = 0
    while tt < DUR:
        ch = ak[(n // 8) % 4]; h = n % 8
        if h in (0, 3, 6): mz.add(note(hz(ch[0] - 12), .3, "piano", .34, a=.004, r=.2), tt)
        if h % 2 == 1: [mz.add(note(hz(c + 12), .16, "piano", .10, a=.003, r=.1), tt) for c in ch]
        g = mel[n % 16]
        if g and ((n // 32) % 2 == 0 or n % 4 == 0): mz.add(note(hz(g), .22, "piano", .12, a=.003, r=.12), tt)
        if h in (0, 4): mz.add(sfx_thud(.22) * .28, tt)
        mz.add(sfx_tick() * .10, tt); n += 1; tt += b / 2
    L = min(len(mz.buf), len(m.buf)); m.buf[:L] += mz.buf[:L] * .20
    fx = lambda s, a, k=1.: m.add(s, max(0, a), k * .42)
    G = lambda i, tl: bas[i] + tl
    fx(sfx_ding(), .1, 1.0); fx(sfx_pop(700, .12), G(0, .05) + .3, 1.2); fx(sfx_pop(1000, .12), G(0, T.dw(0, 2)), 1.0); fx(sfx_pop(1300, .12), G(0, T.dw(0, 4)), 1.0)
    for i in range(1, 7): fx(sfx_whoosh(.4), bas[i] - .05, .8)
    t0, t1 = T.dw(1, 7) - .2, T.dw(1, 10)
    for j in range(14): fx(sfx_pop(600 + 40 * j, .07), G(1, t0 + j * (t1 - t0) / 14 + .05), .6)
    fx(sfx_type(int((T.fr(2, .58) - T.fr(2, .30)) / .07), .07), G(2, T.fr(2, .30)), .6)
    fx(sfx_type(int((T.fr(2, .90) - T.fr(2, .70)) / .07), .07, 1), G(2, T.fr(2, .70)), .6)
    fx(sfx_pop(1100, .1), G(2, T.fr(2, .97)), 1.2); fx(sfx_whoosh(.3), G(2, T.fr(2, .97)) + .05, .7); fx(sfx_ding(), G(2, T.fr(2, .97)) + .25, .8)
    fx(sfx_ding(), G(3, .1), .7)
    for f in (.16, .40, .58, .80): fx(sfx_pop(1100, .1), G(3, T.fr(3, f)), 1.2)
    fx(sfx_ding(), G(3, T.fr(3, .80)) + .2, 1.0)
    for f in (.30, .62): fx(sfx_pop(1100, .1), G(4, T.fr(4, f)), 1.2)
    fx(sfx_riser(.8), G(4, T.fr(4, .30)) + .1, .4); fx(sfx_thud(.5), G(4, T.dw(4, 4)), 1.0); fx(sfx_ding(), G(4, T.dw(4, 4)) + .05, 1.0)
    fx(sfx_thud(.4), G(5, T.dw(5, 3) - .1), .8); fx(sfx_thud(.5), G(5, T.dw(5, 7)), 1.0); fx(sfx_pop(900, .12), G(5, T.dw(5, 9) - .1), 1.0)
    fx(sfx_pop(800, .12), G(6, .05), 1.0); fx(sfx_pop(1200, .12), G(6, T.dw(6, 1) - .1), 1.0); fx(sfx_ding(), G(6, T.dw(6, T.GRUP[6][1] - 1) - .15), 1.0)
    m.save("out/a.wav")
    on = np.abs(v.buf) > .01; mu = mz.buf[:len(v.buf)] * .20
    print("ses-muzik farki dB", round(20 * np.log10(np.sqrt((v.buf[on]**2).mean()) / np.sqrt((mu[on[:len(mu)]]**2).mean())), 1), "sure", round(DUR, 2))
