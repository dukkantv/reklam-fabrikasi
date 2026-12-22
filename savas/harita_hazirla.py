# Fetih haritaları hazırlığı (bir kez çalışır; çıktılar savas/veri/*.png + *.json depoda durur, üretimde bu dosyaya gerek yok).
# Sınırlar: Natural Earth (kamu malı) — iller 10m admin_1, ülkeler "tur" (Türkiye bakış açısı) 10m admin_0. GEO klasörüne indirilmiş olmalı.
import json, math, os, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import shape, box as kutu, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import translate
GEO = os.environ.get("GEO", "/home/claude/geo"); KOK = os.path.dirname(os.path.abspath(__file__)); CIK = os.path.join(KOK, "veri"); sys.path.insert(0, os.path.join(os.path.dirname(KOK), "arena"))
from iller import AD
BOLGE = {
 "marmara": ("MARMARA BÖLGESİ", "10 11 16 17 22 34 39 41 54 59 77"), "ege": ("EGE BÖLGESİ", "03 09 20 35 43 45 48 64"), "akdeniz": ("AKDENİZ BÖLGESİ", "01 07 15 31 32 33 46 80"),
 "icanadolu": ("İÇ ANADOLU BÖLGESİ", "06 18 26 38 40 42 50 51 58 66 68 70 71"), "karadeniz": ("KARADENİZ BÖLGESİ", "05 08 14 19 28 29 37 52 53 55 57 60 61 67 69 74 78 81"),
 "doguanadolu": ("DOĞU ANADOLU BÖLGESİ", "04 12 13 23 24 25 30 36 44 49 62 65 75 76"), "guneydogu": ("GÜNEYDOĞU ANADOLU", "02 21 27 47 56 63 72 73 79")}
KISA = {"USA": "ABD", "GBR": "Birleşik Krallık", "ARE": "BAE", "CHN": "Çin", "TWN": "Tayvan", "CYP": "Kıbrıs", "CYN": "KKTC", "BLR": "Belarus", "CZE": "Çekya", "COD": "D. Kongo", "COG": "Kongo", "ZAF": "Güney Afrika", "CAF": "Orta Afrika", "DOM": "Dominik Cum.", "STP": "Sao Tome", "CPV": "Yeşil Burun",
        "VCT": "Saint Vincent", "KNA": "Saint Kitts", "ATG": "Antigua", "TTO": "Trinidad", "MKD": "K. Makedonya", "PNG": "Papua Yeni Gine", "GNQ": "Ekvator Ginesi", "BIH": "Bosna Hersek", "LIE": "Lihtenştayn", "MMR": "Myanmar"}
EKLE = {"SYC": "Afrika", "MUS": "Afrika", "MDV": "Asya"}
KITA = {"avrupa": ("AVRUPA", "Europe", (-25, 34, 58, 72)), "asya": ("ASYA", "Asia", (25, -11, 150, 56)), "afrika": ("AFRİKA", "Africa", (-26, -36, 59, 38)), "kuzeyamerika": ("KUZEY AMERİKA", "North America", (-168, 6, -51, 74)), "guneyamerika": ("GÜNEY AMERİKA", "South America", (-83, -56, -33, 14)), "okyanusya": ("OKYANUSYA", "Oceania", (110, -48, 190, 16))}
OZEL_DEGIL = {"HKG", "MAC", "FLK", "GIB", "JEY", "GGY", "IMN", "ALD", "SXM", "CUW", "ABW", "GRL", "ATA"}      # bağımsız yarışmacı değil
SAHIP = {"GRL": "DNK", "GUF": "FRA", "PRI": "USA", "ALD": "FIN", "SJM": "NOR", "HKG": "CHN", "MAC": "CHN", "IMN": "GBR", "FLK": "GBR", "NCL": "FRA"}


def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2.5))) * 1.25       # Miller: kutuplar az şişer
def cokgenler(g): return [p for p in (g.geoms if isinstance(g, MultiPolygon) else [g]) if p.geom_type == "Polygon"]


