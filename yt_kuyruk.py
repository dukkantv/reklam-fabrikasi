"""YouTube yayın kuyruğu: ekle → Telegram'da onay → otomatik yükleme (19:00'da yayında).

Kullanım:
  python3 yt_kuyruk.py ekle <kanal> <video.mp4> "<başlık>" "<açıklama>" "<etiket1,etiket2>"
  python3 yt_kuyruk.py kontrol      # onayları okur, onaylananları YouTube'a yükler

Kurallar:
- Dükkan TV: Levent onay vermeden HİÇBİR video yayınlanmaz. İptal ya da 3 gün cevapsız kalırsa silinir.
- Dükkan TV, Drama Bite, Kasa Kurgu, Gizli Tarih (YAYIN_KANALLARI): onay beklemeden sıraya girer; "Durdur" ile yüklenmeden önce iptal edilebilir.
- Onaylanan video YouTube'a "planlı" yüklenir: saat 18:30'dan önce onaylanırsa aynı gün 19:00,
  sonra onaylanırsa ertesi gün 19:00 (Türkiye saati) yayına girer.
- Günlük stok ("gunluk": kısa mizah serisi): onaylanan videolar hemen değil, HER GÜN BİR TANE sırayla
  yüklenir (en eskisi önce). Onay için 14 gün beklenir.
- Telegram güncellemeleri ONAYLANMAZ (offset kullanılmaz), böylece aynı botu kullanan
  'Bölüm Üret' işinin klip kuyruğu bozulmaz.
"""
import datetime as dt
import glob
import hashlib
import json
import re
import os
import subprocess
import sys

from yt_ortak import KOK, bilgi, erisim_anahtari, istek, kanal_bilgi, telegram
import kasa
import ig_ortak
import tg_dikey
from ig_ortak import fb_bekliyor_mu, fb_reels_yukle, ig_hesap, reels_yukle, reels_yukle_fb_kaynak, reels_yukle_url
from tt_ortak import taslak_yukle, tt_hesap


def deneme_reels_mi(kayit):
    """Deneme Reels (yalnızca takip etmeyenlere önce gösterim) uygulanacak videolar.
    16 Kasım 2026 denemesi: Kasa Kurgu'nun Katil Kim serisi."""
    # 18 Kasım 2026: Meta uygulamaya bu izni vermiyor (kod 10, alt kod 2207081: "Application does not have
    # permission"). İzin açılana kadar kapalı; videolar normal Reels olarak paylaşılır.
    return False and (kayit.get("kanal") == "kasakurgu" and "Katil Kim" in kayit.get("baslik", "")
            and not kayit.get("ig_deneme"))


def ig_paylasildi_mesaji(ad, kayit, link):
    ek = " (Deneme Reels: önce takip etmeyenlere gösteriliyor, tutarsa Instagram herkese açar)" if kayit.get("ig_deneme_reels") else ""
    return f"📸 {ad}: \"{kayit['baslik']}\" Instagram'da Reels olarak paylaşıldı{ek}.\n{link}"


def meta_bildir(kayit, ad, zaman):
    """1 Ara 2026 (Levent): video sisteme yüklenince Instagram/Facebook yayın saatini sade bildir."""
    yerler = [y for y, var in (("Instagram", ig_hesap_var(kayit["kanal"])),
                               ("Facebook", fb_bekliyor(kayit))) if var]
    if not yerler:
        return
    ikon = {"Instagram": "📸", "Facebook": "📘"}
    baslik = " + ".join(f"{ikon[y]} {y.upper()}" for y in yerler)
    no, renk, isim, _ = kanal_rozet(kayit.get("kanal"), ad)
    bilgi(f"{baslik}\n{renk} {no} · {isim} → yayın: {zaman:%d.%m %H:%M}\n🎬 {kayit['baslik']}")


# 11 Ara 2026 (Levent: "videoları Telegram'a gönder, TikTok'ta ben yayınlayayım; video, altında kapak, altında
# başlık-açıklama-etiket olsun, kafam karışmaz"): TikTok'a otomatik taslak gönderimi kapatıldı (aynı video iki yoldan
# gelip iki kez paylaşılmasın). Yeniden açmak için iş akışında TT_TASLAK=1.
TT_TASLAK = os.environ.get("TT_TASLAK", "0") == "1"
TG_PAKET_BASLANGIC = "2026-12-11T22:00"   # bu andan sonra sıraya giren her video için Telegram paketi
TG_TUR_SINIRI = 4                         # bir çalışmada en fazla bu kadar paket (iş 30 dk'yı aşmasın)


def yerine_yenisi_var(kayit):
    """25 Ara 2026: videonun düzeltilmiş kopyası hazırsa eskisi hiçbir yerde paylaşılmaz (Kafes'in iki eski kopyası Facebook'a da gitmişti)."""
    return bool(kayit.get("yerine_gecti") or kayit.get("yerine_gecen"))


def tt_bekliyor(kayit):
    """Bu kanal için TikTok bağlıysa ve video henüz gönderilmediyse True."""
    if not TT_TASLAK or yerine_yenisi_var(kayit):
        return False
    if kayit.get("tt") in ("taslak", "hata") or kayit.get("uzun"):
        return False
    try:
        return tt_hesap(kayit["kanal"]) is not None
    except Exception:
        return False


# 24 Ara 2026 (Levent: "bana yap dediğin işleri sen yap"): Kanal Deneyi kısalarını TikTok'a Claude, Levent'in bilgisayarındaki
# Chrome'dan planlayarak yükler; kayda "tt_web": "<plan zamanı>" yazar. O zaman Telegram'a paket gitmez (iki kez paylaşılmasın),
# yalnız "ben yükledim" notu gider. Bilgisayar kapalıysa yayına 2 saat kala paket yine Levent'e düşer: video boşta kalmaz.
# 24 Ara 2026 (aynı gün): İller Savaşı, Drama Bite ve Gizli Tarih Dosyası Buffer'a bağlandı; bu üçünün kısalarını da Claude
# planlar (tt_buffer.py). Kayda yine "tt_web" yazılır, "tt_buffer" gönderi numarasıdır. "tt_atla": TikTok'a hiç gitmeyecek video.
TT_WEB_KANALLAR = {"dukkantv", "ilturnuva", "dramabite", "gizlitarih"}
TT_WEB_BEKLE = dt.timedelta(hours=2)
# 27 Ara 2026 (Levent: "kısa veya uzun sen paylaş; Telegram'a sadece benim paylaşacağım videoları gönder"): bu üç kanalın hiçbir
# videosu Telegram'a gitmez, hepsini Claude Buffer ile planlar. Elle istenirse kayda "tg_paket_iste": true yazılır.
BUFFER_KANALLAR = {"ilturnuva", "dramabite", "gizlitarih"}


def buffer_bekliyor(kayit):
    """Buffer'a planlanmamış video: dosyası silinmesin, kaydı arşive gitmesin."""
    return (kayit.get("kanal") in BUFFER_KANALLAR and kayit.get("tg_paket") != "gonderildi" and not yerine_yenisi_var(kayit)
            and not any(kayit.get(a) for a in ("tt_web", "tt_atla", "yt_gizlendi")))


def tt_web_planli(kayit):
    return bool(kayit.get("tt_web")) and not kayit.get("tg_paket_iste")


def tg_bekliyor(kayit):
    if kayit.get("durum") != "yuklendi" or kayit.get("tg_paket") in ("gonderildi", "hata", "web"):
        return False
    if yerine_yenisi_var(kayit):
        return False
    if kayit.get("tg_paket_iste"):
        return True
    if tt_web_planli(kayit) or kayit.get("tt_taslak") or kayit.get("tt_atla"):
        return False
    if "YouTube veya Instagram yorumuna yaz" in (kayit.get("aciklama") or ""):
        return False      # Lezzet Savaşı oylaması: oylar TikTok'ta sayılmıyor, izleyici yanıltılmasın
    if kayit.get("kanal") in BUFFER_KANALLAR:
        return False
    if kayit.get("tg_gunu"):      # günler öncesinden hazırlanan seri: paket yayın gününde gelsin, telefonda karışmasın
        try:
            if dt.datetime.fromisoformat(kayit["yayin"]) - dt.datetime.now(dt.timezone.utc) > dt.timedelta(hours=11):
                return False
        except Exception:
            pass
    if kayit.get("kanal") in TT_WEB_KANALLAR and not kayit.get("uzun"):
        try:
            if dt.datetime.fromisoformat(kayit["yayin"]) - dt.datetime.now(dt.timezone.utc) > TT_WEB_BEKLE:
                return False      # önce Claude yüklemeyi dener
        except Exception:
            pass
    return kayit.get("eklendi", "") >= TG_PAKET_BASLANGIC


def tt_taslak_bildir(kayit, ad):
    """Video TikTok uygulamasına taslak olarak bırakıldı: ne yapılacağı + yazı tek başına ayrı mesajda."""
    import html
    no, renk, isim, _ = kanal_rozet(kayit.get("kanal"), ad)
    telegram(f"🎵 <b>TİKTOK</b>\n{renk} {no} · {html.escape(isim)}\n🎬 {html.escape(kayit['baslik'])}\n"
             f"Video TikTok uygulamanda hazır, indirmene gerek yok:\n1) TikTok'ta {html.escape(isim)} hesabına geç\n"
             f"2) Gelen kutusu → gelen bildirime dokun\n3) Alttaki yazıyı yapıştır, Paylaş'a bas", parse_mode="HTML")
    yazi = kayit.get("tiktok") or tt_kisa_aciklama(kayit.get("aciklama") or "", kayit["baslik"])
    telegram(f"<code>{html.escape(yazi)}</code>", parse_mode="HTML")
    kayit.update(tg_paket="taslak", tt_taslak_bildirildi=True)
    kaydet(kayit)


def tt_web_bildir(kayitlar):
    """Claude'un TikTok'a planladığı videolar: hepsi tek mesajda, paket yok."""
    import html
    satir = []
    for k in sorted(kayitlar, key=lambda x: str(x["tt_web"])):
        no, renk, isim, _ = kanal_rozet(k.get("kanal"))
        try:
            saat = f"{dt.datetime.fromisoformat(k['tt_web']).astimezone(TR):%d.%m %H:%M}"
        except Exception:
            saat = str(k["tt_web"])
        satir.append(f"{renk} {no} · {html.escape(isim)} → {saat}\n🎬 {html.escape(k['baslik'].replace('#shorts', '').strip(' |'))}")
    bilgi("TikTok'a Claude yükledi:\n" + "\n".join(satir))
    for k in kayitlar:
        k["tg_paket"] = "web" if k.get("tg_paket") != "gonderildi" else "gonderildi"
        k["tt_web_bildirildi"] = True
        kaydet(k)


def _ffmpeg_hazir():
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        subprocess.run("sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg", shell=True, check=True)


def _sure(yol):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True).stdout or 0)


def _tg_dosya(yontem, alan, yol, dosya_adi=None, **veri):
    import requests
    with open(yol, "rb") as f:
        return requests.post(f"{TG}/{yontem}", data={"chat_id": os.environ.get("TELEGRAM_CHAT_ID"), **veri},
                             files={alan: (dosya_adi or os.path.basename(yol), f)}, timeout=600).json()


def _tg_album(video, video_adi, kapak, caption):
    """Video + kapak tek albüm (tek balon) olarak; yazılar albümün altında. İlk mesajın kimliğini döndürür."""
    import requests
    medya = [{"type": "video", "media": "attach://v", "caption": caption, "parse_mode": "HTML",
              "supports_streaming": True},
             {"type": "photo", "media": "attach://k"}]
    with open(video, "rb") as fv, open(kapak, "rb") as fk:
        c = requests.post(f"{TG}/sendMediaGroup",
                          data={"chat_id": os.environ.get("TELEGRAM_CHAT_ID"), "media": json.dumps(medya)},
                          files={"v": (video_adi, fv), "k": (video_adi.rsplit(".", 1)[0] + "_kapak.jpg", fk)},
                          timeout=900).json()
    if not c.get("ok"):
        raise RuntimeError(str(c)[:200])
    return c["result"][0]["message_id"]


# 12 Ara 2026 (Levent: "videolar çok karışık, bulmakta zorlanıyorum; her kanalın kendine özgü rengi veya numarası
# olsun, galeride de bulamıyorum"): her kanalın sabit numarası + rengi var. Her mesaj ve her dosya adı bununla başlar.
KANAL_ROZET = {
    "dukkantv":    ("1", "🟨", "KANAL DENEYİ",        "KanalDeneyi"),
    "dramabite":   ("2", "🟥", "DRAMA BITE",          "DramaBite"),
    "kasakurgu":   ("3", "🟪", "KASA KURGU",          "KasaKurgu"),
    "gizlitarih":  ("4", "🟫", "GİZLİ TARİH DOSYASI", "GizliTarih"),
    "ilturnuva":   ("5", "🟩", "İLLER SAVAŞI",        "IllerSavasi"),
    "historymaps": ("6", "🟦", "HISTORY MAPS",        "HistoryMaps"),
    "ringout":     ("7", "🟧", "RING OUT RACE",       "RingOutRace"),
}


def kanal_rozet(kanal, ad=""):
    no, renk, isim, dosya = KANAL_ROZET.get(kanal, ("0", "⬜", (ad or kanal).upper(), re.sub(r"\W", "", ad or kanal)))
    return no, renk, isim, dosya


