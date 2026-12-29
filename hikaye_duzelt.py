"""Yedek biçimdeki (kart) Drama Bite videosunu düzeltilmiş metinle yeniden üretir (29 Ara 2026).
İstek şifreli dosyada: rapor/hikaye_duzelt.json → {"ad", "duygu", "soru", "slaytlar"}. Telegram'a bir şey göndermez, yayına koymaz;
video şifreli olarak "kuyruk" sürümüne konur. Claude bakar, sonra surumden_ekle.py ile sıraya girer."""
import json
import os
import subprocess
import sys

os.environ.setdefault("GEMINI_API_KEY", "yok")
os.environ.setdefault("TELEGRAM_TOKEN", "yok")
import hikaye_atolyesi as h

x = h.yildiz_temizle(json.load(open("rapor/hikaye_duzelt.json", encoding="utf-8")))
s, n = x["slaytlar"], len(x["slaytlar"])
resim = [h.slayt_ciz(y, "gizem" if i == 0 else x["duygu"], no=i + 1, toplam=n) for i, y in enumerate(s)]
resim.append(h.kapanis_ciz(x["soru"], "tek"))
ses = h.ses_uret(s)
if not ses:
    sys.exit("anlatım üretilemedi")
h.video_yap(resim, h.sureleri_hesapla(s, ses), ses, x["duygu"], x["ad"])
subprocess.run([sys.executable, "kasa.py", "gh", "release", "upload", "kuyruk", x["ad"], "--clobber", "-R",
                os.environ["GITHUB_REPOSITORY"]], check=True)
