"""YouTube kanalı için kalıcı izin alır (bir kere çalıştırılır).

Akış: Telegram'a bir kod gelir → telefonda google.com/device açılır → kod girilir
→ ilgili kanalın Google hesabı seçilir → "İzin ver". İzin anahtarı şifrelenip
tokens/<kanal>.enc olarak depoya kaydedilir (şifre: YT_CLIENT_SECRET).
"""
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

KANAL = os.environ["KANAL"]
import re
# Kopyalarken boşluk/etiket gelmiş olabilir: sadece asıl değeri al
CID = (re.search(r"[\w-]+\.apps\.googleusercontent\.com", os.environ["YT_CLIENT_ID"]) or re.search(r"\S+", os.environ["YT_CLIENT_ID"])).group(0)
CSEC = (re.search(r"GOCSPX-[\w-]+", os.environ["YT_CLIENT_SECRET"]) or re.search(r"\S+", os.environ["YT_CLIENT_SECRET"])).group(0)
os.environ["YT_CLIENT_SECRET"] = CSEC
print(f"Kontrol: client id sonu {CID[-27:]}, secret uzunluğu {len(CSEC)}, GOCSPX ile başlıyor: {CSEC.startswith('GOCSPX-')}")
TG_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TG_CHAT = os.environ["TELEGRAM_CHAT_ID"]
SCOPE = "https://www.googleapis.com/auth/youtube"
HESAP = {"ilturnuva": "dukkan.tvstudio@gmail.com hesabı → kanal listesinden 81 İl Turnuvası'nı seç",
         "gizlitarih": "Gizli Tarih kanalını açtığın hesap (kanal listesinden Gizli Tarih'i seç)",
         "dukkantv": "dukkan.tvstudio@gmail.com",
         "kasakurgu": "dukkan.tvstudio@gmail.com hesabı → kanal listesinden Kasa Kurgu | Dedektif Gölge'yi seç",
         "dramabite": "dramabitetr@gmail.com"}


def post(url, veri):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(veri).encode())
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b"{}")


def telegram(metin):
    post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
         {"chat_id": TG_CHAT, "text": metin, "disable_web_page_preview": "true"})


# 24 Ara 2026: YORUM=true → yorum yazma izni (youtube.force-ssl) de istenir. O gün denendi: Google cihaz akışında bu kapsamı
# "invalid_scope" ile reddediyor, include_granted_scopes da işe yaramıyor. Kural değişirse YALNIZ_DENE ile yeniden bakılır.
YORUM = os.environ.get("YORUM") == "true"
YORUM_KAPSAM = "https://www.googleapis.com/auth/youtube.force-ssl"
istekler = [{"scope": SCOPE}]
if YORUM:
    istekler = [{"scope": f"{SCOPE} {YORUM_KAPSAM} https://www.googleapis.com/auth/yt-analytics.readonly"},
                {"scope": f"{SCOPE} {YORUM_KAPSAM}"}, {"scope": YORUM_KAPSAM},
                {"scope": SCOPE, "include_granted_scopes": "true"}]
for deneme in istekler:
    kod = post("https://oauth2.googleapis.com/device/code", {"client_id": CID, **deneme})
    if "user_code" in kod:
        print("Google bu kapsamı kabul etti:", deneme, flush=True)
        break
    print("Kabul edilmedi:", deneme["scope"], "→", kod.get("error"), kod.get("error_description"), flush=True)
if os.environ.get("YALNIZ_DENE") == "true":
    sys.exit(0)
if "user_code" not in kod:
    telegram(f"❌ YouTube izin kodu alınamadı: {kod}")
    sys.exit(f"device/code hatası: {kod}")