def tg_etiketler(kayit, adet=8):
    ek = "#fyp #foryou" if kayit.get("kanal") in INGILIZCE_KANALLAR else "#fyp #keşfet"
    et = " ".join("#" + re.sub(r"\W", "", e) for e in kayit.get("etiketler", [])[:adet] if e.strip())
    return (et + " " + ek).strip()


def tt_kisa_aciklama(aciklama, baslik=""):
    """YouTube açıklamasından TikTok için 1-2 cümlelik kısa metin: linkler, etiket satırları, başlık tekrarı çıkar."""
    satirlar = []
    for st in aciklama.splitlines():
        st = st.strip()
        if not st or "http" in st or "www." in st or st.startswith("#") or st.strip(" |") == baslik:
            continue
        st = re.sub(r"(?:^|\s)#\S+", "", st).strip()
        if st:
            satirlar.append(st)
    metin = " ".join(satirlar)
    # 24 Ara 2026: "II. Bayezid", "21. gün", "Hz. ..." içindeki nokta cümle sonu sanılıyor, TikTok yazısı "…ve III." diye
    # yarıda kesiliyordu. Bu noktalar bölmeden önce saklanır, sonra geri konur.
    metin = re.sub(r"\b([IVX]+|\d+|Hz|Dr|Prof|vb|vs|yy)\.(?=\s)", "\\1\u2024", metin)
    cumleler = re.findall(r"[^.!?…]+[.!?…]+|[^.!?…]+$", metin)
    kisa = ""
    for c in cumleler:
        if len(kisa) + len(c) > 180 and kisa:
            break
        kisa += c
    kisa = kisa.strip()
    if len(kisa) > 220:      # uzun tek cümle: önce iki noktada, olmazsa kelime sonunda kes
        iki = max(kisa[:200].rfind(":"), kisa[:200].rfind(";"))
        kisa = kisa[:iki] + "." if iki >= 60 else kisa[:200].rsplit(" ", 1)[0].rstrip(",") + "…"
    return kisa.replace("\u2024", ".")


def _gorunen(metin):
    """HTML etiketleri çıkarılmış hâliyle uzunluk (Telegram açıklama sınırı 1024 bunu sayar)."""
    import html
    # Telegram uzunluğu UTF-16 birimiyle sayar (emoji = 2); güvenlik payı için 1000'de kesilir
    return len(html.unescape(re.sub(r"<[^>]+>", "", metin)).encode("utf-16-le")) // 2 + 24


def tg_paket(kayit, ad):
    """TikTok'ta Levent'in elle paylaşması için TEK PAKET (12 Ara 2026):
    üstte video, yanında kapak (tek albüm), altında renkli kanal numarası + saat; TikTok'a yapışacak yazı hemen
    ardından TEK BAŞINA ayrı mesaj olarak gelir (24 Ara 2026).
    25 Ara 2026 (Levent): uzun videolar da dikey; 27 Ara 2026: 15 dakikaya kadar tek video. Her biri dikey video + dikey kapak + kendi yazısı (tg_dikey.py).
    Döndürür: True = bitti, False = süre doldu, kalan bölümler sonraki turda."""
    import time
    basladi = time.time()
    import html
    _ffmpeg_hazir()
    gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
    video = os.path.join("/tmp", kayit["dosya"])
    sure = _sure(video)
    try:
        yayin = dt.datetime.fromisoformat(kayit["yayin"]).astimezone(TR)
        saat = f"{yayin:%d.%m %H:%M}"
    except Exception:
        yayin, saat = dt.datetime.now(TR), "-"
    no, renk, isim, dosya_kok = kanal_rozet(kayit.get("kanal"), ad)
    # Galeride bulmak için dosya adı: "4_GizliTarih_12.12_1827.mp4" (kanal numarasıyla başlar)
    dosya_adi = f"{no}_{dosya_kok}_{yayin:%d.%m_%H%M}.mp4"
    rozet = f"{renk}{renk} <b>{no} · {html.escape(isim)}</b> {renk}{renk}"

    # 1) VİDEO — 27 Ara 2026 (Levent): uzun da TEK video; yalnız 15 dakikayı aşan bölünür. Yatay olan dikeye çevrilir
    parcalar = tg_dikey.bolumler(video, sure)
    n = len(parcalar)
    gen, yuk = tg_dikey.boyut(video)
    ing = kayit.get("kanal") in INGILIZCE_KANALLAR
    aynen = n == 1 and yuk > gen and os.path.getsize(video) <= tg_dikey.SINIR

    # 2) KAPAK — kayıtta kapak varsa o, yoksa videonun %30'undan bir kare
    kapak = None
    if kayit.get("kapak"):
        try:
            gh("release", "download", "kuyruk", "-p", kayit["kapak"], "-D", "/tmp", "--clobber")
            kapak = os.path.join("/tmp", kayit["kapak"])
        except Exception as e:
            print("Kapak indirilemedi:", str(e)[:150])
    if not kapak or not os.path.exists(kapak):
        kapak = video + ".kapak.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{sure * 0.3:.1f}", "-i", video,
                        "-frames:v", "1", "-q:v", "3", kapak], check=True)

    # 3) TİKTOK YAZISI — 12 Ara 2026 (Levent: "TikTok'ta başlık, açıklama, etiket hepsi aynı yere yazılıyor;
    # uzun ve ayrı olmasına gerek yok"): başlık + 1-2 cümlelik kısa açıklama + 5 etiket TEK metin, tek dokunuşla kopyalanır.
    baslik = kayit["baslik"].replace("#shorts", "").replace("#Shorts", "").strip(" |")
    kisa = tt_kisa_aciklama(kayit.get("aciklama") or "", baslik)
    etiket = tg_etiketler(kayit, adet=5)
    def tiktok_metni(b):
        return "\n\n".join(x for x in (b, kisa, etiket) if x)
    # 24 Ara 2026: 12 TikTok videosuna "Paylaşma saati", "TikTok yazısı (dokun, kopyalanır)" gibi iç notlar da yapışmıştı;
    # çünkü video altındaki yazı bütünüyle kopyalanıyordu. Artık not videonun altında, TikTok yazısı TEK BAŞINA ayrı mesajda.
    uyari = "\n⚠️ " + html.escape(kayit["tg_not"]) if kayit.get("tg_not") else ""
    if kayit.get("kanal") in TT_WEB_KANALLAR and not kayit.get("uzun"):
        uyari += "\n⚠️ Bunu Claude TikTok'a yükleyemedi, sen paylaş"
    for i, (bas, uzunluk) in enumerate(parcalar):
        if i < kayit.get("tg_parca", 0):
            continue
        if i and time.time() - basladi > 9 * 60:      # iş 30 dk sınırını aşmasın
            return False
        bolum_adi = "" if n == 1 else f"{'PART' if ing else 'BÖLÜM'} {i + 1}/{n}"
        parca, parca_kapak, ad_i = video, kapak, dosya_adi
        if not aynen:
            parca = tg_dikey.video_parcasi(video, bas, uzunluk, f"{video}.b{i + 1}.mp4", baslik, bolum_adi)
        if n > 1:
            ad_i = dosya_adi.replace(".mp4", f"_bolum{i + 1}.mp4")
        if not aynen or tg_dikey.boyut(kapak)[0] >= tg_dikey.boyut(kapak)[1]:
            parca_kapak = tg_dikey.kapak_dikey(kapak, f"{video}.k{i + 1}.jpg", bolum_adi)
        yazi = (f"{rozet}" + (f"\n🎬 <b>{bolum_adi}</b>" if bolum_adi else "")
                + f"\n🕘 Paylaşma saati: {saat}\n👇 TikTok yazısı alttaki mesajda{uyari}")
        try:
            ilk_id = _tg_album(parca, ad_i, parca_kapak, yazi)
        except Exception as e:   # albüm olmazsa: önce video, hemen altında kapak + not
            print("Albüm gönderilemedi, tek tek gönderiliyor:", str(e)[:200])
            c = _tg_dosya("sendVideo", "video", parca, dosya_adi=ad_i,
                          caption=f"{renk}{renk} {no} · {isim} — VİDEO {bolum_adi}".strip(), supports_streaming="true")
            if not c.get("ok"):
                raise RuntimeError(f"video gönderilemedi {bolum_adi}: {str(c)[:200]}")
            c = _tg_dosya("sendPhoto", "photo", parca_kapak, caption=yazi, parse_mode="HTML")
            if not c.get("ok"):
                raise RuntimeError(f"kapak gönderilemedi {bolum_adi}: {str(c)[:200]}")
            ilk_id = c["result"]["message_id"]
        # yalnız TikTok'a yapışacak metin: dokununca kopyalanır, içinde başka hiçbir şey yok
        if n > 1:
            metin = tiktok_metni(f"{baslik} – {'Part' if ing else 'Bölüm'} {i + 1}/{n}")
        else:
            metin = kayit.get("tiktok") or tiktok_metni(baslik)
        telegram(f"<code>{html.escape(metin)[:3900]}</code>", parse_mode="HTML", reply_to_message_id=ilk_id)
        if n > 1:
            kayit["tg_parca"] = i + 1
            kaydet(kayit)
        for y in (parca, parca_kapak):
            if y not in (video, kapak) and os.path.exists(y):
                os.remove(y)
    kayit["tg_paket"] = "gonderildi"
    kaydet(kayit)
    for y in (video, video + ".kapak.jpg"):
        if os.path.exists(y):
            os.remove(y)
    return True


def tg_paketler():
    """Yayına alınmış (YouTube'a planlı yüklenmiş ya da YouTube'a gitmeyen) videoların TikTok paketlerini gönderir.
    En eski önce; bir çalışmada en fazla TG_TUR_SINIRI paket."""
    kayitlar, web = [], []
    for p in sorted(glob.glob(os.path.join(KUYRUK, "*.json"))):
        try:
            k = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(k, dict) and "kanal" in k and tt_web_planli(k) and not k.get("tt_web_bildirildi"):
            web.append(k)
            continue
        if isinstance(k, dict) and k.get("tt_taslak") and k.get("durum") == "yuklendi" and not k.get("tt_taslak_bildirildi"):
            try:
                tt_taslak_bildir(k, kanal_bilgi(k["kanal"])["ad"])
            except Exception as e:
                print("TikTok taslak notu gönderilemedi:", str(e)[:150])
        if isinstance(k, dict) and "kanal" in k and tg_bekliyor(k):
            kayitlar.append(k)
    if web:
        try:
            tt_web_bildir(web)
        except Exception as e:
            print("TikTok notu gönderilemedi:", str(e)[:150])
    import time
    bas = time.time()
    kayitlar.sort(key=lambda k: not k.get("tg_parca"))      # yarım kalan uzun video önce tamamlansın
    for k in kayitlar[:TG_TUR_SINIRI]:
        if time.time() - bas > 8 * 60:   # uzun videolar bölünürken iş 30 dk sınırını aşmasın; kalanlar sonraki tura
            print("Telegram paketleri: süre doldu, kalanlar sonraki çalışmada")
            break
        try:
            if tg_paket(k, kanal_bilgi(k["kanal"])["ad"]) is False:
                print("Telegram paketi: kalan bölümler sonraki turda:", k["id"])
                break      # araya başka video girmesin
            print("Telegram paketi gönderildi:", k["id"])
        except Exception as e:
            print(f"Telegram paketi hatası ({k['id']}):", str(e)[:300])
            k["tg_deneme"] = k.get("tg_deneme", 0) + 1
            if k["tg_deneme"] >= 3:
                k["tg_paket"] = "hata"
                telegram(f"⚠️ {k['id']}: TikTok paketi 3 kez gönderilemedi: {str(e)[:200]}")
            kaydet(k)


def tt_gonder(kayit, ad):
    """Videoyu TikTok'a taslak gönderir; Telegram'a önerilen paylaşma saatiyle haber verir."""
    try:
        gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
        pid = taslak_yukle(kayit["kanal"], os.path.join("/tmp", kayit["dosya"]))
        kayit.update(tt="taslak", tt_id=pid)
        kaydet(kayit)
        try:
            saat = f"{dt.datetime.fromisoformat(kayit['yayin']).astimezone(TR):%d.%m %H:%M}"
        except Exception:
            saat = "-"
        import html
        # 1 Ara 2026 (Levent): TikTok'u kendisi paylaşıyor; açıklama TikTok başlığı altında, aynı mesajda
        telegram(f"🎵 <b>TİKTOK</b> (sen paylaşacaksın)\n"
                 f"<b>{html.escape(ad)}</b> → önerilen saat: {saat}\n"
                 f"🎬 {html.escape(kayit['baslik'])}\n\n"
                 f"Açıklama (dokun, kopyalanır):\n<code>{html.escape(tt_aciklama(kayit))}</code>",
                 parse_mode="HTML")
    except Exception as e:
        print(f"TikTok hatası ({kayit['id']}):", str(e)[:400])
        if "pending" in str(e).lower():
            # TikTok aynı hesapta paylaşılmamış taslak sayısını sınırlıyor; hata sayılmaz, sonraki turda tekrar denenir
            print("TikTok: bekleyen taslak sınırı, sonraki turda denenecek")
            return
        kayit["tt_deneme"] = kayit.get("tt_deneme", 0) + 1
        if kayit["tt_deneme"] >= 3:
            kayit["tt"] = "hata"
            telegram(f"⚠️ {ad}: TikTok gönderimi 3 kez başarısız: {str(e)[:200]}")
        kaydet(kayit)


