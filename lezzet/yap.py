# Günün Lezzet Savaşı videosu.  python lezzet/yap.py gun [YYYY-AA-GG]  → out/video.mp4 + out/yayin.json   |  say [gün]: yalnız oyları sayar, maçın tohumunu kilitler  |  python lezzet/yap.py kaydet <kuyruk kimliği>
import datetime as dt, json, os, sys
import sezon; from sezon import IL, KURAL
def hazirla(gun, d, say=None):
    """maç günüyse oyları sayar, yemeği seçer, maçın tohumunu belirler (tohum oylara bağlıdır: sonuç önceden bilinemez)"""
    tur, no = sezon.TAKVIM[gun]
    if tur in ("lansman", "secim"): return tur, no
    k = f"{tur}{no}"; il = sezon.rakipler(d, tur, no); say = say or sezon.yorumlar; son = sezon.kapanis(gun)
    if k in d.setdefault("mac", {}): return tur, no      # oylar bir kez sayılır, maç bir kez oynanır
    if tur == "ceyrek":
        oy, top = sezon.ceyrek_say(say(d["yapilan"][f"secim{no}"], son), il); m = {"il": il, "oy": [top[i] for i in il], "secim": [oy[i] for i in il], "kura": []}
        for i in il: d["secilen"][i], ku = sezon.yemek_sec(oy[i], i, gun); m["kura"].append(ku)
    else:
        on = [f"ceyrek{2 * no}", f"ceyrek{2 * no + 1}"] if tur == "yari" else ["yari0", "yari1"]; top = sezon.destek_say([say(d["yapilan"][x], son) for x in on], il, d["secilen"]); m = {"il": il, "oy": [top[i] for i in il]}
    m["tohum"] = sezon.tohum(k, gun, *il, *m["oy"], os.environ.get("GITHUB_RUN_ID", "")); d["mac"][k] = m; return tur, no      # tohum = oylar + o anki çalışma numarası: sonucu kimse önceden bilemez; hemen depoya yazılır, sonra değişmez
def metin(tur, no, d):
    y = lambda i: IL[i][4][d["secilen"][i]][1]; K = lambda i: IL[i][1]; son = "\n\nBu bir oyun simülasyonudur; gerçek hayatta hangi yemeğin daha güzel olduğunu söylemez. Hepsi bizim, hepsi lezzetli. 🇹🇷\n\n#lezzetsavaşı #illersavasi #yemek #shorts"
    if tur == "lansman": return "LEZZET SAVAŞI Başlıyor! Hangi Şehrin Yemeği Şampiyon Olur? 🍽️ #shorts", "8 şehir, 24 tescilli yemek, 1 şampiyon! Yarışacak yemeği sen seçiyorsun.\n\n👇 Şehrin listede yok mu? İlini yoruma yaz; 2. sezon olursa iller en çok istenenlerden seçilir.\n\n" + KURAL + son, ["lezzet savaşı", "yöresel yemekler", "hangi şehrin yemeği", "yemek turnuvası", "81 il", "iller savaşı", "adana kebap", "çiğ köfte", "baklava", "künefe"]
    if tur == "secim":
        a, b = sezon.CEYREK[no]; L = "\n".join(f"{3 * n + j + 1} → {q[1]} ({K(i)})" for n, i in enumerate((a, b)) for j, q in enumerate(IL[i][4])); g = sezon.GUN[("ceyrek", no)]; mg = f"{int(g[8:])} Aralık"
        return f"{IL[a][0]} mı {IL[b][0]} mı? Yarışacak Yemeği SEN Seç! 🍽️ Lezzet Savaşı #shorts".replace("ANTEP mı", "ANTEP mi").replace("KAYSERİ mı", "KAYSERİ mi").replace("RİZE mı", "RİZE mi"), f"Numaranı yoruma yaz 👇\n{L}\n\n⏰ Oylar {mg} 10:00'da kapanır, maç aynı gün 16:00'da!\n\n" + KURAL + son, ["lezzet savaşı", f"{K(a)} yemekleri".lower(), f"{K(b)} yemekleri".lower(), "yöresel yemekler", f"{K(a)} mı {K(b)} mı".lower(), "yemek turnuvası", "iller savaşı", "81 il"] + [q[1].replace("İ", "i").replace("I", "ı").lower() for i in (a, b) for q in IL[i][4]]
    m = d["mac"][f"{tur}{no}"]; a, b = m["il"]; T = {"ceyrek": "Çeyrek Final", "yari": "Yarı Final", "final": "BÜYÜK FİNAL"}[tur]; oy = f"Gelen oylar: {K(a)} {m['oy'][0]}, {K(b)} {m['oy'][1]}. Başlangıç canı: {K(a)} {100 + min(20, m['oy'][0])}, {K(b)} {100 + min(20, m['oy'][1])}."
    if tur == "ceyrek": oy += "\n" + "\n".join(f"{K(i)}: " + ", ".join(f"{IL[i][4][j][1]} {o}" for j, o in enumerate(m["secim"][n])) + (" → kura" if m["kura"][n] else "") for n, i in enumerate((a, b)))
    cag = "👇 2. sezonda hangi iller yarışsın? Yoruma yaz!" if tur == "final" else "👇 Kazanan ilin adını yoruma yaz, sonraki turda +1 can ver!"
    return f"{y(a)} vs {y(b)}! {IL[a][0]} mı {IL[b][0]} mı? 🍽️ Lezzet Savaşı {T} #shorts".replace("ANTEP mı", "ANTEP mi").replace("KAYSERİ mı", "KAYSERİ mi").replace("RİZE mı", "RİZE mi"), f"{oy}\n\n{cag}\n\n" + KURAL + son, ["lezzet savaşı", y(a).replace("İ", "i").replace("I", "ı").lower(), y(b).replace("İ", "i").replace("I", "ı").lower(), f"{K(a)} mı {K(b)} mı".lower(), "yöresel yemekler", "yemek turnuvası", "iller savaşı", "81 il"]
