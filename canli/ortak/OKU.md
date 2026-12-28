# Canlı yayınların ortak beyni

- `uzman.js`: üç telefon oyununun (iller-savasi, sehir-savasi, lav-kulesi) ortak defteri ve doğaçlama bağlantısı. Yayındaki yeri: sitede `/ortak/uzman.js`.
- `worker.js`: Cloudflare servisi `canli-beyin`. Değişip ana dala girince kendiliğinden yüklenir ve denenir (`canli-beyin.yml`).
  - `GET /ders` ortak ders defteri (w: ağırlık, n: ölçüm sayısı, e: etki) · `GET /yayin` son 120 yayının sayıları ve mesaj türleri
- YouTube yayını `canli/uzman/ortak_ders.py` ile aynı deftere bağlıdır.
- İzleyici adı ve mesaj metni hiçbir yerde saklanmaz; Gemini'ye yalnız mesaj gider, ad gitmez.

## Haftalık geliştirme
1. `curl https://canli-beyin.dukkan-tvstudio.workers.dev/yayin` ve `/ders` okunur (buluttan erişilemezse `gh workflow run canli-beyin.yml --ref main -f is=oku`, kayıtta yazar).
2. `turler` içinde sık gelen ama sözü az ya da `genel`/`soru`ya düşen konular bulunur; `../uzman/icerik.py`, `../tiktok/beyin.js` (NIYET) ve kurucu dosyalar güncellenir.
3. Yeni söz: `canli-uzman.yml` `is=paket` ile seslendirilir, `is=birlestir` ile pakete girer, `tiktok/sesekle.py`, `lav/kur.py`, `iller/kur.py` ile sayfalara dağıtılır; sayfalardaki `?v=` sayıları artırılır.
4. n < 8 olan ders karar için yetersizdir.