def urun_bilgisi():
    try:
        return json.load(open(os.path.join(KOK, "urunler.json"), encoding="utf-8"))
    except Exception:
        return {}


def urunlu_aciklama(aciklama):
    """YouTube açıklamasının sonuna dijital ürün linklerini ekler (zaten varsa tekrar eklemez)."""
    u = urun_bilgisi()
    if not u.get("urunler") or u["urunler"][0]["link"] in aciklama:
        return aciklama
    blok = u.get("youtube_baslik", "🛒 Ürünlerimiz:") + "\n" + "\n".join(
        f"▶ {x['ad']}: {x['link']}" for x in u["urunler"])
    return (aciklama.rstrip() + "\n\n" + blok)[:4900]


SITE = "https://dukkantv.github.io"


def siteli_aciklama(aciklama, dil="tr"):
    """YouTube açıklamasının sonuna site linkini ekler (22 Ara 2026, Levent onayladı). Site artık satış yapmaz.
    Link zaten varsa ya da YouTube'un 5000 bayt sınırı aşılacaksa açıklamaya dokunmaz."""
    if "dukkantv.github.io" in aciklama:
        return aciklama
    satir = ("🌐 All our channels and apps: " if dil == "en" else "🌐 Tüm kanallarımız ve uygulamalarımız: ") + SITE
    yeni = (aciklama.rstrip() + "\n\n" + satir).strip()
    return yeni if len(yeni.encode("utf-8")) <= 5000 else aciklama


def kisa_urun_satiri():
    return urun_bilgisi().get("kisa_satir", "")


def tt_aciklama(kayit):
    return kayit["baslik"].replace("#shorts", "").replace("#Shorts", "").strip(" |") + "\n\n" + \
        (GONDER.get(kayit.get("kanal"), "") + "\n\n" if GONDER.get(kayit.get("kanal")) else "") + \
        (kisa_urun_satiri() + "\n\n" if kisa_urun_satiri() else "") + \
        " ".join("#" + e.replace(" ", "") for e in kayit.get("etiketler", [])[:6]) + " #fyp #keşfet"


# Instagram aynı çalışmada art arda yüklemeyi "Request processing failed" ile kısıtlıyor (23 Kas 2026: ilk video
# geçti, peşindeki 4 video reddedildi). Her çalışmada en fazla 1 Instagram yüklemesi; nöbetçi 10 dk sonra tekrar gelir.
IG_BU_TUR = 0
IG_SIRADAKI = None


class _ZatenVar(Exception):
    """Paylaşım zaten yapılmış: tekrar yüklenmez."""


def ig_kodla(yol):
    """Videoyu Instagram Reels'in önerdiği biçime çevirir: H.264 High, 30 fps, ~3,5 Mbps, AAC 48 kHz stereo, faststart."""
    yeni = yol[:-4] + "_ig.mp4"
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        subprocess.run("sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg", shell=True, check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", yol, "-c:v", "libx264", "-preset", "veryfast",
                    "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60",
                    "-b:v", "3500k", "-maxrate", "5000k", "-bufsize", "7000k",
                    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
                    "-movflags", "+faststart", yeni], check=True)
    return yeni


FRAGMAN_SN = 59
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ig_fragman(yol, baslik="", ingilizce=False):
    """3 Ara 2026 (Levent: "Gizli Tarih gibi yayınlanmayan kanallar var"): uzun videolar Instagram/Facebook'a hiç
    gitmiyordu. Uzun videonun ilk 59 saniyesinden dikey (1080x1920) fragman yapar: arkada bulanık büyütülmüş görüntü,
    ortada videonun kendisi, üstte başlık, altta "TAMAMI YOUTUBE'DA". Instagram'ın önerdiği kodlamayla."""
    import textwrap
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        subprocess.run("sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg", shell=True, check=True)
    yeni = yol[:-4] + "_fragman.mp4"
    boyut = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", yol], capture_output=True, text=True).stdout.strip().split(",")
    try:
        gen, yuk = int(boyut[0]), int(boyut[1])
    except Exception:
        gen, yuk = 1920, 1080
    if yuk >= gen:   # zaten dikey: sadece kısalt
        vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1"
    else:
        vf = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:2,eq=brightness=-0.12[bg];"
              "[0:v]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1")
    if os.path.exists(FONT):
        temiz = re.sub(r"#\w+", "", baslik.split("|")[0]).strip()
        temiz = "".join(c for c in temiz if c.isalnum() or c in " ?!.,:;'’-–()%&").strip()
        satirlar = textwrap.wrap(temiz, 24)[:3]
        alt_yazi = "FULL VIDEO ON YOUTUBE" if ingilizce else "TAMAMI YOUTUBE’DA"
        bas_dosya = yol[:-4] + "_fragman_baslik.txt"
        open(bas_dosya, "w", encoding="utf-8").write("\n".join(satirlar))
        yazi = (f"drawtext=fontfile={FONT}:textfile={bas_dosya}:fontsize=64:fontcolor=white:line_spacing=14:"
                "box=1:boxcolor=black@0.55:boxborderw=24:x=(w-text_w)/2:y=230,"
                f"drawtext=fontfile={FONT}:text='{alt_yazi}':fontsize=58:fontcolor=black:"
                "box=1:boxcolor=0xFFC43D@0.95:boxborderw=22:x=(w-text_w)/2:y=h-420")
        vf = (vf + "," + yazi) if yuk >= gen else (vf + "[v];[v]" + yazi)
    komut = ["ffmpeg", "-y", "-loglevel", "error", "-t", str(FRAGMAN_SN), "-i", yol]
    komut += (["-vf", vf] if yuk >= gen else ["-filter_complex", vf])
    komut += ["-c:v", "libx264", "-preset", "veryfast", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60",
              "-b:v", "3500k", "-maxrate", "5000k", "-bufsize", "7000k", "-c:a", "aac", "-ar", "48000", "-ac", "2",
              "-b:a", "128k", "-movflags", "+faststart", yeni]
    subprocess.run(komut, check=True)
    return yeni


def meta_video(kayit, yol):
    """Instagram/Facebook'a gidecek dosya: kısa video olduğu gibi, uzun video için dikey fragman."""
    return (ig_fragman(yol, kayit.get("baslik", ""), kayit.get("kanal") in INGILIZCE_KANALLAR)
            if kayit.get("uzun") else yol)


# Kayıt olmayan durum dosyası kuyruk/*.json dışında durmalı: kontrol() her kuyruk/*.json'u video kaydı sanıyor (24 Kas 2026 KeyError: 'kanal')
IG_MOLA = os.path.join(KOK, "kuyruk", "durum", "ig_mola.json")


def ig_molada():
    """Instagram 'Request processing failed' (yükleme kısıtlaması) verdiyse hiçbir hesaba yükleme yapılmaz;
    sık deneme kısıtlamayı uzatıyor (23 Kas 2026). Mola bitiş zamanı kuyruk/durum/ig_mola.json'da."""
    try:
        return dt.datetime.now(dt.timezone.utc) < dt.datetime.fromisoformat(json.load(open(IG_MOLA))["bitis"])
    except Exception:
        return False


def ig_mola_baslat(saat=3):
    bitis = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=saat)
    os.makedirs(os.path.dirname(IG_MOLA), exist_ok=True)
    json.dump({"bitis": bitis.isoformat(timespec="seconds"), "sebep": "Request processing failed"}, open(IG_MOLA, "w"))
    print(f"Instagram yükleme kısıtlaması: {saat} saat mola (bitiş {bitis:%H:%M} UTC)")


IG_SON = os.path.join(KOK, "kuyruk", "durum", "ig_son.json")
IG_ARA = dt.timedelta(minutes=30)   # Levent: paylaşımlar aynı anda değil, 30 dk–1 saat arayla (25 Kas 2026)


def ig_son_paylasim():
    try:
        return dt.datetime.fromisoformat(json.load(open(IG_SON))["zaman"])
    except Exception:
        return None


def ig_son_kaydet(kanal=None):
    os.makedirs(os.path.dirname(IG_SON), exist_ok=True)
    try:
        d = json.load(open(IG_SON))
    except Exception:
        d = {}
    simdi = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    d["zaman"] = simdi
    if kanal:
        d.setdefault("kanal", {})[kanal] = simdi
    json.dump(d, open(IG_SON, "w"), indent=1)


def ig_sessiz_saat():
    """Birikmiş Instagram paylaşımları gece 00:00–08:00 arası yapılmaz (izleyen yok, video boşa gider)."""
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).hour < 8


def ig_sira_sec(kayitlar):
    """Bu turda Instagram'a gidecek TEK videoyu seçer: yayın saati gelmiş, paylaşılmamış videolar arasından
    en uzun süredir Instagram paylaşımı yapılmamış kanalınki (kanallar sırayla), o kanalda en eski olanı."""
    simdi = dt.datetime.now(dt.timezone.utc)
    try:
        son_kanal = json.load(open(IG_SON)).get("kanal", {})
    except Exception:
        son_kanal = {}
    adaylar = [k for k in kayitlar.values() if k.get("durum") == "yuklendi" and k.get("yayin")
               and dt.datetime.fromisoformat(k["yayin"]) <= simdi and ig_bekliyor(k)]
    if not adaylar:
        return None
    adaylar.sort(key=lambda k: (son_kanal.get(k.get("kanal"), ""), k["yayin"]))
    return adaylar[0]["id"]


def ig_bekliyor(kayit):
    """Bu kanal için Instagram bağlıysa ve henüz paylaşılmadıysa True."""
    if kayit.get("ig") in ("paylasildi", "hata") or yerine_yenisi_var(kayit) or ig_molada():
        return False
    # Reddedilen video için araları açarak dene: 30 dk, 1 saat, 1,5 saat... (25 Kas 2026: eskiden 2/4/8 saatti
    # ve "Request processing failed" bütün hesapları 3 saat durduruyordu; tek bir sorunlu video kuyruğu kilitliyordu)
    son = kayit.get("ig_son_deneme")
    if son:
        ara = dt.timedelta(minutes=30 * max(1, kayit.get("ig_deneme", 1)))
        if dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(son) < ara:
            return False
    try:
        return ig_hesap(kayit["kanal"]) is not None
    except Exception:
        return False


# 30 Kas 2026: "kuyruk" sürümündeki dosyalar şifreli. Instagram'ın indireceği video/kapak paylaşım anında
# tahmin edilemez adla "gecici" sürümüne şifresiz konur ve paylaşım biter bitmez silinir (kasa.gecici_yukle).


def ig_hesap_var(kanal):
    try:
        return ig_hesap(kanal) is not None
    except Exception:
        return False


# 13 Ara 2026: @gizlitarih.tv History Maps'e geçti ama hâlâ Türkçe "Gizli Tarih Dosyası" Facebook sayfasına bağlı;
# History Maps'in kendi Facebook sayfası bağlanana kadar Facebook'a gönderilmez.
FB_KAPALI = set()   # History Maps artık kendi sayfasına (Gizli Tarih History Maps) bağlı


def fb_bekliyor(kayit):
    """Kanalın Facebook sayfasına Reels izni varsa ve henüz paylaşılmadıysa True."""
    if kayit.get("fb") in ("paylasildi", "hata") or yerine_yenisi_var(kayit):
        return False
    if kayit.get("kanal") in FB_KAPALI:
        return False
    try:
        return fb_bekliyor_mu(kayit["kanal"])
    except Exception:
        return False


# Instagram'da yeni kişilere ulaşmada en güçlü sinyal "gönderme" (DM ile paylaşım); doğal bir davet satırı (23 Kas 2026)
GONDER = {"ilturnuva": "📩 Şehrini savunacak arkadaşına gönder!",
          "kasakurgu": "📩 Çözemeyeceğini düşündüğün arkadaşına gönder 🕵️",
          "dramabite": "📩 Bu hikâyeyi okuması gereken birine gönder.",
          "dukkantv": "📩 Bunu bilmesi gereken birine gönder, dolandırılmasın 🔐",
          "gizlitarih": "📩 Merak eden bir arkadaşına gönder.",
          # 13 Ara 2026: İngilizce kanallar Instagram'a açıldı
          "historymaps": "📩 Send this to a friend who loves history.",
          "ringout": "📩 Send this to a friend and pick your country!"}


def ig_aciklama(kayit):
    if kayit.get("ig_metin"):      # 25 Ara 2026: uygulama tanıtımı gibi kendi yazısı olan videolar (kanalın "arkadaşına gönder" satırı uymuyor)
        return kayit["ig_metin"]
    baslik = re.sub(r"\s*#shorts\b", "", kayit["baslik"], flags=re.I).strip(" |")
    # 3 Ara 2026: "#shorts" YouTube'a özel; Instagram açıklamasında işe yaramıyor, etiketlerden de çıkar
    etiket = " ".join("#" + e.replace(" ", "").lstrip("#") for e in kayit.get("etiketler", [])
                      if e.replace(" ", "").lstrip("#").lower() not in ("shorts", "short", "youtubeshorts"))
    etiket = " ".join(etiket.split()[:8])
    if kayit.get("uzun"):
        baslik += ("\n\n▶️ This is a preview. Watch the full video on our YouTube channel (link in bio)."
                   if kayit.get("kanal") in INGILIZCE_KANALLAR else
                   "\n\n▶️ Bu bir fragman. Videonun tamamı YouTube kanalımızda (profildeki link).")
    urun = "" if kayit.get("kanal") in INGILIZCE_KANALLAR else kisa_urun_satiri()
    gonder = GONDER.get(kayit.get("kanal"), "")
    return f"{baslik}\n\n" + (f"{gonder}\n\n" if gonder else "") + (f"{urun}\n\n" if urun else "") + etiket

