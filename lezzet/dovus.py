# Tabak düellosu: iki tabak aynı hız, aynı çatal, aynı hasar. Tek fark: oylardan gelen can. Kurallar iki tarafa birebir simetrik.
import math, random
R, U, HIZ, W, HASAR, S = 108, 118, 760., 4.3, (5, 9), 435        # tabak yarıçapı, çatal boyu, hız px/sn, çatal dönüşü rad/sn, hasar aralığı (rastgele; böylece TEK oy bile işe yarar), saha yarı kenarı
SON2, SONN = 24., 42.        # 24. saniyede hasar iki kat; 42. saniyede canı çok olan kazanır
class Dovus:
    def __init__(s, can, tohum):
        r = random.Random(tohum); s.ters = r.random() < .5; can = list(can)[::-1] if s.ters else list(can); a = r.uniform(0, 2 * math.pi); t = r.uniform(0, 2 * math.pi); s.can0 = list(can); s.can = list(can); s.K = []; s.olay = []; s.kazanan = None
        P = [[-215 * math.cos(a), -215 * math.sin(a)], [215 * math.cos(a), 215 * math.sin(a)]]; V = []
        for i in (0, 1): b = r.uniform(0, 2 * math.pi); V.append([HIZ * math.cos(b), HIZ * math.sin(b)])
        A = [t, r.uniform(0, 2 * math.pi)]; D = [r.choice((-1, 1)), r.choice((-1, 1))]; bek = [0., 0.]; aci = [0, 0]; esya = None; sonraki = 5.; tt = 0.; dt = 1 / 120; n = 0; tok = 0.; iki = False; alt = 0.
        while True:
            tt = n * dt; hz = HIZ * (1 + .6 * min(1, (tt - alt) / 3)) if alt else HIZ; sn_ = S - 170 * min(1, (tt - alt) / 3) if alt else S      # uzatmada saha daralır, hız artar
            if tt >= SON2 and not iki: iki = True; s.olay.append((tt, "iki", None))
            for i in (0, 1):
                for q in (0, 1):
                    P[i][q] += V[i][q] * dt
                    if abs(P[i][q]) > sn_ - R: P[i][q] = math.copysign(sn_ - R, P[i][q]); V[i][q] = -math.copysign(abs(V[i][q]), P[i][q]); z = r.uniform(-.35, .35); c_, s_ = math.cos(z), math.sin(z); V[i] = [V[i][0] * c_ - V[i][1] * s_, V[i][0] * s_ + V[i][1] * c_]; V[i][q] = -math.copysign(max(120, abs(V[i][q])), P[i][q])
                A[i] += W * D[i] * dt * (1.5 if alt else 1); bek[i] = max(0, bek[i] - dt)
            dx, dy = P[1][0] - P[0][0], P[1][1] - P[0][1]; d = math.hypot(dx, dy) or 1e-6; nx, ny = dx / d, dy / d
            if d < 2 * R:
                o = (2 * R - d) / 2; P[0][0] -= nx * o; P[0][1] -= ny * o; P[1][0] += nx * o; P[1][1] += ny * o; k = (V[0][0] - V[1][0]) * nx + (V[0][1] - V[1][1]) * ny
                if k > 0: V[0][0] -= k * nx; V[0][1] -= k * ny; V[1][0] += k * nx; V[1][1] += k * ny; s.olay.append((tt, "tok", None))
            uc = [(P[i][0] + (R + U) * math.cos(A[i]), P[i][1] + (R + U) * math.sin(A[i])) for i in (0, 1)]
            if math.hypot(uc[0][0] - uc[1][0], uc[0][1] - uc[1][1]) < 46 and tt - tok > .4: tok = tt; D = [-D[0], -D[1]]; s.olay.append((tt, "cin", ((uc[0][0] + uc[1][0]) / 2, (uc[0][1] + uc[1][1]) / 2)))
            vur = []        # iki vuruş aynı anda değerlendirilir (sıra avantajı yok)
            for i in (0, 1):
                j = 1 - i
                if bek[i] == 0 and any(math.hypot(P[i][0] + (R + U * z) * math.cos(A[i]) - P[j][0], P[i][1] + (R + U * z) * math.sin(A[i]) - P[j][1]) < R - 6 for z in (1, .6)): vur.append(i)
            for i in vur:
                j = 1 - i; h = r.randint(*HASAR) * (2 if iki else 1) * (2 if aci[i] else 1); aci[i] = max(0, aci[i] - 1); s.can[j] = max(0, s.can[j] - h); bek[i] = .55; D[i] = -D[i]; q = (P[j][0] - P[i][0]) / d, (P[j][1] - P[i][1]) / d; V[j] = [V[j][0] + q[0] * 500, V[j][1] + q[1] * 500]; s.olay.append((tt, "vur", (j, h, tuple(P[j]))))
            for i in (0, 1): v = math.hypot(*V[i]) or 1; k = hz + (v - hz) * (1 - 2.2 * dt); V[i] = [V[i][0] / v * k, V[i][1] / v * k]
            if esya is None and tt > sonraki:      # eşya iki tabağa eşit uzaklıktaki çizgide çıkar
                mx, my = (P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2
                for _ in range(40):
                    z = r.uniform(-500, 500); e = (mx - ny * z, my + nx * z)
                    if max(abs(e[0]), abs(e[1])) < S - 60 and math.hypot(e[0] - P[0][0], e[1] - P[0][1]) > R + 90: esya = (e[0], e[1], r.choice(["biber", "ayran"]), tt); s.olay.append((tt, "cikti", esya[2])); break
            if esya:
                a_ = [i for i in (0, 1) if math.hypot(P[i][0] - esya[0], P[i][1] - esya[1]) < R + 30]
                if a_:
                    i = a_[0] if len(a_) == 1 else r.choice(a_)
                    if esya[2] == "biber": aci[i] = 3
                    else: s.can[i] = min(s.can0[i], s.can[i] + 14)
                    s.olay.append((tt, esya[2], (i, tuple(P[i])))); esya = None; sonraki = tt + 5.5
            bit = min(s.can) <= 0 or tt > SONN
            if alt and tt > alt + 12 and s.can[0] == s.can[1]: s.can[r.choice((0, 1))] = 0; bit = True      # son çare: yazı tura
            if bit and s.can[0] == s.can[1]: s.can[0] = s.can[1] = 1; bit = False; (s.olay.append((tt, "altin", None)), [bek.__setitem__(i, .8) for i in (0, 1)]) if not alt else None; alt = alt or tt; esya = None        # aynı anda biterse: bir vuruşluk uzatma
            if n % 4 == 0 or bit: s.K.append((tuple(P[0]), tuple(P[1]), A[0], A[1], s.can[0], s.can[1], aci[0], aci[1], esya))
            if bit: s.kazanan = 0 if s.can[0] > s.can[1] else 1; s.olay.append((tt, "bitti", s.kazanan)); break
            n += 1
        s.sure = tt
        # tohumun yarısında iki taraf motorda yer değiştirir: hesap sırasından doğabilecek en küçük avantaj bile kalmaz
        if s.ters:
            s.can.reverse(); s.can0.reverse(); s.kazanan = 1 - s.kazanan; s.K = [(b, a, d, c, f, e, h, g, x) for a, b, c, d, e, f, g, h, x in s.K]
            s.olay = [(t, k, (1 - x[0], *x[1:]) if k in ("vur", "biber", "ayran") else 1 - x if k == "bitti" else x) for t, k, x in s.olay]
def _b(a): d = Dovus(a[:2], a[2]); return d.kazanan, d.sure, sum(o[1] == "vur" for o in d.olay)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(2) as h:
        for c in ((100, 100), (103, 100), (110, 100), (120, 100), (100, 120)):
            L = h.map(_b, [(*c, i) for i in range(800)], 50); s = sorted(x[1] for x in L); print(c, "soldaki kazandı %%%.1f" % (100 * sum(x[0] == 0 for x in L) / len(L)), "süre", [round(s[int(len(s) * q)], 1) for q in (.02, .1, .5, .9, .98)], "vuruş", sum(x[2] for x in L) / len(L), flush=True)
