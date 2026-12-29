# Lav Kulesi (TikTok canlı oyunu)

Yayındaki sayfa: `dukkantv.github.io/lav-kulesi`. Kural: "SOL ya da SAĞ yaz, lava düşme!"

| Dosya | İş |
|---|---|
| `lav.js` | 3B kule, karakterler, kamera, oyunun akışı |
| `oyna.js` | **asıl hâl (29 Ara 2026):** karakteri yayıncı joystick ve ZIPLA ile kendisi oynar; altın, ateş topu, 3 can, rekor. Yapay sunucu, hazır ses ve deneme mesajı yok. Kendi kendine akan eski hâl `?izle`, sınama mesajları `?deneme`. Neden: TikTok kendi kendine akan yayını "kopya içerik" sayıyordu (8 kısıtlama), elle oynanan Mythbound yayınlarında kısıtlama yoktu. Yayıncı yerine oynayan düzen ekleme. |
| `beyin_lav.js` | sunucunun cevapları; ortak bölümler `../tiktok/beyin.js`'den gelir |
| `sorular.py` | soru numarası → (doğru, yanlış) seçenek |
| `sozler.py` | kuleye özel sözler → `../uzman/lav.json` (`canli-uzman.yml` ile seslendirilir) |
| `kur.py` | hepsini birleştirir: `python kur.py <site> <npm klasörü: three@0.188 esbuild>` |

Değişiklikten sonra `lav.html` ve `kur.py` içindeki `?v=` sayısını artır. Gri kuklalar isimsizdir, izleyici arttıkça azalır; sayılara katılmaz. Hediye yalnız kar gösterisi yapar, puan ya da üstünlük vermez.