# 24 Ara 2026: SESSIZ=1 → izni Claude, Levent'in onayıyla bilgisayardaki tarayıcıda tamamlıyor. Eşleştirme kodu Telegram'a
# ve herkese açık günlüğe yazılmaz; kasayla şifrelenip depoya konur, iş bitince silinir.
SESSIZ = os.environ.get("SESSIZ") == "true"
if SESSIZ:
    json.dump({"kod": kod["user_code"], "adres": kod["verification_url"], "kanal": KANAL,
               "bitis": time.time() + int(kod["expires_in"])}, open("rapor/izin_kodu.json", "w", encoding="utf-8"))
    subprocess.run('git config user.name "Dükkan TV Bot" && git config user.email "dukkan.tvstudio@gmail.com" && '
                   'python3 kasa.py kapat >/dev/null && git add rapor/izin_kodu.json.enc && git commit -qm "İzin adımı" && '
                   'git pull --rebase -q && git push -q', shell=True, check=True)
    print("Eşleştirme kodu şifreli olarak bırakıldı; onay bekleniyor.", flush=True)
else:
    print("Onay kodu Telegram'a gönderildi.", flush=True)
if not SESSIZ: telegram(
    f"📺 YouTube izni — {KANAL}\n\n"
    f"1) Telefonda şu adresi aç: {kod['verification_url']}\n"
    f"2) Bu kodu yaz: {kod['user_code']}\n"
    f"3) Hesap olarak {HESAP.get(KANAL, '')} seç\n"
    f"4) Uyarı çıkarsa 'Gelişmiş → Dukkan TV Yayin'e git' de, sonra 'İzin ver'.\n\n"
    f"Kodun süresi {int(kod['expires_in']) // 60} dakika.")

bitis = time.time() + int(kod["expires_in"])
aralik = int(kod.get("interval", 5))
token = None
while time.time() < bitis:
    time.sleep(aralik)
    t = post("https://oauth2.googleapis.com/token", {
        "client_id": CID, "client_secret": CSEC, "device_code": kod["device_code"],
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code"})
    if "refresh_token" in t:
        token = t
        break
    if t.get("error") == "slow_down":
        aralik += 5
    elif t.get("error") not in ("authorization_pending",):
        telegram(f"❌ İzin verilmedi ya da hata oldu: {t.get('error')}")
        sys.exit(f"token hatası: {t}")

if not token:
    telegram("⌛ Kodun süresi doldu. 'YouTube İzin' işini tekrar çalıştır.")
    sys.exit("süre doldu")

print("Verilen kapsamlar:", token.get("scope"), flush=True)
if YORUM and YORUM_KAPSAM not in (token.get("scope") or ""):
    print("Yorum izni gelmedi; eldeki izin değiştirilmedi.")      # eski anahtar olduğu gibi kalır
    sys.exit(0)

istek = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true",
                               headers={"Authorization": f"Bearer {token['access_token']}"})
with urllib.request.urlopen(istek, timeout=60) as r:
    kanallar = json.load(r).get("items", [])
if not kanallar:
    telegram("⚠️ İzin verildi ama bu Google hesabında YouTube kanalı bulunamadı. Doğru hesabı seçtiğinden emin ol.")
    sys.exit("kanal yok")

# Yanlış kanal seçilirse izin kaydedilmez (kayıtta kanal kimliği varsa onunla karşılaştırılır)
onceki = {}
if os.path.exists(f"tokens/{KANAL}.json"):
    onceki = json.load(open(f"tokens/{KANAL}.json", encoding="utf-8"))
if onceki.get("kanal_id") and kanallar[0]["id"] != onceki["kanal_id"]:
    telegram(f"⚠️ {onceki.get('ad', KANAL)} için yanlış kanal seçildi ({kanallar[0]['snippet']['title']}). İzin kaydedilmedi.")
    sys.exit("yanlış kanal: " + kanallar[0]["snippet"]["title"])

os.makedirs("tokens", exist_ok=True)
subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-pass", "env:YT_CLIENT_SECRET",
                "-out", f"tokens/{KANAL}.enc"], input=token["refresh_token"].encode(), check=True)
k = kanallar[0]
json.dump({**{x: y for x, y in onceki.items() if x != "istemci"}, "kanal": KANAL, "kanal_id": k["id"],
           "ad": onceki.get("ad") or k["snippet"]["title"], **({"yorum_izni": True} if YORUM else {})},
          open(f"tokens/{KANAL}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
telegram(f"✅ {k['snippet']['title']} kanalı bağlandı! "
         f"({k['statistics'].get('subscriberCount', '?')} abone). Artık bilgisayar kapalıyken de çalışabilirim.")
print("Bağlandı:", k["snippet"]["title"])