# Yayın yetkisi: tüm kanallar onaysız otomatik yayın (Levent, 14 Kasım 2026: reklam/satış olmadığı için Dükkan TV dahil).
# Her video Telegram'a "Durdur" düğmesiyle gelir; Levent istemezse yüklenmeden önce durdurur.
YAYIN_KANALLARI = {"dukkantv", "dramabite", "kasakurgu", "gizlitarih", "ilturnuva", "historymaps", "ringout"}
# 30 Kas 2026 (Levent): küresel, yalnız YouTube'da yayınlanan İngilizce kanallar (sessiz/müzikli videolar).
# Türkçe kapak/SEO ve ürün satırı eklenmez. 13 Ara 2026 (Levent): Instagram'a da gider (İngilizce açıklama,
# fragman yazısı İngilizce) ve Facebook sayfalarına da gider. Instagram: Ring Out Race → @ringoutrace.
# History Maps'in Instagram hesabı yok; @sagacraftarc Levent'in AYRI kanalı, History Maps oraya gitmez.
INGILIZCE_KANALLAR = {"historymaps", "ringout"}


def konusma_dili(kanal):
    """Videonun konuşma dili. YouTube güncellemede gönderilmeyen alanı siler, sonra kendisi tahmin eder: 26 Ara 2026'da başlığı
    düzeltilen Türkçe bir Gizli Tarih videosu "İngilizce (ABD)" görünüyordu. Her güncellemede dil de yazılır."""
    return "en" if kanal in INGILIZCE_KANALLAR else "tr"

KUYRUK = os.path.join(KOK, "kuyruk")
TR = dt.timezone(dt.timedelta(hours=3))
TG = f"https://api.telegram.org/bot{os.environ.get('TELEGRAM_BOT_TOKEN', '')}"
# Cloudflare onay dinleyicisi (cloudflare/onay-worker.js). Boşsa sadece Telegram getUpdates kullanılır.
ONAY_URL = os.environ.get("ONAY_URL", "").rstrip("/")
# Dinleyiciyle paylaşılan gizli değer, bot anahtarından türetilir (kodda şifre tutulmaz)
ONAY_GIZLI = hashlib.sha256(os.environ.get("TELEGRAM_BOT_TOKEN", "").encode()).hexdigest()[:48]


def gh(*arg):
    # kasa.py: sürüm (release) dosyaları şifreli yüklenir, indirilirken açılır (depo herkese açık)
    return kasa.gh(*arg)


