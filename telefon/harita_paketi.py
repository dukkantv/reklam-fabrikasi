# Telefon oyunu haritaları: 720 px genişlik, dikey ekrana göre uzatılmış. python telefon/harita_paketi.py <çıktı klasörü>
import json, os, sys, cv2, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = sys.argv[1]; W = 720
for a in ("turkiye", "marmara", "ege", "icanadolu", "akdeniz", "karadeniz", "guneydogu", "doguanadolu"):
    d = json.load(open(f"{KOK}/savas/veri/{a}.json", encoding="utf-8")); im = cv2.imread(f"{KOK}/savas/veri/{a}.png", -1).astype(np.uint16); ys, xs = np.nonzero(im); x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7; x0, y0 = max(0, x0), max(0, y0); k = im[y0:y1, x0:x1]; h0, w0 = k.shape
    dog = h0 / w0 * W; H = int(min(690, max(dog, min(dog * (2.15 if a == "turkiye" else 1.5), 640)))); g = min(1, 690 / dog); w = int(W * g); k = cv2.resize(k, (w, H), interpolation=cv2.INTER_NEAREST); z = np.zeros((H, W), np.uint16); o = (W - w) // 2; z[:, o:o + w] = k
    f = z.ravel(); b = np.nonzero(np.diff(f))[0] + 1; b = np.r_[0, b, len(f)]; L = []
    for i in range(len(b) - 1):
        n = int(b[i + 1] - b[i])
        while n > 0: m = min(n, 65535); L += [int(f[b[i]]), m]; n -= m
    N = len(d["hucre"]); var = np.bincount(f, minlength=N + 1)[1:]; assert (var > 0).mean() > .99, a
    kom = [[] for _ in range(N)]
    for p, q in d["komsu"]: kom[p].append(q); kom[q].append(p)
    H_ = [[round((x - x0) * w / w0 + o, 1), round((y - y0) * H / h0, 1)] for x, y in d["hucre"]]; np.array(L, "<u2").tofile(f"{C}/{a}.bin"); json.dump({"ad": a, "baslik": d["baslik"], "w": W, "h": H, "uye": d["uye"], "hucre": H_, "sahip": d["sahip"], "komsu": kom}, open(f"{C}/{a}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(a, H, round(H / dog, 2), N, os.path.getsize(f"{C}/{a}.bin") // 1024, os.path.getsize(f"{C}/{a}.json") // 1024, "KB")
