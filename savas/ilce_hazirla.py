# İlçe haritaları hazırlığı (bir kez çalışır, çıktılar savas/ilce/*.png + *.json depoda durur).
# İlçe sınırları: geoBoundaries TUR ADM2 = © OpenStreetMap katkıcıları (ODbL) → videoda küçük yazıyla belirtilir. GEO klasöründe ilce.json (ADM2) + adm1.json (ADM1) olmalı.
#   python savas/ilce_hazirla.py Diyarbakır Konya ...      ya da çift:  "Diyarbakır+Kahramanmaraş"
import json, math, os, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import shape, MultiPolygon
from shapely.ops import unary_union
GEO = os.environ.get("GEO", "/home/claude/geo"); KOK = os.path.dirname(os.path.abspath(__file__)); CIK = os.path.join(KOK, "ilce"); W, H = 1000, 860
merc = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
cok = lambda g: [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon"]
kisa = lambda ad: "Merkez" if "merkez" in ad.lower() else ad.replace("Onsekizmart", "").strip()
slug = lambda s: s.lower().replace("i̇", "i").translate(str.maketrans("çğıöşüâî", "cgiosuai")).replace(" ", "")


def yukle():
    """il → [(ilçe, geometri)]; ilçe en çok örtüştüğü ile yazılır (973 ilçe, 81 ilde resmî sayılarla tutuyor)"""
    il = [(f["properties"]["shapeName"].replace("â", "a"), shape(f["geometry"]).buffer(0)) for f in json.load(open(f"{GEO}/adm1.json"))["features"]]; D = {k: [] for k, _ in il}
    for f in json.load(open(f"{GEO}/ilce.json"))["features"]:
        g = shape(f["geometry"]).buffer(0); k = max(il, key=lambda x: x[1].intersection(g).area if x[1].intersects(g) else 0)[0]; D[k].append((kisa(f["properties"]["shapeName"]), g))
    return D


def yap(ad, baslik, gruplar, cevre, w=W, h=H, hedef=2300):
    """gruplar: [(il adı, [(ilçe, geometri)], (x, y, en, boy) kutusu)] → tek hücre haritası; gruplar arası en yakın hücreler köprüyle bağlanır"""
    sahip = np.full((h, w), -1, np.int16); cev = np.zeros((h, w), np.uint8); uye = []; takim = []; olc = []
    for gi, (il, L, (kx, ky, kw, kh)) in enumerate(gruplar):
        U = unary_union([g for _, g in L]); x0, y0, x1, y1 = U.bounds; Y0, Y1 = merc(y0), merc(y1); q = min(kw / (x1 - x0), kh / (Y1 - Y0)); ox = kx + (kw - q * (x1 - x0)) / 2; oy = ky + (kh - q * (Y1 - Y0)) / 2
        P = lambda r: np.stack([ox + (np.array(r)[:, 0] - x0) * q, oy + (Y1 - np.array([merc(v) for v in np.array(r)[:, 1]])) * q], 1)
        def doldur(m, g, v):
            for p in cok(g):
                t = np.zeros((h, w), np.uint8); cv2.fillPoly(t, [np.round(P(p.exterior.coords) * 16).astype(np.int32)], 1, shift=4)
                for ic in p.interiors: cv2.fillPoly(t, [np.round(P(ic.coords) * 16).astype(np.int32)], 0, shift=4)
                m[t > 0] = v
        if len(gruplar) == 1: [doldur(cev, g, 1) for g in cevre]
        for n, g in sorted(L, key=lambda a: -a[1].area): doldur(sahip, g, len(uye)); uye.append([slug(il + "-" + n), n]); takim.append(gi)
    kara = (sahip >= 0).sum(); hucre = math.sqrt(kara / hedef); rg = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w].astype(np.int32)
    ilk = sahip.copy(); alan = np.array([(ilk == i).sum() for i in range(len(uye))]); en = 1500 if len(uye) < 40 else 900
    for i in np.argsort(-alan):      # çok küçük ilçe görünür kalsın (en küçük en son: üstü kapanmasın)
        if alan[i] < en: ys, xs = np.nonzero(ilk == i); cx, cy = xs.mean(), ys.mean(); r = math.sqrt(en / math.pi); m = ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & (sahip >= 0); sahip[m] = i
    hm = np.zeros((h, w), np.uint16); HC, hs = [], []
    for i in range(len(uye)):
        ys, xs = np.nonzero(sahip == i); pts = np.stack([xs, ys], 1); n = max(12, round(len(pts) / hucre ** 2)); s = pts[rg.choice(len(pts), min(n, len(pts)), replace=False)].astype(float)
        for _ in range(4): k = cKDTree(s).query(pts)[1]; c = np.bincount(k, minlength=len(s)); s = np.where(c[:, None] > 0, np.stack([np.bincount(k, pts[:, 0], len(s)), np.bincount(k, pts[:, 1], len(s))], 1) / np.maximum(1, c)[:, None], s)
        k = cKDTree(s).query(pts)[1]; u, k = np.unique(k, return_inverse=True); s = s[u]; hm[ys, xs] = len(HC) + 1 + k; HC += s.tolist(); hs += [i] * len(s)
    N = len(HC); HC = np.array(HC); kom = set()
    for a, b in ((hm[:, :-1], hm[:, 1:]), (hm[:-1], hm[1:])): m = (a != b) & (a > 0) & (b > 0); kom |= set(map(tuple, np.unique(np.sort(np.stack([a[m], b[m]], 1), 1), axis=0) - 1))
    kom = {(int(a), int(b)) for a, b in kom}; deniz = []
    if len(gruplar) == 2:      # iki il arası "köprü": en yakın 14 hücre çifti
        T = np.array([takim[v] for v in hs]); A, B = np.nonzero(T == 0)[0], np.nonzero(T == 1)[0]; d, j = cKDTree(HC[B]).query(HC[A], k=1); ek = {(int(A[t]), int(B[j[t]])) for t in np.argsort(d)[:14]}; kom |= {tuple(sorted(e)) for e in ek}; deniz += sorted(tuple(sorted(e)) for e in ek)
    while True:
        ata = list(range(N))
        def bul(v):
            while ata[v] != v: ata[v] = ata[ata[v]]; v = ata[v]
            return v
        for a, b in kom: ata[bul(a)] = bul(b)
        k = np.array([bul(v) for v in range(N)]); u, c = np.unique(k, return_counts=True)
        if len(u) == 1: break
        for v in u[np.argsort(c)][:-1]:
            ic = np.nonzero(k == v)[0]; dis = np.nonzero(k != v)[0]; d, j = cKDTree(HC[dis]).query(HC[ic]); ek = [tuple(sorted((int(ic[t]), int(dis[j[t]])))) for t in np.argsort(d)[:3]]; kom |= set(ek); deniz += ek
    cv2.imwrite(f"{CIK}/{ad}.png", hm, [16, 9]); cv2.imwrite(f"{CIK}/{ad}_c.png", cev * 255, [16, 9])
    json.dump(dict(ad=ad, baslik=baslik, tur="il", w=w, h=h, uye=uye, takim=takim, iller=[g[0] for g in gruplar], hucre=np.round(HC, 1).tolist(), sahip=hs, komsu=sorted(kom), deniz=sorted(set(deniz))), open(f"{CIK}/{ad}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(ad, len(uye), "ilçe", N, "hücre; en küçük", sorted((hs.count(i), uye[i][1]) for i in range(len(uye)))[:3])


def main():
    D = yukle(); os.makedirs(CIK, exist_ok=True)
    for a in sys.argv[1:]:
        ils = a.split("+")
        if len(ils) == 1:
            U = unary_union([g for _, g in D[a]]); kutu = U.buffer(1.2); cev = [g for k, L in D.items() if k != a for _, g in L if g.intersects(kutu)]; yap(slug(a), a.replace("i", "İ").replace("ı", "I").upper(), [(a, D[a], (14, 14, W - 28, H - 28))], cev)
        else: h2 = 900; yap("-".join(map(slug, ils)), " / ".join(ils), [(ils[0], D[ils[0]], (14, 12, W - 28, h2 // 2 - 34)), (ils[1], D[ils[1]], (14, h2 // 2 + 22, W - 28, h2 // 2 - 34))], [], h=h2, hedef=2800)
main()
