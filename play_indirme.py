"""Play Store uygulamalarının indirme sayıları (3 Ara 2026, Levent: "uygulamaları kaç kişi indirmiş, sabah raporunda bildir").

Google, her uygulama için günlük yükleme tablosunu geliştirici hesabının Cloud Storage klasörüne koyar:
  gs://pubsite_prod_8646974352568691288/stats/installs/installs_<paket>_<YYYYMM>_overview.csv
Robot hesap (play-yorum-robotu) bu klasörü "Uygulama bilgilerini görüntüleme ve toplu raporları indirme (salt okunur)"
izniyle okur. Tablolar 1–2 gün gecikmeli gelir; yeni yayınlanan uygulamada ilk tablo birkaç gün sürebilir.

Sonuç rapor/son.json ve rapor/<bugün>.json içine "play" alanı olarak eklenir (sabah raporu buradan okur).
Kullanım: python3 play_indirme.py
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import urllib.parse

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KOK)
from play_ortak import KAPSAM_DEPO, UYGULAMALAR, erisim  # noqa: E402
from yt_ortak import istek  # noqa: E402

KOVA = "pubsite_prod_8646974352568691288"
TR = dt.timezone(dt.timedelta(hours=3))


def depo_listele(onek):
    kod, _, veri = istek(f"https://storage.googleapis.com/storage/v1/b/{KOVA}/o?prefix={urllib.parse.quote(onek)}",
                         headers={"Authorization": f"Bearer {erisim(KAPSAM_DEPO)}"})
    if kod != 200:
        raise RuntimeError(f"{kod} {str(veri)[:160]}")
    return [o["name"] for o in veri.get("items", [])]


def depo_oku(ad):
    kod, _, veri = istek(f"https://storage.googleapis.com/storage/v1/b/{KOVA}/o/{urllib.parse.quote(ad, safe='')}"
                         f"?alt=media", headers={"Authorization": f"Bearer {erisim(KAPSAM_DEPO)}"})
    if kod != 200:
        raise RuntimeError(f"{kod} {str(veri)[:160]}")
    ham = veri if isinstance(veri, bytes) else json.dumps(veri).encode()
    for kodlama in ("utf-16", "utf-8-sig"):
        try:
            return ham.decode(kodlama)
        except UnicodeError:
            continue
    return ham.decode("utf-8", "replace")


def sayi(v):
    try:
        return int(float(v or 0))
    except ValueError:
        return 0


def uygulama(paket):
    dosyalar = sorted(d for d in depo_listele(f"stats/installs/installs_{paket}_") if d.endswith("_overview.csv"))
    if not dosyalar:
        return {"durum": "rapor_yok"}
    satirlar = []
    for d in dosyalar[-2:]:   # bu ay + geçen ay (ay başında bu ayın tablosu boş olabilir)
        satirlar += list(csv.DictReader(io.StringIO(depo_oku(d))))
    satirlar = [s for s in satirlar if s.get("Date")]
    if not satirlar:
        return {"durum": "rapor_bos"}
    satirlar.sort(key=lambda s: s["Date"])
    son = satirlar[-1]
    son7 = satirlar[-7:]
    return {"durum": "tamam", "veri_tarihi": son["Date"],
            "toplam_indiren": sayi(son.get("Total User Installs")),          # bugüne kadar indiren kişi
            "aktif_cihaz": sayi(son.get("Active Device Installs")),          # şu an yüklü olan cihaz
            "gunluk_yeni": sayi(son.get("Daily User Installs")),
            "gunluk_silen": sayi(son.get("Daily User Uninstalls")),
            "son7_yeni": sum(sayi(s.get("Daily User Installs")) for s in son7),
            "son7_silen": sum(sayi(s.get("Daily User Uninstalls")) for s in son7)}


def main():
    sonuc = {"olusturuldu": dt.datetime.now(TR).isoformat(timespec="minutes"), "uygulamalar": {}, "hatalar": []}
    for paket, ad in UYGULAMALAR.items():
        try:
            sonuc["uygulamalar"][paket] = {"ad": ad, **uygulama(paket)}
        except Exception as e:
            sonuc["uygulamalar"][paket] = {"ad": ad, "durum": "hata"}
            sonuc["hatalar"].append(f"{ad}: {str(e)[:160]}")
    bugun = dt.datetime.now(TR).date().isoformat()
    for ad in (f"{bugun}.json", "son.json"):
        yol = os.path.join(KOK, "rapor", ad)
        try:
            veri = json.load(open(yol, encoding="utf-8"))
        except Exception:
            veri = {"tarih": bugun}
        veri["play"] = sonuc
        json.dump(veri, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for paket, u in sonuc["uygulamalar"].items():
        print(f"{u['ad']}: {u.get('durum')} toplam={u.get('toplam_indiren')} aktif={u.get('aktif_cihaz')} "
              f"veri={u.get('veri_tarihi')}")
    for h in sonuc["hatalar"]:
        print(" -", h)


if __name__ == "__main__":
    main()
