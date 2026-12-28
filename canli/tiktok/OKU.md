# Şehir Savaşı (TikTok canlı oyunu) kaynağı

Yayındaki sayfa: `dukkantv/dukkantv.github.io` deposunda `sehir-savasi/` klasörü (`dukkantv.github.io/sehir-savasi`). Burası sayfanın düzenlenebilir kaynağıdır.

| Dosya | İş |
|---|---|
| `sehir_v2.js` | oyunun temeli (3B savaş, kamera, bağlantı) |
| `beyin.js` | sunucunun beyni: sözler, cevaplar, yorum, kişi defteri, bilgi yarışı (`SORU`), yönetmen aralıkları (`YZ`) |
| `duzelt3.py` | `sehir_v2.js` + `beyin.js` → `sehir.js` |
| `sehir.html`, `ses_parca.js`, `sunucu.js` | sayfa, ses çalar, sunucunun yüzü |
| `replik.py`, `replik3.py` | söz dağarcığı → `replik.json` (ikincisi ortak uzman dağarcığını katar: `canli/uzman/bilgi.json`) |
| `yayinkur.sh` | tek dosyada toplar (`npx esbuild`, `three@0.188`) |
| `beyindene4.py`, `beyindene5.py` | tarayıcıda sınama: hafıza, hediye, bilgi yarışı |

Çalışma düzeni: `calisma/arac` (bu dosyalar), `calisma/yayin` (yayındaki klasörün kopyası), `calisma/uc` (`npm i three@0.188 esbuild`). Betikler `/home/claude/ornek` yolunu kullanır; başka yerde çalışıyorsan yolu değiştir.
Sıra: `replik3.py` → `duzelt3.py` → `yayinkur.sh` → sınama → yayındaki klasöre kopyala, `?v=` sayısını artır.

Sesler: `canli/sunucu/uzman_ses.*` paketinden seçilip 28k opus olarak `ses2.bin` / `ses2.json` yapılır (`sespaket.py`).

Kurallar: Euler anahtarı hiçbir dosyaya yazılmaz (Levent sayfada kendisi girer, yalnız telefonunda durur). "Beni hatırla" kaydı yalnız o telefonda, en çok 30 gün. Hediye isteme en çok 16 dakikada bir.