def yap(ad, baslik, uyeler, cevre, bbox, w, h, hucre=13, kaydir=False, tur="il", pay=26):
    """uyeler: [(kimlik, görünen ad, geometri)] ; cevre: oynamayan komşu geometriler. Çıktı: hücre haritası (uint16 PNG) + json"""
    x0, y0, x1, y1 = bbox; Y0, Y1 = merc(y0), merc(y1); oran = 1.0 if tur != "il" else 1.0
    q = min((w - 2 * pay) / (x1 - x0), (h - 2 * pay) / (Y1 - Y0)); ox = (w - q * (x1 - x0)) / 2; oy = (h - q * (Y1 - Y0)) / 2
    def P(r):
        a = np.array(r)[:, :2]; X = a[:, 0].copy()
        if kaydir: X[X < 0] += 360
        return np.stack([ox + (X - x0) * q, h - oy - (np.array([merc(max(-84, min(84, v))) for v in a[:, 1]]) - Y0) * q], 1)
    sahip = np.full((h, w), -1, np.int16); cev = np.zeros((h, w), np.uint8)
    def doldur(m, g, v):
        for p in cokgenler(g):
            if kaydir:
                xs = [c[0] for c in p.exterior.coords]
                if min(xs) < 0 < max(xs) and max(xs) - min(xs) < 60 and min(xs) > -60: continue
            t = np.zeros((h, w), np.uint8); cv2.fillPoly(t, [np.round(P(p.exterior.coords) * 16).astype(np.int32)], 1, shift=4)
            for ic in p.interiors: cv2.fillPoly(t, [np.round(P(ic.coords) * 16).astype(np.int32)], 0, shift=4)
            m[t > 0] = v
    for g in cevre: doldur(cev, g, 1)
    if tur != "il":      # büyük ülkeler önce, küçükler üstte kalsın
        sira = sorted(range(len(uyeler)), key=lambda i: -uyeler[i][2].area)
    else: sira = range(len(uyeler))
    for i in sira: doldur(sahip, uyeler[i][2], i)
    # çok küçük üyeler: görünür daire
    enaz = 520 if tur == "ulke" else 900
    yy, xx = np.mgrid[0:h, 0:w].astype(np.int32)
    for i, (_, n, g) in enumerate(uyeler):
        if (sahip == i).sum() < enaz:
            g2 = max(cokgenler(g), key=lambda p: p.area); c = g2.representative_point(); a = P([(c.x, c.y)])[0]; r = math.sqrt(enaz / math.pi) + 1
            a[0] = min(max(a[0], r + 3), w - r - 3); a[1] = min(max(a[1], r + 3), h - r - 3)
            for d in range(0, 90, 3):       # dolu yere denk gelirse başka minik üyenin üstünü kapatma
                bul = None
                for k in range(12):
                    X, Y = a[0] + d * math.cos(k * math.pi / 6), a[1] + d * math.sin(k * math.pi / 6); m = (xx - X) ** 2 + (yy - Y) ** 2 <= r * r; al = np.unique(sahip[m])
                    if all(v == -1 or v == i or (sahip == v).sum() > 3 * enaz for v in al) and r < X < w - r and r < Y < h - r: bul = m; break
                if bul is not None: sahip[bul] = i; break
    # hücreler: her üyenin içinde sarsılmış ızgara + voronoi
    rg = np.random.default_rng(5); hm = np.zeros((h, w), np.uint16); H, hs = [], []
    for i in range(len(uyeler)):
        ys, xs = np.nonzero(sahip == i); pts = np.stack([xs, ys], 1); n = max(14, round(len(pts) / hucre ** 2)) if len(pts) / hucre ** 2 < 14 else round(len(pts) / hucre ** 2)
        s = pts[rg.choice(len(pts), min(n, len(pts)), replace=False)].astype(float)
        for _ in range(4):
            k = cKDTree(s).query(pts)[1]; c = np.bincount(k, minlength=len(s)); s = np.where(c[:, None] > 0, np.stack([np.bincount(k, pts[:, 0], len(s)), np.bincount(k, pts[:, 1], len(s))], 1) / np.maximum(1, c)[:, None], s)
        k = cKDTree(s).query(pts)[1]; u, k = np.unique(k, return_inverse=True); s = s[u]; hm[ys, xs] = len(H) + 1 + k; H += s.tolist(); hs += [i] * len(s)
    N = len(H); H = np.array(H); kom = set()
    for a, b in ((hm[:, :-1], hm[:, 1:]), (hm[:-1], hm[1:])):
        m = (a != b) & (a > 0) & (b > 0); kom |= set(map(tuple, np.unique(np.sort(np.stack([a[m], b[m]], 1), 1), axis=0) - 1))
    kom = {(int(a), int(b)) for a, b in kom}; deniz = []
    while True:       # adaları en yakın kıyılara bağla (deniz yolu)
        ata = list(range(N))
        def bul_(v):
            while ata[v] != v: ata[v] = ata[ata[v]]; v = ata[v]
            return v
        for a, b in kom: ata[bul_(a)] = bul_(b)
        k = np.array([bul_(v) for v in range(N)]); u, c = np.unique(k, return_counts=True)
        if len(u) == 1: break
        ek = set()
        for v in u[np.argsort(c)][:-1]:
            ic = np.nonzero(k == v)[0]; dis = np.nonzero(k != v)[0]; d, j = cKDTree(H[dis]).query(H[ic]); 
            for t in np.argsort(d)[:3 if len(ic) > 6 else 2]: ek.add(tuple(sorted((int(ic[t]), int(dis[j[t]])))))
        kom |= ek; deniz += list(ek)
    cv2.imwrite(f"{CIK}/{ad}.png", hm, [16, 9]); cv2.imwrite(f"{CIK}/{ad}_c.png", cev * 255, [16, 9])
    json.dump({"ad": ad, "baslik": baslik, "tur": tur, "w": w, "h": h, "uye": [[a, b] for a, b, _ in uyeler], "hucre": np.round(H, 1).tolist(), "sahip": hs, "komsu": sorted(kom), "deniz": sorted(set(deniz))}, open(f"{CIK}/{ad}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(ad, len(uyeler), "üye", N, "hücre", len(set(deniz)), "deniz yolu; en küçük:", sorted((hs.count(i), uyeler[i][1]) for i in range(len(uyeler)))[:4])


def main():
    sec = sys.argv[1:]; ist = lambda a: not sec or a in sec
    tr = {f["properties"]["iso_3166_2"][-2:]: shape(f["geometry"]) for f in json.load(open(f"{GEO}/tr.json"))["features"]}; W, H = 1400, 940
    for ad, (bas, pl) in BOLGE.items():
        if not ist(ad): continue
        pl = pl.split(); b = unary_union([tr[p] for p in pl]).bounds; yap(ad, bas, [(p, AD[p], tr[p]) for p in pl], [tr[p] for p in tr if p not in pl], b, W, H, {'karadeniz': 8, 'akdeniz': 10}.get(ad, 13))
    if ist("turkiye"): yap("turkiye", "TÜRKİYE", [(p, AD[p], tr[p]) for p in sorted(tr)], [], unary_union(list(tr.values())).bounds, 2100, 1410, 15)
    U = json.load(open(f"{GEO}/tur.geojson"))["features"]; G = {f["properties"]["ADM0_A3"]: (f["properties"], shape(f["geometry"]).buffer(0)) for f in U}
    ps = next(shape(f["geometry"]).buffer(0) for f in json.load(open(f"{GEO}/ne_10m_admin_0_countries.geojson"))["features"] if f["properties"]["ADM0_A3"] == "PSX")
    G["PSX"] = (G["PSX"][0], unary_union([G["PSX"][1], ps])); G["ISR"] = (G["ISR"][0], G["ISR"][1].difference(G["PSX"][1]))
    ulke = {k: [p["CONTINENT"], p["ISO_A2_EH"], KISA.get(k, p["NAME_TR"]), g] for k, (p, g) in G.items() if k not in OZEL_DEGIL and p["TYPE"] in ("Sovereign country", "Country", "Disputed", "Indeterminate", "Sovereignty") and (p["ISO_A2_EH"] != "-99" or k == "CYN") and k not in ("BRI", "BRT", "SCR", "PGA", "IOT")}
    ulke["CYN"][1] = "cyn"
    for k, s in SAHIP.items():
        if k in G and s in ulke: ulke[s][3] = unary_union([ulke[s][3], G[k][1]])
    print(len(ulke), "ülke")
    def kisi(k): return (ulke[k][1].lower(), ulke[k][2], ulke[k][3])
    for ad, (bas, kt, bb) in KITA.items():
        if not ist(ad): continue
        ky = ad == "okyanusya"; B = kutu(*bb) if not ky else None
        uy = [k for k, v in ulke.items() if v[0] == kt or EKLE.get(k, "").lower() == ad or (ad == "avrupa" and k in ("TUR", "GEO", "AZE", "ARM", "CYP", "CYN"))]
        L = []
        for k in uy:
            i, n, g = kisi(k); g = g if ky else g.simplify(.01).intersection(B)
            if not g.is_empty: L.append((i, n, unary_union([p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type in ("Polygon", "MultiPolygon")])))
        cev = [v[3] if ky else v[3].intersection(B) for k, v in ulke.items() if k not in uy and (ky or not v[3].intersection(B).is_empty)]
        if ky: bb = (110, -48, 215, 16)
        yap(ad, bas, L, [c for c in cev if not c.is_empty], bb, 2100, 1410, 15, kaydir=ky, tur="ulke")
    if ist("dunya"):
        def sar(g):      # 169° batının batısı (Çukotka, Samoa, Tonga) haritanın sağına
            return unary_union([translate(p, 360) if p.bounds[2] < -168.9 else p for p in cokgenler(g)]).intersection(kutu(-169, -56, 192, 78))
        yap("dunya", "DÜNYA", [(i, n, sar(g.simplify(.02))) for i, n, g in map(kisi, ulke)], [], (-169, -56, 192, 78), 2800, 1600, 14, tur="ulke")
main()
