# Joje denemesini Kanal Deneyi kuyruğuna bir kez ekler (kendi kapağı ve başlığıyla).
import glob, json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
os.environ["KAPAK_SEO"] = "0"; os.environ["SABIT_YAYIN"] = "2026-12-17T18:13:00+03:00"
import kasa, yt_kuyruk as q
B = "1.000 İzlenme GERÇEK mi? YouTube Bunu Söylemiyor 👀 #shorts"
for f in glob.glob("kuyruk/*.json") + glob.glob("kuyruk/arsiv/*.json"):
    if json.load(open(f, encoding="utf-8")).get("baslik") == B: sys.exit("zaten kuyrukta: " + f)
for a, h in (("video", "/tmp/joje.mp4"), ("kapak", "/tmp/joje_kapak.jpg")):
    open(h, "wb").write(kasa.coz_bayt(open(f"dal/joje_yayin/{a}.enc", "rb").read()))
once = set(glob.glob("kuyruk/*.json"))
q.ekle("dukkantv", "/tmp/joje.mp4", B,
       "YouTube, Shorts'ta video oynamaya başladığı an bunu izlenme sayıyor. Asıl bakman gereken sayı: izlemeye devam edenler.\n\n"
       "📍 YouTube Studio → Analytics → İçerik → Shorts\n\nSeninki yüzde kaç? Yoruma yaz 👇\n\n#youtube #shorts #kanalbüyütme",
       "youtube shorts izlenme,shorts izlenme artırma,youtube izlenme nasıl sayılır,izlemeye devam edenler,youtube studio,youtube analytics,kanal büyütme,shorts neden izlenmiyor,youtube kanalı büyütme,shorts taktikleri")
y, = set(glob.glob("kuyruk/*.json")) - once
k = json.load(open(y, encoding="utf-8")); ad = k["id"] + "-kapak.jpg"
subprocess.run(["cp", "/tmp/joje_kapak.jpg", "/tmp/" + ad], check=True)
q.gh("release", "upload", "kuyruk", "/tmp/" + ad, "--clobber")
k.update(kapak=ad, kisa_kapak=True, seri="joje", incelendi="2026-12-16 sorunsuz (32 sn, Levent beğendi)"); q.kaydet(k)
print(k["id"], k["durum"], k["sabit_yayin"])
