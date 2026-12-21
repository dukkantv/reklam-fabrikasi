# İngilizce tester çağrı videosunu Ring Out Race kuyruğuna bir kez ekler (kendi kapağı ve başlığıyla).
import glob, json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
os.environ["KAPAK_SEO"] = "0"; os.environ["SABIT_YAYIN"] = "2026-12-21T20:53:00+03:00"
import kasa, yt_kuyruk as q
B = "Play Our New Android Games FIRST – Testers Wanted 🎮 #shorts"
for f in glob.glob("kuyruk/*.json") + glob.glob("kuyruk/arsiv/*.json"):
    if json.load(open(f, encoding="utf-8")).get("baslik") == B: sys.exit("zaten kuyrukta: " + f)
for a, h in (("video", "/tmp/tester_en.mp4"), ("kapak", "/tmp/tester_en_kapak.jpg")):
    open(h, "wb").write(kasa.coz_bayt(open(f"dal/tester_en_yayin/{a}.enc", "rb").read()))
once = set(glob.glob("kuyruk/*.json"))
q.ekle("ringout", "/tmp/tester_en.mp4", B,
       "Want to play our new Android games before anyone else, for free? 🎮\n\n"
       "1️⃣ Email dukkan.tvstudio@gmail.com from the Gmail account you use on Google Play. Subject: \"I want to test\"\n"
       "2️⃣ We'll reply with your links. Tap them in order: join the group, then press \"Become a tester\".\n"
       "3️⃣ Download the game from Google Play. Keep it for 14 days and play now and then 🙏\n\n"
       "Games in testing: Koi Escape, Spice Bazaar, Word Mosaic. Open to any country, Android only.\n"
       "We only use your email address for testing and never share it. No payment, no rewards; we're just making the games better together.\n\n"
       "#androidgames #betatesting #indiegame #shorts",
       "android games,beta tester,google play tester,closed testing,become a tester,new android games,indie game,free android games,early access games,mobile game testing,puzzle games,game testers wanted",
       kategori="20")
y, = set(glob.glob("kuyruk/*.json")) - once
k = json.load(open(y, encoding="utf-8")); ad = k["id"] + "-kapak.jpg"
subprocess.run(["cp", "/tmp/tester_en_kapak.jpg", "/tmp/" + ad], check=True)
q.gh("release", "upload", "kuyruk", "/tmp/" + ad, "--clobber")
k.update(kapak=ad, kisa_kapak=True, seri="tester", incelendi="2026-12-21 sorunsuz (48 sn, Levent yayınlanmasını istedi)"); q.kaydet(k)
print(k["id"], k["durum"], k["sabit_yayin"])
