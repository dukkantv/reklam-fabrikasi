"""Sürümde (release "kuyruk") hazır duran videoları yayın kuyruğuna ekler (24 Ara 2026).
İstekler şifreli dosyada: rapor/ekle_istek.json → [{"kanal", "video": sürümdeki dosya, "kapak": sürümdeki dosya, "baslik", "aciklama",
"etiketler": [...], "saat": "2026-12-25T13:30:00+03:00", "ek": {kayda eklenecek alanlar}, "maxrate": isteğe bağlı sıkıştırma ("6.2M"), "uzun": true ise yatay uzun video, "kapat": eski kuyruk kaydı (YouTube planı gizlenir,
Instagram/Facebook'a gitmez)}]. İş bitince liste boşaltılır."""
import json, os, subprocess, sys
KOK = os.path.dirname(os.path.abspath(__file__)); Y = os.path.join(KOK, "rapor", "ekle_istek.json"); DEPO = os.environ.get("GITHUB_REPOSITORY", "dukkantv/reklam-fabrikasi")


def indir(ad):
    if "/" in ad: return os.path.join(KOK, ad)      # depodaki hazır resim (ör. gorseller/x/kapak.jpg)
    if ad.startswith("tanitim-"):      # 25 Ara 2026: uygulama tanıtımları şifreli hâlde "tanitim-dosyalari" dalında durur
        import kasa, urllib.request
        yol = f"/tmp/ekle/{ad}"; urllib.request.urlretrieve(f"https://raw.githubusercontent.com/{DEPO}/tanitim-dosyalari/{ad}", yol); kasa.dosya_coz(yol); return yol
    subprocess.run([sys.executable, "kasa.py", "gh", "release", "download", "kuyruk", "-p", ad, "-D", "/tmp/ekle", "--clobber", "-R", DEPO], check=True, cwd=KOK); return f"/tmp/ekle/{ad}"


def main():
    L = json.load(open(Y, encoding="utf-8")) if os.path.exists(Y) else []; os.makedirs("/tmp/ekle", exist_ok=True); kalan = []
    for x in L:
        try:
            v = indir(x["video"])
            if x.get("maxrate"):      # Telegram paketi en çok 45 MB: çözünürlük düşmesin diye önce sıkıştırılır
                y = f"/tmp/ekle/s-{x['video']}"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", x["maxrate"], "-bufsize", "12M", "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "copy", "-movflags", "+faststart", y], check=True); v = y
            env = dict(os.environ, KAPAK_SEO="0", SABIT_YAYIN=x.get("saat", ""), KAYIT_EK=json.dumps(x.get("ek", {}), ensure_ascii=False))
            uzun_kapak = ""
            if x.get("kapak") and x.get("uzun"): uzun_kapak = indir(x["kapak"])      # 25 Ara 2026: uzun video (yatay kapak; Reels'e gitmez)
            elif x.get("kapak"): env["KISA_KAPAK"] = indir(x["kapak"])
            if x.get("kapat"):
                p = os.path.join(KOK, "kuyruk", x["kapat"] + ".json"); k = json.load(open(p, encoding="utf-8")); k.update(yt_atla=True, ig="hata", fb="hata", tg_paket=k.get("tg_paket") or "hata", yerine_gecen=x["video"]); json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            subprocess.run([sys.executable, "yt_kuyruk.py", "ekle", x["kanal"], v, x["baslik"], x.get("aciklama", ""), ",".join(x.get("etiketler", [])), "", uzun_kapak, str(x.get("kategori", "24"))], check=True, cwd=KOK, env=env)
        except Exception as e: print("eklenemedi:", str(e)[:200]); kalan.append(x)
    # 25 Ara 2026: sıraya giren hazır dosyalar ve sahne denemeleri (yama-*) sürümde birikmesin; kuyruktaki asıl kopya ayrı adla durur
    biten = {x[k] for x in L if x not in kalan for k in ("video", "kapak") if x.get(k) and "/" not in x[k] and not x[k].startswith("tanitim-")}
    r = subprocess.run(["gh", "release", "view", "kuyruk", "-R", DEPO, "--json", "assets", "--jq", ".assets[].name"], capture_output=True, text=True)
    for ad in [n for n in r.stdout.split() if n in biten or n.startswith("yama-")]:
        subprocess.run(["gh", "release", "delete-asset", "kuyruk", ad, "-y", "-R", DEPO], capture_output=True)
    json.dump(kalan, open(Y, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"{len(L) - len(kalan)} video eklendi, {len(kalan)} kaldı")
    if kalan: raise SystemExit(1)


if __name__ == "__main__": main()
