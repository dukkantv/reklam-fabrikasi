# Tester çağrı videosunu Kanal Deneyi kuyruğuna bir kez ekler (kendi kapağı ve başlığıyla).
import glob, json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
os.environ["KAPAK_SEO"] = "0"; os.environ["SABIT_YAYIN"] = "2026-12-19T18:13:00+03:00"
import kasa, yt_kuyruk as q
B = "Yeni Oyunlarımızı İLK SEN Dene! Tester Arıyoruz 🎮 #shorts"
for f in glob.glob("kuyruk/*.json") + glob.glob("kuyruk/arsiv/*.json"):
    if json.load(open(f, encoding="utf-8")).get("baslik") == B: sys.exit("zaten kuyrukta: " + f)
for a, h in (("video", "/tmp/tester.mp4"), ("kapak", "/tmp/tester_kapak.jpg")):
    open(h, "wb").write(kasa.coz_bayt(open(f"dal/tester_yayin/{a}.enc", "rb").read()))
once = set(glob.glob("kuyruk/*.json"))
q.ekle("dukkantv", "/tmp/tester.mp4", B,
       "Yeni oyunlarımızı Google Play'de herkesten önce, ücretsiz denemek ister misin? 🎮\n\n"
       "1️⃣ Telefonunda Play Store'da açık olan Gmail hesabından dukkan.tvstudio@gmail.com adresine mail at. Konu: \"Tester olmak istiyorum\"\n"
       "2️⃣ Sana gelen maildeki linklere sırayla dokun ve \"Test kullanıcısı olun\" düğmesine bas.\n"
       "3️⃣ Oyunu Play Store'dan indir. 14 gün silme, ara sıra aç 🙏\n\n"
       "Mail adresin sadece test için kullanılır, kimseyle paylaşılmaz. Ücret yok, ödül yok; sadece oyunu birlikte geliştiriyoruz.\n\n"
       "#tester #googleplay #androidoyun #shorts",
       "google play tester,kapalı test,android oyun test,tester ol,yeni android oyunlar,google play kapalı test,test kullanıcısı olun,ücretsiz oyun,mobil oyun,erken erişim")
y, = set(glob.glob("kuyruk/*.json")) - once
k = json.load(open(y, encoding="utf-8")); ad = k["id"] + "-kapak.jpg"
subprocess.run(["cp", "/tmp/tester_kapak.jpg", "/tmp/" + ad], check=True)
q.gh("release", "upload", "kuyruk", "/tmp/" + ad, "--clobber")
k.update(kapak=ad, kisa_kapak=True, seri="tester", incelendi="2026-12-19 sorunsuz (44 sn, Levent 'yayınla' dedi)"); q.kaydet(k)
print(k["id"], k["durum"], k["sabit_yayin"])
