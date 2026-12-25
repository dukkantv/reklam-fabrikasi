# Yayın nöbetçisi: GitHub'ın planlı tetiklemeleri (cron) sık sık atlandığı için, "YouTube Yayın" işi
# her çalışmanın sonunda sıradaki paylaşım saatine kadar bekler ve kendini yeniden başlatır.
# Çıktı: beklenecek saniye (en fazla AZAMI). Ayrıntılar stderr'e yazılır.
import datetime as dt
import glob
import json
import os
import sys

TR = dt.timezone(dt.timedelta(hours=3))
AZAMI = 5 * 3600 + 30 * 60      # bir iş en fazla 6 saat sürebilir; 5,5 saatte bir zincir tazelenir
YENIDEN = 31 * 60               # paylaşılmayı bekleyen geçmiş video varsa ~30 dk sonra (Instagram paylaşımları 30 dk arayla, 25 Kas 2026)

SOSYAL = {"dukkantv", "dramabite", "kasakurgu", "ilturnuva", "gizlitarih"}  # Instagram/Facebook paylaşımı olan kanallar
KOK = os.path.dirname(os.path.abspath(__file__))


def bekleme():
    simdi = dt.datetime.now(TR)
    adaylar = []
    for p in glob.glob(os.path.join(KOK, "kuyruk", "*.json")):
        try:
            k = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(k, dict) or not k.get("yayin") or k.get("uzun"):
            continue
        z = dt.datetime.fromisoformat(k["yayin"])
        paylasilmadi = k.get("kanal") in SOSYAL and k.get("ig") not in ("paylasildi", "hata") and not (k.get("yerine_gecti") or k.get("yerine_gecen"))
        if z > simdi:
            adaylar.append((z + dt.timedelta(minutes=2), k["id"], "yayın saati"))
        elif paylasilmadi and simdi - z < dt.timedelta(hours=72):
            son = k.get("ig_son_deneme")
            sonraki = simdi + dt.timedelta(seconds=YENIDEN)
            try:  # Instagram yükleme molası varsa mola bitene kadar bekle
                bitis = dt.datetime.fromisoformat(json.load(open(os.path.join(KOK, "kuyruk", "durum", "ig_mola.json")))["bitis"])
                sonraki = max(sonraki, bitis.astimezone(TR) + dt.timedelta(minutes=2))
            except Exception:
                pass
            if son:  # yt_kuyruk.ig_bekliyor ile aynı aralık: 30 dk × deneme sayısı
                sonraki = max(sonraki, dt.datetime.fromisoformat(son).astimezone(TR)
                              + dt.timedelta(minutes=30 * max(1, k.get("ig_deneme", 1)) + 2))
            if sonraki.hour < 8:  # gece paylaşım yok (yt_kuyruk.ig_sessiz_saat)
                sonraki = sonraki.replace(hour=8, minute=2, second=0)
            adaylar.append((sonraki, k["id"], "Instagram yeniden deneme"))
    # Onay/yükleme kontrolleri için gündüz en az saatte bir çalış
    adaylar.append((simdi + dt.timedelta(hours=1) if 6 <= simdi.hour < 23 else simdi + dt.timedelta(seconds=AZAMI),
                    "-", "düzenli kontrol"))
    # Sabah üretim saatlerinde de uyan (uretim_nobet.py): gece 5,5 saat uyuyup üretimi kaçırmasın
    try:
        from uretim_nobet import kalan_saatler
        ks = kalan_saatler()
        if ks:
            adaylar.append((ks[0], "-", "günlük üretim"))
    except Exception as e:
        print("Üretim saatleri okunamadı:", e, file=sys.stderr)
    z, kid, neden = min(adaylar)
    sn = max(60, min(AZAMI, int((z - simdi).total_seconds())))
    print(f"Sonraki çalışma: {simdi + dt.timedelta(seconds=sn):%d.%m %H:%M} ({neden}: {kid})", file=sys.stderr)
    return sn


if __name__ == "__main__":
    print(bekleme())
