"""Günün ilçe savaşı (24 Ara 2026). Sıra: savas/ilce/sira.json [{gun, ad, saat, taslak?}].
python savas/ilce_yayin.py sor   → GITHUB_ENV'e AD, HAZIR, ATLA yazar
python savas/ilce_yayin.py ekle  → videoyu Instagram + Facebook + TikTok paketi için kuyruğa koyar. YouTube'a gitmez (YT_ATLA):
aynı kalıptan toplu video YouTube'da para kazanmayı riske atar. Yeni il/eşleşme eklemek için sira.json'a satır ekle; haritası
savas/ilce/<ad>.json yoksa önce savas/ilce_hazirla.py ile hazırlanır."""
import datetime as dt, glob, json, os, subprocess, sys
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURA); TR = dt.timezone(dt.timedelta(hours=3)); D = "/tmp/ilce"
DEPO = os.environ.get("GITHUB_REPOSITORY", "dukkantv/reklam-fabrikasi")


def gunun():
    gun = os.environ.get("GUN", "").strip() or dt.datetime.now(TR).date().isoformat()
    return gun, next((x for x in json.load(open(f"{BURA}/ilce/sira.json", encoding="utf-8")) if x["gun"] == gun), None)


def kuyrukta(ad):
    for p in glob.glob(f"{KOK}/kuyruk/*-ilturnuva.json") + glob.glob(f"{KOK}/kuyruk/arsiv/*-ilturnuva.json"):
        try:
            k = json.load(open(p, encoding="utf-8"))
            if k.get("ilce") == ad and k.get("durum") != "iptal": return True
        except Exception: pass
    return False


def indir(ad):
    os.makedirs(D, exist_ok=True); subprocess.run([sys.executable, f"{KOK}/kasa.py", "gh", "release", "download", "kuyruk", "-p", f"ilce-{ad}.*", "-D", D, "--clobber", "-R", DEPO], cwd=KOK, capture_output=True)
    return os.path.exists(f"{D}/ilce-{ad}.mp4") and os.path.exists(f"{D}/ilce-{ad}.json")


def sor():
    gun, x = gunun(); atla = not x or kuyrukta(x["ad"]); hazir = bool(x) and not atla and indir(x["ad"])
    print(f"{gun}: {x['ad'] if x else 'maç yok'} | atla: {atla} | hazır: {hazir}")
    if os.environ.get("GITHUB_ENV"): open(os.environ["GITHUB_ENV"], "a").write(f"AD={x['ad'] if x else ''}\nATLA={'1' if atla else ''}\nHAZIR={'1' if hazir else ''}\n")


def ekle():
    gun, x = gunun(); ad = x["ad"]; v = f"{D}/ilce-{ad}.mp4"
    if not indir(ad): raise SystemExit(f"video yok: {ad}")
    y = json.load(open(v[:-4] + ".json", encoding="utf-8")); kap = v[:-4] + ".jpg"
    if not os.path.exists(kap): subprocess.run([sys.executable, f"{BURA}/ilce.py", ad, "kapak"], check=True, env=dict(os.environ, TOHUM=str(y["tohum"]))); kap = f"{BURA}/out/ilce-{ad}.jpg"
    z = dt.datetime.fromisoformat(f"{gun}T{x.get('saat', '19:37')}:00+03:00"); z = max(z, dt.datetime.now(TR) + dt.timedelta(minutes=45)); ek = {"ilce": ad, "tiktok": y["tiktok"], "tg_gunu": True}
    if x.get("tt"): ek.update(tt_web=x["tt"], tt_buffer=x.get("tt_buffer", ""))      # TikTok'a Buffer ile önceden planlandı (tt_buffer.py)
    elif x.get("taslak"): ek["tt_taslak"] = True      # video TikTok gelen kutusuna önceden bırakıldı (tiktok-taslak.yml)
    env = dict(os.environ, YT_ATLA="1", KAPAK_SEO="0", KISA_KAPAK=kap, SABIT_YAYIN=z.isoformat(), KAYIT_EK=json.dumps(ek, ensure_ascii=False))
    subprocess.run([sys.executable, "yt_kuyruk.py", "ekle", "ilturnuva", v, y["baslik"], y["aciklama"], ",".join(y["etiketler"]), "", "", "24"], check=True, env=env, cwd=KOK); print("sırada:", ad, z.isoformat())


if __name__ == "__main__": {"sor": sor, "ekle": ekle}[sys.argv[1]]()
