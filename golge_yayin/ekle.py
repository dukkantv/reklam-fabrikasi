# Levent'in onayıyla (16 Ara 2026) Gölge Dedektif 'Tünel' videosunu Kasa Kurgu kuyruğuna bir kez ekler.
import glob, json, os, subprocess, sys, time
sys.path.insert(0, os.getcwd())
os.environ["KAPAK_SEO"] = "0"
import kasa, yt_kuyruk as q
SON = "\n\nBu hikâye kurgudur. 🕵️ "
ET = "katil kim,katil kim bulmaca,dedektif,dedektif bulmaca,gizem,vaka,zeka sorusu,bilmece,dikkat testi,cinayet bulmacası,polisiye,animasyon"
V = [("tunel", "2026-12-22T17:30:00+03:00", "Tünelde 10 Saniye: Herkes Yerinde Ama Biri Ölü 🚂 Katil Kim? #shorts",
      "Tren tünele girdi, 10 saniye karanlık. Çıktığında herkes yerindeydi ama Nuri Bey ölmüştü. Kanıt ekranda!" + SON + "Sen fark ettin mi? Yoruma yaz 👇\n\n#katilkim #dedektif #gizem #shorts")]
var = {json.load(open(f, encoding="utf-8")).get("baslik") for f in glob.glob("kuyruk/*.json") + glob.glob("kuyruk/arsiv/*.json")}
for ad, saat, baslik, acik in V:
    if baslik in var: print("zaten var:", baslik); continue
    for u in ("mp4", "jpg"): open(f"/tmp/{ad}.{u}", "wb").write(kasa.coz_bayt(open(f"dal/golge_yayin/{ad}.{u}.enc", "rb").read()))
    os.environ["SABIT_YAYIN"] = saat
    once = set(glob.glob("kuyruk/*.json"))
    q.ekle("kasakurgu", f"/tmp/{ad}.mp4", baslik, acik, ET)
    y, = set(glob.glob("kuyruk/*.json")) - once
    k = json.load(open(y, encoding="utf-8")); kp = k["id"] + "-kapak.jpg"
    subprocess.run(["cp", f"/tmp/{ad}.jpg", "/tmp/" + kp], check=True)
    q.gh("release", "upload", "kuyruk", "/tmp/" + kp, "--clobber")
    k.update(kapak=kp, kisa_kapak=True, seri="golge", incelendi="2026-12-16 sorunsuz (Levent onayladı)"); q.kaydet(k)
    print(k["id"], k["durum"], k["sabit_yayin"], k["baslik"]); time.sleep(2)