def _meta_onceki(kanal, aciklama, platform, gun=3):
    """Instagram (platform='ig') ya da Facebook sayfasında ('fb') son günlerde aynı açıklamayla paylaşım varsa
    (id, link) döndürür. Aynı videonun iş çökmesi yüzünden ikinci kez paylaşılmasını önler."""
    h = ig_hesap(kanal)
    if not h:
        return None
    bas = " ".join((aciklama or "").split())[:60]
    if not bas:
        return None
    sinir = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=gun)
    if platform == "ig":
        url = f"{ig_ortak.API}/{h['ig_id']}/media?fields=id,caption,timestamp,permalink&limit=25&access_token={h['token']}"
        alan, zaman, link = "caption", "timestamp", "permalink"
    else:
        url = (f"{ig_ortak.API}/{h['sayfa_id']}/videos?fields=id,description,created_time,permalink_url"
               f"&limit=25&access_token={h['token']}")
        alan, zaman, link = "description", "created_time", "permalink_url"
    kod, _, r = istek(url)
    if kod != 200:
        return None
    for x in (r or {}).get("data", []):
        t = dt.datetime.strptime(x[zaman][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
        if t >= sinir and " ".join((x.get(alan) or "").split())[:60] == bas:
            return x["id"], x.get(link)
    return None


def kaydet(kayit):
    json.dump(kayit, open(os.path.join(KUYRUK, f"{kayit['id']}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


# Haftalık uzun derleme (haftalik_uzun.py) için kısa videoların kalıcı kopyası: "kuyruk" sürümündeki dosya
# yayından sonra silinir, "arsiv" sürümündeki kopya kalır (Onur Naci tavsiyesi: Shorts + uzun video birlikte, 23.11.2026)
ARSIV_KANALLAR = {"ilturnuva", "dramabite", "kasakurgu"}   # kasakurgu: haftalık Katil Kim derlemesi (24.11.2026)


def arsive_koy(yol, baslik):
    try:
        try:
            gh("release", "view", "arsiv")
        except subprocess.CalledProcessError:
            gh("release", "create", "arsiv", "--title", "Kısa video arşivi",
               "--notes", "Haftalık uzun derleme için yayınlanan kısa videoların kopyaları")
        # Başlık, dosyanın etiketi (label) olarak saklanır; derlemede bölüm adı olur
        gh("release", "upload", "arsiv", f"{yol}#{baslik[:120]}", "--clobber")
    except Exception as e:
        print("Arşive konamadı:", str(e)[:200])


def ekle(kanal, video, baslik, aciklama="", etiketler="", gunluk="", kapak="", kategori=""):
    os.makedirs(KUYRUK, exist_ok=True)
    simdi = dt.datetime.now(TR)
    kid = f"{simdi:%Y%m%d-%H%M%S}-{kanal}"
    dosya = f"{kid}.mp4"
    # Video, depoyu şişirmesin diye "kuyruk" sürümüne (release) ek dosya olarak konur
    try:
        gh("release", "view", "kuyruk")
    except subprocess.CalledProcessError:
        gh("release", "create", "kuyruk", "--title", "Yayın kuyruğu", "--notes", "Onay bekleyen videolar")
    kopya = os.path.join("/tmp", dosya)
    subprocess.run(["cp", video, kopya], check=True)
    gh("release", "upload", "kuyruk", kopya, "--clobber")
    etiket_listesi = [e.strip() for e in etiketler.split(",") if e.strip()][:15]
    kisa_kapak = kapak_plan = None
    # 27 Kas 2026 (Levent): her videoya rakiplerden iyi başlık + aranan etiketler + 2-3 kelimelik kapak (kapak_seo.py).
    # Hata olursa video eski başlık/etiketlerle yine kuyruğa girer. Kapatmak için: KAPAK_SEO=0
    if os.environ.get("KAPAK_SEO", "1") != "0" and kanal not in INGILIZCE_KANALLAR:
        try:
            import kapak_seo
            uzun_mu = bool(kapak and os.path.exists(kapak))
            yeni_baslik, yeni_etiket, kisa_kapak, kp_ = kapak_seo.hazirla(kanal, video, baslik, aciklama, etiket_listesi,
                                                                       kisa=not uzun_mu)
            kapak_plan = kp_.get("plan")
            if uzun_mu and os.environ.get("KAPAK_HAZIR") == "1":   # 24 Ara 2026: konuya özel çizilmiş kapak hazır (kapak_resimli.py)
                kisa_kapak = kapak_plan = None
            if uzun_mu and kisa_kapak:   # 16 Ara 2026: uzun videonun kapağı da konuyu göstersin (kapak_ciz.py, yatay)
                kapak, kisa_kapak = kisa_kapak, None
            if os.environ.get("KAPAK_SEO_BASLIK", "1") == "0":
                yeni_baslik = None   # 2 Ara 2026: kanalın kendi başlık biçimi korunsun (ör. İller Savaşı "A vs B!")
            baslik, etiket_listesi = yeni_baslik or baslik, yeni_etiket or etiket_listesi
        except Exception as e:
            print("kapak_seo çalışmadı (eski başlık/etiket kullanılıyor):", str(e)[:200])
    if os.environ.get("KISA_KAPAK") and os.path.exists(os.environ["KISA_KAPAK"]):
        # 18 Ara 2026: videonun kendi sahnesinden çizilmiş hazır Shorts kapağı (ör. Kıssadan Hisse çizgi filmi)
        kisa_kapak = os.environ["KISA_KAPAK"]
    kayit = {"id": kid, "kanal": kanal, "baslik": baslik[:100], "aciklama": aciklama[:4900],
             "etiketler": etiket_listesi,
             "dosya": dosya, "durum": "bekliyor", "eklendi": simdi.isoformat()}
    if kapak_plan:
        kayit["kapak_plan"] = kapak_plan
    if kisa_kapak and os.path.exists(kisa_kapak):   # Shorts kapağı: YouTube (işlendikten sonra) + Instagram kapak resmi
        kad = f"{kid}-kapak.jpg"
        subprocess.run(["cp", kisa_kapak, os.path.join("/tmp", kad)], check=True)
        gh("release", "upload", "kuyruk", os.path.join("/tmp", kad), "--clobber")
        kayit.update(kapak=kad, kisa_kapak=True)
    if gunluk:
        kayit["gunluk"] = True
    if kapak and os.path.exists(kapak):  # uzun video: kapak resmi + Reels/TikTok'a gitmez
        kad = f"{kid}-kapak.jpg"
        subprocess.run(["cp", kapak, os.path.join("/tmp", kad)], check=True)
        gh("release", "upload", "kuyruk", os.path.join("/tmp", kad), "--clobber")
        kayit.update(kapak=kad, uzun=True)
    if kategori:
        kayit["kategori"] = kategori
    if kanal in ARSIV_KANALLAR and not kayit.get("uzun") and not os.environ.get("DERLEME"):
        arsive_koy(kopya, baslik)
    if os.environ.get("DERLEME"):
        kayit.update(derleme=True, sira="0" + kid)
    if os.environ.get("SABIT_YAYIN"):   # ör. lansman videoları: "2026-11-21T13:00:00+03:00"
        kayit["sabit_yayin"] = os.environ["SABIT_YAYIN"]
    if os.environ.get("KAYIT_EK"):      # 24 Ara 2026: işin kendi alanları (ör. {"ilce": "diyarbakir", "tiktok": "...", "tg_gunu": true})
        kayit.update(json.loads(os.environ["KAYIT_EK"]))
    if os.environ.get("YT_ATLA") == "1":
        # 1 Ara 2026 (Levent onayı): kanal konusu dışındaki videolar (ör. Gizli Tarih "Ne Olur?") YouTube'a
        # yüklenmez; yalnız TikTok taslağı + Instagram + Facebook'ta yayınlanır.
        kayit["yt_atla"] = True
    ad = kanal_bilgi(kanal)["ad"]
    if kanal in YAYIN_KANALLARI:
        # Yayın yetkisi Claude'da: onay beklemeden sıraya girer; Levent isterse yüklenmeden önce durdurabilir
        kayit["durum"] = "onaylandi"
        kayit["otomatik"] = True
        cevap = {}
        bilgi(f"{ad}: yeni video hazır: {kayit['baslik']}")
    elif gunluk:
        klavye = {"inline_keyboard": [[{"text": "✅ Onayla (stoğa al)", "callback_data": f"yt:onay:{kid}"},
                                       {"text": "❌ Yayınlama", "callback_data": f"yt:iptal:{kid}"}]]}
        metin = (f"📦 Günlük mizah stoğu → {ad}\n\n🎬 {kayit['baslik']}\n\n"
                 f"Onaylarsan stoğa girer; stoktaki videolar her gün BİR tane, 19:00 civarında sırayla "
                 f"(YouTube + Instagram) yayına girer. 14 gün içinde onaylamazsan silinir.")
        cevap = {}
        try:  # video ve butonlar tek mesajda gelsin
            import requests
            with open(video, "rb") as f:
                cevap = requests.post(f"{TG}/sendVideo", data={
                    "chat_id": os.environ.get("TELEGRAM_CHAT_ID"), "caption": metin, "supports_streaming": "true",
                    "reply_markup": json.dumps(klavye)}, files={"video": f}, timeout=300).json()
        except Exception as e:
            print("Video Telegram'a gönderilemedi:", str(e)[:200])
        if not cevap.get("ok"):
            cevap = telegram(metin + "\n(Video GitHub'daki çalışmanın Artifacts kısmında.)", reply_markup=json.dumps(klavye))
    else:
        klavye = {"inline_keyboard": [[{"text": "✅ Onayla", "callback_data": f"yt:onay:{kid}"},
                                       {"text": "❌ Yayınlama", "callback_data": f"yt:iptal:{kid}"}]]}
        cevap = telegram(f"📺 YouTube'a yüklensin mi? → {ad}\n\n🎬 {kayit['baslik']}\n\n"
                         f"Onaylarsan ilk boş akşam saatinde (18:00–21:30 arası, diğer videolarla çakışmadan) yayına girer.\n"
                         f"Video yukarıda Telegram'a gelen son video.",
                         reply_markup=json.dumps(klavye))
    kayit["mesaj_id"] = (cevap.get("result") or {}).get("message_id")
    if (cevap.get("result") or {}).get("video"):
        kayit["videolu"] = True
    kaydet(kayit)
    print("Kuyruğa eklendi:", kid)


# Yayın saatleri: videolar aynı anda çıkmasın, izleyici birinde takılı kalmasın diye aralıklı.
# Her kanalın tercih ettiği saatler; boş olan ilk saat seçilir. Kanallar arası en az 30 dk,
# aynı kanalın iki videosu arası en az 60 dk.
# 23 Kas 2026 (Levent): yayınlar daha erken saatlere alındı; öğle (12–14) ve okul/iş çıkışı (16–20) kuşağı.
# 21:00/21:30 sadece son çare (gün içinde üretim geç kalırsa aynı gün yine çıksın diye).
SAATLER = ["12:30", "13:30", "14:00", "15:00", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30",
           "19:00", "19:30", "20:00", "20:30", "21:00", "21:30"]
# 26 Kas 2026 (Levent: "saate takılma, insanların en yoğun olduğu saatlere göre ayarla"): Dükkan TV kısaları
# öğle arası ve iş çıkışına, yuvarlak saatlerden kaçarak (herkes :00'da paylaşıyor).
TERCIH = {"dukkantv": ["12:47", "18:13", "17:07", "16:33"],
          # Kasa Kurgu: günde 2 Katil Kim? (23.11.2026'dan itibaren), aralarında en az 2,5 saat
          "kasakurgu": ["14:00", "17:30", "19:30", "13:30", "20:30"],
          "dramabite": ["19:00", "15:00", "20:00", "16:30"],   # günde 2 hikâye (odak kanal)
          # 81 İl Turnuvası: genç kitle, okul çıkışı
          "ilturnuva": ["16:00", "16:30", "17:00", "15:00"],
          # 24 Ara 2026: aynı kısa biçimin ortanca izlenmesi 22:15'te 665, 13:30'da 330, 15:00'te 112 → 15:00 çıktı
          "gizlitarih": ["22:15", "13:30", "12:30", "20:00"],
          # Küresel kanallar: ABD öğleden sonra/akşamı + Avrupa akşamı (TR 21:00–00:00), yuvarlak saatlerden kaçarak
          "historymaps": ["21:43", "22:37", "23:19", "20:51"],
          "ringout": ["22:13", "23:07", "21:17", "23:49"]}
AYNI_KANAL_ARALIK = {"kasakurgu": 2.5 * 3600}
# Uzun videolar akşam en yoğun saatte (Türkiye'de YouTube izlenmesi 20–22 arası zirve yapar); kanal başına günde 1 uzun.
TERCIH_UZUN = {"dukkantv": ["20:17", "20:47", "21:13", "19:43"],
               "historymaps": ["21:13", "22:07", "22:41"], "ringout": ["22:47", "23:23", "21:37"]}
GUNDE_BIR = {"ilturnuva", "gizlitarih", "historymaps", "ringout"}   # turnuva fikstürü günde 1 maç; belgesel günde en fazla 1   # sn; diğer kanallarda aynı kanalın iki videosu arası 1 saat


def dolu_zamanlar():
    zamanlar = []
    for p in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
            if k.get("yayin") and not k.get("yt_atla"):      # yalnız IG/FB/TikTok'a giden video YouTube saatini kapatmaz
                zamanlar.append((k["kanal"], dt.datetime.fromisoformat(k["yayin"])))
        except Exception:
            pass
    return zamanlar


def gunluk_gunler():
    """Günlük stoktan yayına planlanmış videoların tarihleri."""
    gunler = set()
    for p in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
            if k.get("gunluk") and k.get("yayin"):
                gunler.add(dt.datetime.fromisoformat(k["yayin"]).astimezone(TR).date())
        except Exception:
            pass
    return gunler


def ayni_tur_gunler(kanal, uzun):
    """Kanalın aynı türden (uzun belgesel / kısa video) yayın planlanmış günleri."""
    gunler = set()
    for p in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
            if k.get("kanal") == kanal and k.get("yayin") and not k.get("yt_atla") and bool(k.get("uzun")) == bool(uzun) \
                    and not k.get("tanitim"):      # uygulama tanıtımı kanalın kendi günlük videosunun yerini kapatmaz
                gunler.add(dt.datetime.fromisoformat(k["yayin"]).astimezone(TR).date())
        except Exception:
            pass
    return gunler


def yayin_zamani(kanal="dukkantv", gunluk=False, uzun=False):
    simdi = dt.datetime.now(TR)
    dolu = dolu_zamanlar()
    yasak_gunler = gunluk_gunler() if gunluk else set()
    tercih = TERCIH_UZUN[kanal] if uzun and kanal in TERCIH_UZUN else TERCIH.get(kanal, [])
    sira = tercih + [x for x in SAATLER if x not in tercih]
    for gun in range(0, 14):
        tarih = (simdi + dt.timedelta(days=gun)).date()
        if tarih in yasak_gunler:
            continue
        if (kanal in GUNDE_BIR or (uzun and kanal in TERCIH_UZUN)) and tarih in ayni_tur_gunler(kanal, uzun):
            continue  # bu kanala günde en fazla 1 video (turnuva/belgesel takvimi kaymasın; Shorts ayrı sayılır)
        for saat in sira:
            hh, mm = map(int, saat.split(":"))
            aday = dt.datetime(tarih.year, tarih.month, tarih.day, hh, mm, tzinfo=TR)
            if aday < simdi + dt.timedelta(minutes=30):
                continue
            # Türkçe ve İngilizce kanalların izleyicisi ayrı: birbirlerinin saatini kapatmazlar (24 Ara 2026)
            cakisma = any(abs((aday - z).total_seconds()) < (AYNI_KANAL_ARALIK.get(kanal, 3600) if k == kanal else 1800)
                          for k, z in dolu if (k in INGILIZCE_KANALLAR) == (kanal in INGILIZCE_KANALLAR))
            if not cakisma:
                return aday
    return simdi.replace(hour=18, minute=0, second=0, microsecond=0) + dt.timedelta(days=1)


def zaman_sec(kayit):
    """Kayıtta sabit yayın saati varsa (ve en az 30 dk sonraysa) onu, yoksa ilk boş akşam saatini kullan."""
    if kayit.get("sabit_yayin"):
        z = dt.datetime.fromisoformat(kayit["sabit_yayin"])
        if z > dt.datetime.now(TR) + dt.timedelta(minutes=30):
            return z
    return yayin_zamani(kayit["kanal"], kayit.get("gunluk", False), kayit.get("uzun", False))


def _yt_onceki(token, baslik, gun=7):
    """Kanalın son yüklemelerinde aynı başlıklı video varsa (video_id, yayın zamanı) döndürür.
    24 Kas 2026: iş yükleyip kaydetmeden çöktüğünde aynı video 5-10 kez yüklenmişti; bu kontrol tekrarı engeller.
    25 Ara 2026: yenisi yapılıp gizlenen eski videolar (kayıtta yt_atla) sayılmaz; yoksa aynı başlıklı yeni video hiç yüklenmezdi."""
    from yt_ortak import yt
    up = yt(token, "channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [x["contentDetails"]["videoId"] for x in yt(token, "playlistItems", part="contentDetails",
                                                        playlistId=up, maxResults=50).get("items", [])]
    if not ids:
        return None
    sinir = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=gun)
    eskiler = set()
    for p in glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if k.get("yt_atla") and k.get("video_id"):
            eskiler.add(k["video_id"])
    for v in yt(token, "videos", part="snippet,status", id=",".join(ids))["items"]:
        yuklendi = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        if v["snippet"]["title"].strip() == baslik.strip()[:100].strip() and yuklendi >= sinir and v["id"] not in eskiler:
            plan = v["status"].get("publishAt") or v["snippet"]["publishedAt"]
            return v["id"], dt.datetime.fromisoformat(plan.replace("Z", "+00:00")).astimezone(TR)
    return None


# 1 Oca 2027: gerçekçi yapay zekâ çizimi ve klon ses kullanan kanallarda YouTube'un "değiştirilmiş veya yapay içerik" beyanı açık yüklenir.
# Hiçbir videoda açık değildi (rapor/dagitim.json "yapay": null); para kazanma başvurusunda şeffaflık eksiği sayılabilirdi. Erişimi düşürmez.
DOGRULAMA = ("kanalda telefon doğrulaması yok; YouTube 15 dakikadan uzun videoyu kabul etmiyor. "
             "Kanala geçip youtube.com/verify sayfasından doğrulanınca video kendiliğinden yüklenir")


def uzun_yuklenir(token):
    """1 Oca 2027: 15 dk'dan uzun video yalnız telefonla doğrulanmış kanala yüklenir. Ring Out Race'in 13 ve 20 Aralık turnuvaları (30 dk)
    bu yüzden "Video kullanılamıyor" kalmıştı. Kontrol çalışmazsa yüklemeye engel olmaz."""
    try:
        kod, _, v = istek("https://www.googleapis.com/youtube/v3/channels?part=status&mine=true", headers={"Authorization": f"Bearer {token}"})
        return kod != 200 or v["items"][0]["status"].get("longUploadsStatus") == "allowed"
    except Exception as e:
        print("Doğrulama durumu okunamadı:", str(e)[:120])
        return True


YAPAY_BEYAN = {"gizlitarih", "dramabite", "kasakurgu"}


def youtube_yukle(kayit):
    token = erisim_anahtari(kayit["kanal"])
    try:
        onceki = _yt_onceki(token, kayit["baslik"])
    except Exception as e:
        onceki = None
        print("Tekrar kontrolü yapılamadı (yüklemeye devam):", str(e)[:200])
    if onceki:
        print(f"{kayit['id']}: bu başlık zaten yüklü ({onceki[0]}), tekrar yüklenmiyor")
        return onceki
    if kayit.get("dogrulama_bekle") and not uzun_yuklenir(token):      # videoyu boşuna indirme
        raise RuntimeError(DOGRULAMA)
    yerel = os.path.join("/tmp", kayit["dosya"])
    gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
    if kayit.get("uzun"):
        try:
            _ffmpeg_hazir()
            sn = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yerel],
                                      capture_output=True, text=True).stdout.strip() or 0)
        except Exception as e:
            print("Süre ölçülemedi:", str(e)[:120]); sn = 0
        if sn > 895 and not uzun_yuklenir(token):
            kayit["dogrulama_bekle"] = True
            raise RuntimeError(DOGRULAMA)
    zaman = zaman_sec(kayit)
    dil = "en" if kayit["kanal"] in INGILIZCE_KANALLAR else "tr"
    aciklama = kayit["aciklama"] if dil == "en" else urunlu_aciklama(kayit["aciklama"])
    if kayit.get("uzun"):      # 28 Ara 2026 (Levent): uzun videonun ortasına kendi uygulamamızın tanıtımı + Play Store linki
        try:
            import ara_reklam
            _ffmpeg_hazir()
            yerel, aciklama = ara_reklam.hazirla(kayit, yerel, aciklama)
        except Exception as e:
            print("Ara reklam atlandı:", str(e)[:200])
    boyut = os.path.getsize(yerel)
    aciklama = siteli_aciklama(aciklama, dil)
    ust = {"snippet": {"title": kayit["baslik"], "description": aciklama, "tags": kayit["etiketler"],
                       "categoryId": kayit.get("kategori") or "24", "defaultLanguage": dil, "defaultAudioLanguage": dil},
           "status": {"privacyStatus": "private", "publishAt": zaman.astimezone(dt.timezone.utc).isoformat()
                      .replace("+00:00", "Z"), "selfDeclaredMadeForKids": False}}
    if kayit["kanal"] in YAPAY_BEYAN:
        ust["status"]["containsSyntheticMedia"] = True
    kod, bas, veri = istek(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        method="POST", json_govde=ust,
        headers={"Authorization": f"Bearer {token}", "X-Upload-Content-Type": "video/mp4",
                 "X-Upload-Content-Length": str(boyut)})
    yer = bas.get("Location") or bas.get("location")
    if kod != 200 or not yer:
        raise RuntimeError(f"Yükleme başlatılamadı ({kod}): {veri}")
    with open(yerel, "rb") as f:
        kod, _, veri = istek(yer, method="PUT", ham=f.read(), zaman=900,
                             headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"})
    if kod not in (200, 201) or "id" not in veri:
        raise RuntimeError(f"Yükleme bitmedi ({kod}): {str(veri)[:300]}")
    if kayit.get("kapak") and not kayit.get("kisa_kapak"):   # Shorts kapağı işleme bitince konur (kapaklari_tamamla)
        try:
            gh("release", "download", "kuyruk", "-p", kayit["kapak"], "-D", "/tmp", "--clobber")
            k, _, v = istek(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={veri['id']}",
                            method="POST", ham=open(os.path.join("/tmp", kayit["kapak"]), "rb").read(),
                            headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg"})
            print("Kapak:", k, str(v)[:150])
            if k == 200:
                kayit["kapak_tamam"] = True
            if k not in (200, 429):   # 429: kapak sınırı; kapaklari_tamamla sonra yeniden dener
                telegram(f"⚠️ Kapak resmi yüklenemedi ({k}). Kanalda telefon doğrulaması gerekebilir: "
                         "youtube.com/verify")
        except Exception as e:
            print("Kapak hatası:", str(e)[:150])
    return veri["id"], zaman


def yt_atlananlari_gizle(kayitlar, simdi):
    """YouTube'a planlı yüklenmiş ama sonradan 'yt_atla' işaretlenen (kanal konusu dışı) videoları,
    yayın saati gelmeden gizli bırakır (planlı yayını iptal eder). Silmez; istenirse Studio'dan geri açılır.
    Instagram/Facebook/TikTok paylaşımı aynen sürer."""
    for k in kayitlar.values():
        if not (k.get("yt_atla") and k.get("video_id") and not k.get("yt_gizlendi") and k.get("yayin")):
            continue
        if dt.datetime.fromisoformat(k["yayin"]) <= simdi + dt.timedelta(minutes=5):
            k["yt_gizlendi"] = "gecti"   # zaten yayına girmiş; dokunma
            kaydet(k)
            continue
        try:
            token = erisim_anahtari(k["kanal"])
            kod, _, v = istek("https://www.googleapis.com/youtube/v3/videos?part=status", method="PUT",
                              headers={"Authorization": f"Bearer {token}"},
                              json_govde={"id": k["video_id"], "status": {"privacyStatus": "private",
                                                                         "selfDeclaredMadeForKids": False}})
            print("YouTube planı iptal (gizli kalır):", k["id"], kod, str(v)[:150])
            if kod == 200:
                k["yt_gizlendi"] = True
                kaydet(k)
        except Exception as e:
            print("Gizleme hatası:", k["id"], str(e)[:200])


def yt_saat_duzelt(kayitlar, simdi):
    """25 Ara 2026: kayıtta "yayin_duzelt" (ISO saat) varsa YouTube'daki planlı yayını o saate alır; Instagram/Facebook/TikTok da
    kayıttaki yeni saate uyar. Ör. bir hikâyenin 3. bölümü 2. bölümden önceye düşerse."""
    for k in kayitlar.values():
        if not (k.get("yayin_duzelt") and k.get("video_id") and k.get("yayin")):
            continue
        yeni = dt.datetime.fromisoformat(k["yayin_duzelt"])
        if dt.datetime.fromisoformat(k["yayin"]) <= simdi + dt.timedelta(minutes=5) or yeni <= simdi + dt.timedelta(minutes=5):
            k.pop("yayin_duzelt"); kaydet(k)      # zaten yayında ya da yeni saat geçmiş: dokunma
            continue
        try:
            kod, _, v = istek("https://www.googleapis.com/youtube/v3/videos?part=status", method="PUT",
                              headers={"Authorization": f"Bearer {erisim_anahtari(k['kanal'])}"},
                              json_govde={"id": k["video_id"], "status": {
                                  "privacyStatus": "private", "selfDeclaredMadeForKids": False,
                                  "publishAt": yeni.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")}})
            print("YouTube saati değişti:" if kod == 200 else "YouTube saati değişmedi:", k["id"], k["yayin"], "→", k["yayin_duzelt"], kod, str(v)[:120])
            if kod == 200:
                k["eski_yayin"], k["yayin"] = k["yayin"], k.pop("yayin_duzelt")
                if k.get("sabit_yayin"):
                    k["sabit_yayin"] = k["yayin"]
                kaydet(k)
        except Exception as e:
            print("Saat düzeltme hatası:", k["id"], str(e)[:200])


def mesaj_guncelle(kayit, metin):
    if kayit.get("mesaj_id"):
        veri = {"chat_id": os.environ.get("TELEGRAM_CHAT_ID"), "message_id": kayit["mesaj_id"]}
        if kayit.get("videolu"):  # video mesajında metin "caption" olarak durur
            istek(f"{TG}/editMessageCaption", veri={**veri, "caption": metin})
        else:
            istek(f"{TG}/editMessageText", veri={**veri, "text": metin})


def kontrol():
    try:
        kasa.gecicileri_temizle()   # yarıda kalmış Instagram paylaşımlarından kalan şifresiz kopyalar
    except Exception as e:
        print("Geçici dosyalar temizlenemedi:", str(e)[:150])
    kayitlar = {os.path.basename(p)[:-5]: json.load(open(p, encoding="utf-8"))
                for p in glob.glob(os.path.join(KUYRUK, "*.json"))}
    kayitlar = {i: k for i, k in kayitlar.items() if isinstance(k, dict) and "kanal" in k}  # durum dosyalarını atla
    if not kayitlar:
        print("Kuyruk boş.")
        return
    kod, _, guncel = istek(f"{TG}/getUpdates?timeout=0&allowed_updates=%5B%22message%22%2C%22callback_query%22%5D")
    sonuc = (guncel or {}).get("result", []) if isinstance(guncel, dict) else []
    print(f"Telegram getUpdates: kod={kod}, {len(sonuc)} güncelleme,",
          "butonlar:", [(u.get("callback_query") or {}).get("data") for u in sonuc if u.get("callback_query")],
          "" if sonuc or kod == 200 else str(guncel)[:200])
    if kod == 409:
        _, _, wh = istek(f"{TG}/getWebhookInfo")
        print("Webhook:", str(wh)[:200])
    for u in sonuc:
        cq = u.get("callback_query") or {}
        parca = (cq.get("data") or "").split(":")
        if len(parca) != 3 or parca[0] != "yt" or parca[2] not in kayitlar:
            continue
        kayit = kayitlar[parca[2]]
        istek(f"{TG}/answerCallbackQuery", veri={"callback_query_id": cq["id"], "text": "Alındı 👍"})
        if kayit["durum"] == "bekliyor":
            kayit["durum"] = "onaylandi" if parca[1] == "onay" else "iptal"
            kaydet(kayit)
        elif kayit["durum"] == "onaylandi" and kayit.get("otomatik") and parca[1] == "iptal":
            kayit["durum"] = "iptal"   # otomatik yayın, yüklenmeden önce durduruldu
            kaydet(kayit)

    # Cloudflare onay dinleyicisinden (anında onay) gelen kararlar
    if ONAY_URL:
        kod, _, kararlar = istek(f"{ONAY_URL}/onaylar?k={ONAY_GIZLI}", headers={"User-Agent": "dukkantv-bot"})
        if kod == 200 and isinstance(kararlar, dict):
            print("Dinleyiciden gelen kararlar:", {k: v.get("karar") for k, v in kararlar.items()})
            for kid, k in kararlar.items():
                kayit = kayitlar.get(kid)
                if kayit and kayit["durum"] == "bekliyor":
                    kayit["durum"] = "onaylandi" if k.get("karar") == "onay" else "iptal"
                    kaydet(kayit)
                elif kayit and kayit["durum"] == "onaylandi" and kayit.get("otomatik") and k.get("karar") != "onay":
                    kayit["durum"] = "iptal"
                    kaydet(kayit)
                # Karar ancak iş kesinleşince (yüklendi / silindi) dinleyiciden silinir; arada iş
                # yarıda kalırsa bir sonraki kontrolde karar yeniden okunur.
                if kayit is None or kayit["durum"] not in ("bekliyor", "onaylandi"):
                    istek(f"{ONAY_URL}/onaylar?k={ONAY_GIZLI}&id={kid}", method="DELETE",
                          headers={"User-Agent": "dukkantv-bot"})
        else:
            print(f"Onay dinleyicisine ulaşılamadı ({kod}): {str(kararlar)[:200]}")

    simdi = dt.datetime.now(TR)
    yt_saat_duzelt(kayitlar, simdi)
    yt_atlananlari_gizle(kayitlar, simdi)
    # Günlük stok: bugün ya da ileri bir güne planlanmış stok videosu yoksa, en eski onaylı olan yüklenir; diğerleri bekler.
    # "sira" varsa onu kullan (derlemeler sıranın başına girer: Pazar günü yayınlansın diye)
    stok = sorted((k for k in kayitlar.values() if k.get("gunluk") and k["durum"] == "onaylandi"),
                  key=lambda k: k.get("sira", k["id"]))
    sradaki = None
    if stok and not any(g >= simdi.date() for g in gunluk_gunler()):
        sradaki = stok[0]["id"]
    for sira_no, k in enumerate(stok, 1):
        if not k.get("stok_bildirildi"):
            k["stok_bildirildi"] = True
            mesaj_guncelle(k, f"📦 Stoğa alındı: \"{k['baslik']}\" — stokta {len(stok)} video var, "
                              f"her gün bir tanesi sırayla yayına girer.")
            kaydet(k)
    global IG_SIRADAKI
    IG_SIRADAKI = ig_sira_sec(kayitlar)
    print("Instagram sıradaki:", IG_SIRADAKI)
    for kayit in kayitlar.values():
        try:
            ad = kanal_bilgi(kayit["kanal"])["ad"]
        except Exception as e:
            print(f"Kayıt atlandı ({kayit.get('id')}):", str(e)[:200])
            continue
        if kayit["durum"] == "onaylandi" and kayit.get("gunluk") and kayit["id"] != sradaki:
            continue  # sırası gelmedi
        if kayit["durum"] == "onaylandi" and kayit.get("inceleme_bekle") and kayit.get("sabit_yayin") and \
                simdi < dt.datetime.fromisoformat(kayit["sabit_yayin"]) - dt.timedelta(hours=4):
            # 25 Ara 2026: uyku belgeseli yüklenmeden önce Claude izler; onaylanınca alan silinir. Bakılmazsa yayına 4 saat kala yine yüklenir.
            print("İnceleme bekliyor:", kayit["id"])
            continue
        if kayit["durum"] == "onaylandi" and kayit.get("yt_atla"):
            zaman = zaman_sec(kayit)
            kayit.update(durum="yuklendi", yayin=zaman.isoformat())
            kaydet(kayit)
            metin = f"✅ {ad}: \"{kayit['baslik']}\" sıraya alındı (YouTube'a gitmez)."
            mesaj_guncelle(kayit, metin)
            meta_bildir(kayit, ad, zaman)
            if tt_bekliyor(kayit):
                tt_gonder(kayit, ad)
            continue
        if kayit["durum"] == "onaylandi":
            try:
                vid, zaman = youtube_yukle(kayit)
                kayit.update(durum="yuklendi", video_id=vid, yayin=zaman.isoformat())
                kaydet(kayit)
                try:  # kanal oynatma listesine ekle (kanal_ayarlari.json kuralları)
                    from kanal_ayar import listeye_ekle
                    listeye_ekle(kayit["kanal"], vid, kayit["baslik"])
                except Exception as e:
                    print("Oynatma listesine eklenemedi:", str(e)[:200])
                link = f"https://youtube.com/{'watch?v=' if kayit.get('uzun') else 'shorts/'}{vid}"
                mesaj_guncelle(kayit, f"✅ {ad}: \"{kayit['baslik']}\" YouTube'a yüklendi.")
                if kayit.get("tasindi"):   # 24 Ara 2026: Kasa Kurgu yeni kanala geçti; Instagram/Facebook bilgisi zaten gönderilmişti
                    bilgi(f"📺 YOUTUBE\n{ad} (yeni kanal: Dedektif Gölge) → yayın: {zaman:%d.%m %H:%M}\n🎬 {kayit['baslik']}\n{link}")
                else:
                    bilgi(f"📺 YOUTUBE\n{ad} → yayın: {zaman:%d.%m %H:%M}\n🎬 {kayit['baslik']}\n{link}")
                    meta_bildir(kayit, ad, zaman)
                if tt_bekliyor(kayit):  # TikTok taslağı aynı turda, beklemeden
                    tt_gonder(kayit, ad)
            except Exception as e:
                kayit["hata"] = str(e)[:300]
                if not kayit.get("hata_bildirildi"):      # her turda aynı uyarı gelmesin: video başına bir kez
                    telegram(f"⚠️ {ad}: \"{kayit['baslik']}\" YouTube'a yüklenemedi: {str(e)[:200]}\nKendiliğinden tekrar denenecek.")
                    kayit["hata_bildirildi"] = True
                kaydet(kayit)
        elif kayit["durum"] == "iptal" or (kayit["durum"] == "bekliyor" and
                                            simdi - dt.datetime.fromisoformat(kayit["eklendi"])
                                            > dt.timedelta(days=14 if kayit.get("gunluk") else 3)):
            mesaj_guncelle(kayit, f"♻️ {ad}: \"{kayit['baslik']}\" düzeltiliyor; düzgün kopyası ayrıca gelecek." if yerine_yenisi_var(kayit)
                           else f"🗑️ {ad}: \"{kayit['baslik']}\" yayınlanmadı.")
            try:
                gh("release", "delete-asset", "kuyruk", kayit["dosya"], "-y")
            except subprocess.CalledProcessError:
                pass
            os.remove(os.path.join(KUYRUK, f"{kayit['id']}.json"))
        elif kayit["durum"] == "yuklendi" and (ig_bekliyor(kayit) or tt_bekliyor(kayit) or fb_bekliyor(kayit)):
            # YouTube'a planlı yüklendi. 27 Kas 2026 (Levent: "hemen gönder"): TikTok taslağı yayın saatini
            # beklemeden hemen gider; Instagram/Facebook yine yayın saatinde paylaşılır.
            if tt_bekliyor(kayit):
                tt_gonder(kayit, ad)
            if simdi < dt.datetime.fromisoformat(kayit["yayin"]):
                continue
            global IG_BU_TUR
            _son = ig_son_paylasim()
            if ig_bekliyor(kayit) and (IG_BU_TUR >= 1 or kayit["id"] != IG_SIRADAKI or ig_sessiz_saat()
                                       or (_son and dt.datetime.now(dt.timezone.utc) - _son < IG_ARA)):
                print(f"Instagram: sırası değil / 30 dk aralık / gece saati, {kayit['id']} sonraki tura kaldı")
            elif ig_bekliyor(kayit):
                IG_BU_TUR += 1
                # 23 Kas 2026: önce Instagram'ın önerdiği biçime yeniden kodlanmış dosya doğrudan yüklenir
                # (2207076 / ProcessingFailedError çoğunlukla düşük bit hızı, 24 fps veya mono sesten geliyordu);
                # o da olmazsa Facebook'taki kopyanın adresiyle denenir. Eskiden Facebook yolu 2207076 verince
                # doğrudan yükleme hiç denenmiyordu ve video günlerce takılı kalıyordu.
                try:
                    gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
                    yol = meta_video(kayit, os.path.join("/tmp", kayit["dosya"]))
                    onceki = _meta_onceki(kayit["kanal"], ig_aciklama(kayit), "ig")
                    if onceki:
                        print(f"Instagram: {kayit['id']} zaten paylaşılmış ({onceki[0]}), tekrar paylaşılmıyor")
                        kayit.update(ig="paylasildi", ig_id=onceki[0], ig_link=onceki[1])
                        kaydet(kayit)
                        raise _ZatenVar()
                    # 25 Kas 2026: önce video_url yolu (Instagram dosyayı herkese açık GitHub sürüm adresinden kendisi
                    # indirir). Doğrudan yükleme (rupload) gerçek videolarda sürekli ProcessingFailedError veriyordu.
                    hatalar = []
                    mid = link = None
                    geciciler = []
                    try:
                        try:
                            igk = ig_kodla(yol)
                            v_url, v_ad = kasa.gecici_yukle(igk)
                            geciciler.append(v_ad)
                            k_url = None
                            if kayit.get("kisa_kapak") and kayit.get("kapak") and not kayit.get("uzun"):
                                gh("release", "download", "kuyruk", "-p", kayit["kapak"], "-D", "/tmp", "--clobber")
                                k_url, k_ad = kasa.gecici_yukle(os.path.join("/tmp", kayit["kapak"]))
                                geciciler.append(k_ad)
                            mid, link = reels_yukle_url(kayit["kanal"], v_url, ig_aciklama(kayit),
                                                        deneme_reels_mi(kayit), kapak_url=k_url)
                            kayit.update(ig_yol="github_url")
                        except Exception as e1:
                            hatalar.append(f"github_url: {str(e1)[:200]}")
                            print(f"Instagram video_url ({kayit['id']}):", str(e1)[:300], "→ orijinal dosya adresi deneniyor")
                        if not mid:
                            try:
                                o_url, o_ad = kasa.gecici_yukle(yol)
                                geciciler.append(o_ad)
                                mid, link = reels_yukle_url(kayit["kanal"], o_url, ig_aciklama(kayit),
                                                            deneme_reels_mi(kayit))
                                kayit.update(ig_yol="github_url_orijinal")
                            except Exception as e2:
                                hatalar.append(f"orijinal_url: {str(e2)[:200]}")
                                print(f"Instagram orijinal adres ({kayit['id']}):", str(e2)[:300], "→ doğrudan yükleme deneniyor")
                    finally:
                        for _g in geciciler:
                            kasa.gecici_sil(_g)
                    if not mid:
                        try:
                            mid, link = reels_yukle(kayit["kanal"], ig_kodla(yol), ig_aciklama(kayit), deneme_reels_mi(kayit))
                            kayit.update(ig_yol="dogrudan")
                        except Exception as e3:
                            hatalar.append(f"dogrudan: {str(e3)[:200]}")
                            raise RuntimeError(" | ".join(hatalar))
                    kayit.update(ig="paylasildi", ig_id=mid, ig_link=link, ig_deneme_reels=ig_ortak.SON_DENEME)
                    kaydet(kayit)
                    ig_son_kaydet(kayit["kanal"])
                    print(ig_paylasildi_mesaji(ad, kayit, link))   # sade bildirim: saat önceden gönderildi
                except _ZatenVar:
                    pass
                except Exception as e:
                    print(f"Instagram hatası ({kayit['id']}):", str(e)[:400])
                    # 25 Kas 2026: genel mola kaldırıldı (hesaplar kısıtlı değildi, tanı yüklemeleri geçiyordu);
                    # sadece bu videonun deneme sayısı artar, sıradaki video bir sonraki turda denenir.
                    kayit["ig_deneme"] = kayit.get("ig_deneme", 0) + 1
                    kayit["ig_son_deneme"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                    if kayit["ig_deneme"] >= 5:
                        kayit["ig"] = "hata"
                        telegram(f"⚠️ {ad}: \"{kayit['baslik']}\" Instagram'a 5 denemede paylaşılamadı: {str(e)[:200]}")
                    kaydet(kayit)
            if fb_bekliyor(kayit):
                try:
                    onceki = _meta_onceki(kayit["kanal"], ig_aciklama(kayit), "fb")
                    if onceki:
                        print(f"Facebook: {kayit['id']} zaten paylaşılmış ({onceki[0]}), tekrar paylaşılmıyor")
                        kayit.update(fb="paylasildi", fb_id=onceki[0])
                        kaydet(kayit)
                        raise _ZatenVar()
                    gh("release", "download", "kuyruk", "-p", kayit["dosya"], "-D", "/tmp", "--clobber")
                    fid = (ig_ortak.fb_uzun_yukle if kayit.get("dikey_uzun") else fb_reels_yukle)(kayit["kanal"], meta_video(kayit, os.path.join("/tmp", kayit["dosya"])), ig_aciklama(kayit))
                    kayit.update(fb="paylasildi", fb_id=fid)
                    kaydet(kayit)
                    print(f"📘 {ad}: \"{kayit['baslik']}\" Facebook'ta paylaşıldı.")
                except _ZatenVar:
                    pass
                except Exception as e:
                    print(f"Facebook hatası ({kayit['id']}):", str(e)[:400])
                    kayit["fb_deneme"] = kayit.get("fb_deneme", 0) + 1
                    if kayit["fb_deneme"] >= 4:
                        kayit["fb"] = "hata"
                        telegram(f"⚠️ {ad}: Facebook Reels paylaşımı 4 kez başarısız: {str(e)[:200]}")
                    kaydet(kayit)
        elif kayit["durum"] == "yuklendi":
            # Yayın saatinden önce arşivleme: o arada kanala Instagram/TikTok/Facebook bağlanabilir
            if simdi < dt.datetime.fromisoformat(kayit["yayin"]) + dt.timedelta(hours=1):
                continue
            # Instagram denemesi bekleme süresindeyse (saatte bir dener) arşivleme: yoksa paylaşılmadan kalır.
            # 16 Kasım 2026: Drama Bite "Gece Gelen Mesaj" bu yüzden Instagram'a gitmeden arşivlendi.
            # 25 Kas 2026: Instagram'a gitmemiş video 72 saat boyunca beklenir (30 saatte arşivlenip kayboluyordu)
            if (kayit.get("ig") not in ("paylasildi", "hata") and not yerine_yenisi_var(kayit) and ig_hesap_var(kayit["kanal"])
                    and simdi < dt.datetime.fromisoformat(kayit["yayin"]) + dt.timedelta(hours=72)):
                continue
            if buffer_bekliyor(kayit) and simdi < dt.datetime.fromisoformat(kayit["yayin"]) + dt.timedelta(hours=60):
                continue      # TikTok planı bekleniyor (günde iki kez yapılır)
            for _d in (kayit["dosya"], kayit["dosya"][:-4] + "_ig.mp4", kayit["dosya"][:-4] + "_fragman_ig.mp4"):
                try:
                    gh("release", "delete-asset", "kuyruk", _d, "-y")
                except subprocess.CalledProcessError:
                    pass
            os.makedirs(os.path.join(KUYRUK, "arsiv"), exist_ok=True)
            os.replace(os.path.join(KUYRUK, f"{kayit['id']}.json"),
                       os.path.join(KUYRUK, "arsiv", f"{kayit['id']}.json"))


YORUM_SABLON = {
    "ilturnuva": "🏆 Bütün maçlar sırayla burada 👉 {link}\nŞehrin hangi grupta? Yorumlara yaz, takip et, maçını kaçırma!",
    "kasakurgu": "🕵️ Serinin bütün videoları burada 👉 {link}\nSen ne düşünüyorsun? Cevabını yorumlara yaz 👇",
    "dramabite": "💔 Bütün hikâyeler burada 👉 {link}\nSen olsan ne yapardın? Yorumlara yaz 👇",
    "dukkantv": "📲 Bu serinin bütün videoları burada 👉 {link}\nSen bunu yaşadın mı? Yorumlara yaz 👇",
    "gizlitarih": "📜 Bütün bölümler burada 👉 {link}\nSıradaki bölümde hangi sırrı anlatalım? Yorumlara yaz 👇",
}


def seri_satiri(baslik, liste_adi):
    """Yorumun ilk satırı: serideki yer + listenin adı (Shorts yorumlarında bağlantı tıklanmadığı için
    izleyici listeyi kanal sayfasındaki 'Oynatma listeleri' sekmesinde adından bulabilsin)."""
    import re
    yer = f"📺 Kanal sayfasında 'Oynatma listeleri' → \"{liste_adi}\""
    m = re.search(r"Gün\s*(\d+)\s*/", baslik)
    if m and int(m.group(1)) > 1:
        return f"⏪ Önceki bölüm: Gün {int(m.group(1)) - 1} · Tüm günler sırayla: {yer}"
    m = re.search(r"Dosya\s*#\s*(\d+)", baslik)
    if m and int(m.group(1)) > 1:
        return f"🔎 Önceki vaka: Dosya #{int(m.group(1)) - 1:02d} · Bütün vakalar: {yer}"
    m = re.search(r"(\d+)\.\s*Tur\s*·\s*(\w+)\s*Grubu", baslik)
    if m:
        return f"🏆 {m.group(1)}. Tur, {m.group(2)} Grubu · Bütün maçlar sırayla: {yer}"
    return f"▶️ Hepsi tek listede: {yer}"


def yorumlar(gun=14):
    """Yayına girmiş videoların altına kanal adına 'serinin bütün videoları' yorumu bırakır (bir kez)."""
    from kanal_ayar import kanal_listeleri, kural_uyar
    simdi = dt.datetime.now(TR)
    listeler = {}
    for p in sorted(glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json"))):
        k = json.load(open(p, encoding="utf-8"))
        if not k.get("video_id") or not k.get("yayin") or k.get("yorum") or k["kanal"] not in YORUM_SABLON:
            continue
        zaman = dt.datetime.fromisoformat(k["yayin"])
        if zaman > simdi or simdi - zaman > dt.timedelta(days=gun) or k.get("yorum_deneme", 0) >= 3:
            continue
        if k.get("yt_kanal") == "eski" or not (kanal_bilgi(k["kanal"]).get("istemci") == "masaustu"
                                                or kanal_bilgi(k["kanal"]).get("yorum_izni")):
            continue   # eski Kasa Kurgu kanalının videosu ya da yorum izni henüz alınmamış kanal: deneme hakkı harcanmasın
        try:
            if k["kanal"] not in listeler:
                listeler[k["kanal"]] = kanal_listeleri(k["kanal"])
            eslesen = next(((pid, l) for pid, l in listeler[k["kanal"]] if kural_uyar(l["kural"], k["baslik"])), None)
            if not eslesen:
                continue
            pid, liste = eslesen
            metin = YORUM_SABLON[k["kanal"]].format(link=f"https://www.youtube.com/playlist?list={pid}")
            metin = seri_satiri(k["baslik"], liste["ad"]) + "\n" + metin
            if k.get("uzun"):      # 28 Ara 2026: uzun videonun yorumunda da uygulama linki (Shorts'ta tıklanmıyor)
                import ara_reklam
                app = k.get("ara_reklam") or ara_reklam.sec(k["kanal"], k["id"])
                metin += "\n\n" + ara_reklam.satir(app) if app in ara_reklam.UYGULAMA else ""
            tok = erisim_anahtari(k["kanal"])
            kod, _, v = istek("https://www.googleapis.com/youtube/v3/commentThreads?part=snippet", method="POST",
                              headers={"Authorization": f"Bearer {tok}"},
                              json_govde={"snippet": {"videoId": k["video_id"],
                                                      "topLevelComment": {"snippet": {"textOriginal": metin}}}})
            if kod not in (200, 201):
                raise RuntimeError(f"{kod} {str(v)[:200]}")
            k["yorum"] = v["id"]
            print("yorum bırakıldı:", k["kanal"], k["baslik"][:40])
        except Exception as e:
            k["yorum_deneme"] = k.get("yorum_deneme", 0) + 1
            print("yorum hatası:", k["id"], str(e)[:250])
        json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def geri_al(kid):
    """Arşive erken kaldırılmış bir videoyu Telegram'daki onay mesajından geri indirip kuyruğa döndürür."""
    import requests
    ap = os.path.join(KUYRUK, "arsiv", f"{kid}.json")
    kayit = json.load(open(ap, encoding="utf-8"))
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    anahtar = os.environ.get("GERI_AL_ANAHTAR", "")
    fid = None
    for mid in range(kayit["mesaj_id"] + 2, kayit["mesaj_id"] - 12, -1):
        r = requests.post(f"{TG}/forwardMessage", data={"chat_id": chat, "from_chat_id": chat,
                                                         "message_id": mid, "disable_notification": "true"}, timeout=60).json()
        if not r.get("ok"):
            continue
        msg = r["result"]
        requests.post(f"{TG}/deleteMessage", data={"chat_id": chat, "message_id": msg["message_id"]}, timeout=60)
        v = msg.get("video") or msg.get("document")
        yazi = msg.get("caption", "")
        print(mid, "video" if v else "metin", v and v.get("duration"), yazi[:80].replace("\n", " "))
        if v and (not anahtar or anahtar in yazi):
            fid = v["file_id"]
            break
    if not fid:
        raise SystemExit("video bulunamadı")
    yol = requests.get(f"{TG}/getFile", params={"file_id": fid}, timeout=60).json()["result"]["file_path"]
    tok = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    veri = requests.get(f"https://api.telegram.org/file/bot{tok}/{yol}", timeout=300).content
    hedef = os.path.join("/tmp", kayit["dosya"])
    open(hedef, "wb").write(veri)
    print("indirildi", len(veri), "bayt")
    gh("release", "upload", "kuyruk", hedef, "--clobber")
    os.replace(ap, os.path.join(KUYRUK, f"{kid}.json"))


def yeniden_planla():
    """Planlanmış (henüz yayınlanmamış) videoları aralıklı saatlere yeniden dağıtır."""
    simdi = dt.datetime.now(TR)
    yollar = sorted(glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json")))
    bekleyen = []
    for p in yollar:
        k = json.load(open(p, encoding="utf-8"))
        if k.get("yt_atla"):
            continue   # YouTube'a gitmeyen video: planı yok
        if k.get("video_id") and k.get("yayin") and dt.datetime.fromisoformat(k["yayin"]) > simdi + dt.timedelta(minutes=20):
            bekleyen.append((p, k))
    # önce hepsinin saatini boşalt, sonra sırayla (Dükkan TV önce) yeni saat ver
    for p, k in bekleyen:
        k["yayin"] = None
        json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    oncelik = {"dukkantv": 0, "kasakurgu": 1, "dramabite": 2}
    satirlar = []
    for p, k in sorted(bekleyen, key=lambda x: (oncelik.get(x[1]["kanal"], 9), x[1]["id"])):
        zaman = zaman_sec(k)
        token = erisim_anahtari(k["kanal"])
        kod, _, veri = istek("https://www.googleapis.com/youtube/v3/videos?part=status", method="PUT",
                             headers={"Authorization": f"Bearer {token}"},
                             json_govde={"id": k["video_id"], "status": {
                                 "privacyStatus": "private", "selfDeclaredMadeForKids": False,
                                 "publishAt": zaman.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")}})
        if kod != 200:
            satirlar.append(f"⚠️ {k['baslik'][:40]}: saat değiştirilemedi ({kod})")
            k["yayin"] = dt.datetime.fromisoformat(k.get("eski_yayin") or zaman.isoformat()).isoformat()
            continue
        k["yayin"] = zaman.isoformat()
        json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        satirlar.append(f"🕖 {zaman:%d.%m %H:%M} — {kanal_bilgi(k['kanal'])['ad']}: {k['baslik'][:45]}")
    if satirlar:
        bilgi("📅 Yayın saatleri aralıklı olacak şekilde güncellendi:\n" + "\n".join(satirlar))
    print("\n".join(satirlar) or "Planlı video yok.")


def urunleri_ekle():
    """Yüklenmiş ama henüz yayına girmemiş (planlı) videoların açıklamasına ürün linklerini ekler."""
    simdi = dt.datetime.now(TR)
    for p in sorted(glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json"))):
        k = json.load(open(p, encoding="utf-8"))
        if not k.get("video_id") or k.get("urun_eklendi"):
            continue
        token = erisim_anahtari(k["kanal"])
        kod, _, veri = istek(f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={k['video_id']}",
                             headers={"Authorization": f"Bearer {token}"})
        if kod != 200 or not veri.get("items"):
            print("Bulunamadı:", k["id"], kod)
            continue
        sn = veri["items"][0]["snippet"]
        yeni = urunlu_aciklama(sn.get("description", ""))
        if yeni != sn.get("description", ""):
            govde = {"id": k["video_id"], "snippet": {"title": sn["title"], "description": yeni,
                                                       "categoryId": sn.get("categoryId", "24"),
                                                       "tags": sn.get("tags", []),
                                                       "defaultLanguage": sn.get("defaultLanguage", "tr"),
                                                       "defaultAudioLanguage": konusma_dili(k["kanal"])}}
            kod, _, veri = istek("https://www.googleapis.com/youtube/v3/videos?part=snippet", method="PUT",
                                 headers={"Authorization": f"Bearer {token}"}, json_govde=govde)
            print("Güncellendi" if kod == 200 else f"Hata {kod} {str(veri)[:150]}", k["id"], sn["title"][:40])
        if kod == 200:
            k["urun_eklendi"] = True
            json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


URUN_ISARETLERI = ("shopier.com", "gumroad.com", "dukkantv.github.io/urunler", "Dijital ürünlerimiz")


def urunsuz_aciklama(aciklama):
    """Açıklamadan satış/ürün satırlarını (🛒 başlık + ▶ ürün linkleri) çıkarır."""
    satirlar = [s for s in aciklama.split("\n") if not any(i in s for i in URUN_ISARETLERI)]
    metin = "\n".join(satirlar)
    while "\n\n\n" in metin:
        metin = metin.replace("\n\n\n", "\n\n")
    return metin.strip()


def urunleri_kaldir():
    """Bütün kanallardaki BÜTÜN videoların (yayındaki + planlı) açıklamasından ürün linklerini siler."""
    from yt_ortak import kanallar, yt
    toplam = 0
    for kanal in kanallar():
        try:
            token = erisim_anahtari(kanal)
            yukleme = yt(token, "channels", part="contentDetails", mine="true")["items"][0][
                "contentDetails"]["relatedPlaylists"]["uploads"]
        except Exception as e:
            print(kanal, "atlandı:", str(e)[:150])
            continue
        idler, sayfa = [], None
        while True:
            ek = {"pageToken": sayfa} if sayfa else {}
            v = yt(token, "playlistItems", part="contentDetails", playlistId=yukleme, maxResults=50, **ek)
            idler += [i["contentDetails"]["videoId"] for i in v.get("items", [])]
            sayfa = v.get("nextPageToken")
            if not sayfa:
                break
        degisen = 0
        for i in range(0, len(idler), 50):
            for it in yt(token, "videos", part="snippet", id=",".join(idler[i:i + 50])).get("items", []):
                sn = it["snippet"]
                eski = sn.get("description", "")
                yeni = urunsuz_aciklama(eski)
                if yeni == eski.strip():
                    continue
                govde = {"id": it["id"], "snippet": {"title": sn["title"], "description": yeni,
                                                     "categoryId": sn.get("categoryId", "24"),
                                                     "tags": sn.get("tags", []),
                                                     "defaultLanguage": sn.get("defaultLanguage", "tr"),
                                                     "defaultAudioLanguage": konusma_dili(kanal)}}
                kod, _, veri = istek("https://www.googleapis.com/youtube/v3/videos?part=snippet", method="PUT",
                                     headers={"Authorization": f"Bearer {token}"}, json_govde=govde)
                print(kanal, "temizlendi" if kod == 200 else f"HATA {kod} {str(veri)[:150]}", sn["title"][:50])
                degisen += kod == 200
        print(f"{kanal}: {len(idler)} video tarandı, {degisen} açıklama temizlendi")
        toplam += degisen
    bilgi(f"🧹 Satış linkleri kaldırıldı: {toplam} video açıklaması temizlendi.")


def kapaklari_tamamla():
    """Yüklenmiş ama kapak resmi henüz konamamış uzun videolara kapağı yeniden dener (kanal doğrulandıktan sonra).

    15 Ara 2026: telefon doğrulaması olmayan kanalların (History Maps, Ring Out) eski kapakları her çalışmada yeniden
    denendiği için günlük YouTube kotası bitiyordu (thumbnails.set = 50 birim). Artık yetki hatası alan kanal 7 gün
    denenmez; kota bittiyse o çalışmada hiç denenmez ve deneme sayılmaz."""
    bugun = dt.date.today()
    yollar = glob.glob(os.path.join(KUYRUK, "*.json")) + glob.glob(os.path.join(KUYRUK, "arsiv", "*.json"))
    yetkisiz = set()
    for p in yollar:
        k = json.load(open(p, encoding="utf-8"))
        son = k.get("kapak_yetki_yok") if isinstance(k, dict) else None
        if son and (bugun - dt.date.fromisoformat(son)).days < 7:
            yetkisiz.add(k["kanal"])
        # 16 Ara 2026: YouTube kanal başına kısa sürede çok kapağı reddediyor (429) → kanal 6 saat dinlendirilir,
        # deneme sayılmaz, vazgeçilmez
        mola = k.get("kapak_mola") if isinstance(k, dict) else None
        if mola and dt.datetime.now(TR) - dt.datetime.fromisoformat(mola) < dt.timedelta(hours=6):
            yetkisiz.add(k["kanal"])
    for p in yollar:
        k = json.load(open(p, encoding="utf-8"))
        if not k.get("kapak") or not k.get("video_id") or k.get("kapak_tamam") or k.get("kapak_vazgec"):
            continue
        if k["kanal"] in yetkisiz:
            continue
        try:
            token = erisim_anahtari(k["kanal"])
            if k.get("kisa_kapak"):
                # YouTube, Shorts kapağını ancak video işlendikten sonra kabul ediyor (Kasım 2026 API notu)
                _, _, d = istek(f"https://www.googleapis.com/youtube/v3/videos?part=processingDetails&id={k['video_id']}",
                                headers={"Authorization": f"Bearer {token}"})
                durum = (((d or {}).get("items") or [{}])[0].get("processingDetails") or {}).get("processingStatus")
                if durum not in ("succeeded", None):
                    print("Kapak: video henüz işleniyor", k["id"], durum)
                    continue
                k["kapak_deneme"] = k.get("kapak_deneme", 0) + 1
            gh("release", "download", "kuyruk", "-p", k["kapak"], "-D", "/tmp", "--clobber")
            kod, _, v = istek(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={k['video_id']}",
                              method="POST", ham=open(os.path.join("/tmp", k["kapak"]), "rb").read(),
                              headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg"})
            print("Kapak", k["id"], kod, str(v)[:120])
            if kod == 200:
                k["kapak_tamam"] = True
                k.pop("kapak_mola", None)
                json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                if not k.get("kisa_kapak") and not k.get("kapak_sessiz"):
                    bilgi(f"🖼 Kapak resmi yüklendi: {k['baslik']}")
            elif kod == 429:
                yetkisiz.add(k["kanal"])
                k["kapak_mola"] = dt.datetime.now(TR).isoformat(timespec="seconds")
                if k.get("kisa_kapak"):
                    k["kapak_deneme"] = max(0, k.get("kapak_deneme", 1) - 1)
                json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            elif "quota" in str(v).lower():
                print("Kapak: günlük YouTube kotası dolu, sonraki çalışmada denenecek")
                return
            elif not k.get("kisa_kapak") and kod == 403:
                yetkisiz.add(k["kanal"])
                k["kapak_yetki_yok"] = bugun.isoformat()
                json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            elif k.get("kisa_kapak"):
                if k.get("kapak_deneme", 0) >= 4:   # kanal Shorts kapağına izin vermiyorsa kotayı boşa harcama
                    k["kapak_vazgec"] = True
                json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        except Exception as e:
            print("Kapak hatası:", str(e)[:150])


def basliklari_duzelt():
    """Kayıtta "baslik_duzelt": true olan yüklenmiş videoların YouTube başlığını kayıttaki başlıkla değiştirir (1 Ara 2026)."""
    for p in glob.glob(os.path.join(KUYRUK, "*.json")):
        k = json.load(open(p, encoding="utf-8"))
        if not k.get("baslik_duzelt") or not k.get("video_id"):
            continue
        try:
            token = erisim_anahtari(k["kanal"])
            kod, _, veri = istek(f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={k['video_id']}",
                                 headers={"Authorization": f"Bearer {token}"})
            if kod != 200 or not veri.get("items"):
                print("Başlık: video bulunamadı", k["id"], kod)
                continue
            sn = veri["items"][0]["snippet"]
            govde = {"id": k["video_id"], "snippet": {"title": k["baslik"][:100], "description": sn.get("description", ""),
                                                       "categoryId": sn.get("categoryId", "24"),
                                                       "tags": sn.get("tags", []),
                                                       "defaultLanguage": sn.get("defaultLanguage", "tr"),
                                                       "defaultAudioLanguage": konusma_dili(k["kanal"])}}
            kod, _, veri = istek("https://www.googleapis.com/youtube/v3/videos?part=snippet", method="PUT",
                                 headers={"Authorization": f"Bearer {token}"}, json_govde=govde)
            print("Başlık düzeltildi" if kod == 200 else f"Başlık hatası {kod} {str(veri)[:150]}", k["id"], k["baslik"][:50])
            if kod == 200:
                k.pop("baslik_duzelt", None)
                k["baslik_duzeltildi"] = dt.datetime.now(TR).isoformat(timespec="minutes")
                json.dump(k, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        except Exception as e:
            print("Başlık hatası:", str(e)[:150])


if __name__ == "__main__":
    if sys.argv[1] == "ekle":
        ekle(*sys.argv[2:10])
    elif sys.argv[1] == "kontrol":
        kontrol()
    elif sys.argv[1] == "yorumlar":
        yorumlar()
    elif sys.argv[1] == "geri_al":
        geri_al(sys.argv[2])
    elif sys.argv[1] == "planla":
        yeniden_planla()
    elif sys.argv[1] == "urunler":
        urunleri_ekle()
    elif sys.argv[1] == "urun_kaldir":
        urunleri_kaldir()
    elif sys.argv[1] == "kapaklar":
        kapaklari_tamamla()
    elif sys.argv[1] == "basliklar":
        basliklari_duzelt()
    elif sys.argv[1] == "tg_paketler":
        tg_paketler()
