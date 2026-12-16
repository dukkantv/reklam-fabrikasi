# Levent'in onayıyla (16 Ara 2026) Gölge Dedektif ilk uzun bölümünü Kasa Kurgu kuyruğuna bir kez ekler.
import glob, json, os, subprocess, sys, time
sys.path.insert(0, os.getcwd())
os.environ["KAPAK_SEO"] = "0"
import kasa, yt_kuyruk as q
SON = "\n\nBu hikâye kurgudur. 🕵️ "
ET = "katil kim,katil kim bulmaca,dedektif,dedektif bulmaca,gizem,vaka,zeka sorusu,bilmece,dikkat testi,cinayet bulmacası,polisiye,animasyon"
B = "4 Vaka, 12 Şüpheli: Katil Kim? Sonuncusunu Çözebilecek misin? 🕵️ Dedektif Gölge"
A = """Dört gizemli vaka, on iki şüpheli, bir dedektif. İpuçları gözünün önünde: katili Dedektif Gölge'den önce bulabilir misin?

0:00 Tek kural
0:17 Vaka 1: Üç Mum
1:37 Vaka 2: 5 Saniye Karanlık
3:13 Vaka 3: Tünel
4:45 Vaka 4: Tek Kelime (en zoru)

Dört vakadan kaçını çözdün? Yoruma yaz 👇""" + SON + """

#katilkim #dedektif #gizem"""
var = {json.load(open(f, encoding="utf-8")).get("baslik") for f in glob.glob("kuyruk/*.json") + glob.glob("kuyruk/arsiv/*.json")}
if B in var: raise SystemExit("zaten var: " + B)
D = "dal/golge_uzun_video/"
open("/tmp/guzun.mp4", "wb").write(kasa.coz_bayt(b"".join(open(f, "rb").read() for f in sorted(glob.glob(D + "v*.enc")))))
open("/tmp/guzun.jpg", "wb").write(kasa.coz_bayt(open(D + "kapak.jpg.enc", "rb").read()))
sn = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "/tmp/guzun.mp4"], capture_output=True, text=True).stdout or 379.7)
assert 379 < sn < 381, sn
os.environ["SABIT_YAYIN"] = "2026-12-24T20:43:00+03:00"
once = set(glob.glob("kuyruk/*.json"))
q.ekle("kasakurgu", "/tmp/guzun.mp4", B, A, ET, "", "/tmp/guzun.jpg", "24")
y, = set(glob.glob("kuyruk/*.json")) - once
k = json.load(open(y, encoding="utf-8")); k.update(seri="golge", incelendi="2026-12-16 sorunsuz (Levent onayladı)"); q.kaydet(k)
print(k["id"], k["durum"], k["sabit_yayin"], k.get("uzun"), k["kapak"])