def main():
    d = sezon.oku()
    if sys.argv[1] == "kaydet":
        y = json.load(open(f"{sezon.BURA}/out/yayin.json", encoding="utf-8")); d2 = y["durum"]; k = y["ad"]; d2["yapilan"][k] = sys.argv[2]
        if y.get("kazanan"): d2["kazanan"][k] = y["kazanan"]
        sezon.yaz(d2); return
    if sys.argv[1] == "oy_dene":      # yorum okuma denemesi: yalnız sayı yazar, kişi/metin yazmaz
        H = {}
        for k in sys.argv[2].split(): Y = sezon.yorumlar(k, dt.datetime.now(sezon.TR)); print("YORUM", k, "YouTube", sum(a[:3] == "yt:" for a, _ in Y), "Instagram", sum(a[:3] == "ig:" for a, _ in Y)); H[k] = [(a[:3], str(sezon.tohum(a) % 10**6), m) for a, m in Y]
        json.dump(H, open("/tmp/lezzet-yorum.json", "w", encoding="utf-8"), ensure_ascii=False); return      # adsız metinler; iş akışı şifreleyip saklar (sayım denetimi)
    if sys.argv[1] == "tazele":      # hazır denemeyi yayınlarken başlık/açıklama güncel kurallardan yeniden yazılır
        p = f"{sezon.BURA}/out/yayin.json"; y = json.load(open(p, encoding="utf-8")); tur, no = sezon.TAKVIM[y["gun"]]; y["baslik"], y["aciklama"], y["etiketler"] = metin(tur, no, y["durum"]); y["durum"] = {**d, **{k: {**d.get(k, {}), **v} for k, v in y["durum"].items()}}; json.dump(y, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return
    gun = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else str(dt.datetime.now(sezon.TR).date())
    if gun not in sezon.TAKVIM: print("Bugün Lezzet Savaşı yok"); return
    tur, no = sezon.TAKVIM[gun]
    if f"{tur}{no}" in d["yapilan"]: print("Bugünkü video zaten hazır"); return
    if tur not in ("lansman", "secim") and dt.datetime.now(sezon.TR) < sezon.kapanis(gun): sys.exit("Oylama daha kapanmadı")
    hazirla(gun, d)
    if sys.argv[1] == "say": sezon.yaz(d); print("Sayıldı:", d.get("mac", {}).get(f"{tur}{no}")); return
    import lezzet_film as film; V = film.uret(tur, no, d); b, a, e = metin(tur, no, d); assert len(b) <= 100, b
    json.dump({"ad": f"{tur}{no}", "baslik": b, "aciklama": a, "etiketler": e, "kazanan": V.il[V.D.kazanan] if V.D else None, "durum": d, "sure": V.sure, "saat": "20:47" if tur == "lansman" else "16:00", "gun": gun}, open(f"{sezon.BURA}/out/yayin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Bitti:", b)
if __name__ == "__main__": main()
