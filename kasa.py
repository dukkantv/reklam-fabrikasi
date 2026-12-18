"""Kasa: depodaki bilgileri (kuyruk, raporlar, senaryolar, planlar) ve sürümlerdeki (release) videoları şifreler.

Depo herkese açık kalır (GitHub Actions dakikaları sınırsız ve ücretsiz), ama içerik okunamaz:
- Depoda sadece *.enc (şifreli) kopyalar durur; düz hâlleri .gitignore ile dışarıda tutulur.
- İş başlarken  `python3 kasa.py ac`    → *.enc dosyaları açılır (düz hâli yanına yazılır).
- İş biterken   `python3 kasa.py kapat` → düz dosyalar tekrar şifrelenir, silinenlerin .enc'i de silinir.
  Aynı içerik her seferinde aynı şifreli çıktıyı verir; değişmeyen dosya için commit oluşmaz.
- Sürüm (release) dosyaları: `python3 kasa.py gh release upload|download ...` gh ile aynı şekilde çalışır,
  yüklerken şifreler, indirirken açar. Instagram'ın indireceği video için `gecici_yukle` kısa süreli,
  tahmin edilemez adla düz kopya koyar ve paylaşım biter bitmez silinir.

Anahtar: KASA_SIFRE ortam değişkeni (GitHub gizli değişkeni KASA_SIFRE; Claude oturumlarında da aynı anahtar kullanılır).
"""
import fnmatch
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.abspath(__file__))
DEPO = "dukkantv/reklam-fabrikasi"

# Şifrelenen klasörler (içlerindeki bu uzantılı bütün dosyalar) ve tek dosyalar
KLASORLER = ["kuyruk", "rapor", "senaryolar", "yeni_format", "neolur", "kasa", "dedektif",
             "haber", "elektrik", "harcama", "arena", "docs", "sesler", "kissa"]
# sesler: Levent'in ham ses kayıtları (açıkta durursa sesi başkası tarafından klonlanabilir)
UZANTILAR = (".json", ".md", ".txt", ".csv", ".mp3", ".flac", ".wav", ".m4a")
TEK_DOSYALAR = ["kanal_ayarlari.json", "urunler.json", "derleme_sayac.json"]
HARIC = {"kasa/yayin.json"}   # kasa/.gitignore: geçici çıktı
ISARET = os.path.join(KOK, ".kasa", "acik.txt")
BASLIK = b"KASA1\n"


def _anahtar():
    deger = os.environ.get("KASA_SIFRE", "")
    m = re.search(r"GOCSPX-[\w-]+", deger)   # yt_ortak.CSEC ile aynı temizleme
    deger = m.group(0) if m else deger.strip()
    if not deger:
        sys.exit("kasa: KASA_SIFRE yok (iş akışına env: KASA_SIFRE: ${{ secrets.KASA_SIFRE }} eklenmeli)")
    return deger


def _key_hex():
    return hashlib.sha256(b"kasa-anahtar|" + _anahtar().encode()).hexdigest()


def kapsamda_mi(yol):
    """Depo köküne göre göreli yol (ör. 'kuyruk/x.json') kasaya girer mi?"""
    yol = yol.replace(os.sep, "/")
    if yol in TEK_DOSYALAR:
        return True
    if yol in HARIC:
        return False
    parca = yol.split("/")
    return (len(parca) > 1 and parca[0] in KLASORLER and yol.endswith(UZANTILAR)
            and not any(p.startswith(".") for p in parca))


def _duz_dosyalar():
    for ad in TEK_DOSYALAR:
        if os.path.isfile(os.path.join(KOK, ad)):
            yield ad
    for k in KLASORLER:
        for kok, dirs, files in os.walk(os.path.join(KOK, k)):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("out", "cikti", "__pycache__")]
            for f in files:
                g = os.path.relpath(os.path.join(kok, f), KOK)
                if kapsamda_mi(g):
                    yield g.replace(os.sep, "/")


def _enc_dosyalar():
    for ad in TEK_DOSYALAR:
        if os.path.isfile(os.path.join(KOK, ad + ".enc")):
            yield ad + ".enc"
    for k in KLASORLER:
        for kok, dirs, files in os.walk(os.path.join(KOK, k)):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for f in files:
                g = os.path.relpath(os.path.join(kok, f), KOK).replace(os.sep, "/")
                if g.endswith(".enc") and kapsamda_mi(g[:-4]):
                    yield g


def sifrele_bayt(goreli, veri, key_hex=None):
    """Belirlenimci şifreleme: aynı yol + aynı içerik → aynı çıktı (gereksiz commit oluşmaz)."""
    key_hex = key_hex or _key_hex()
    iv = hmac.new(bytes.fromhex(key_hex), goreli.encode() + b"\0" + veri, hashlib.sha256).digest()[:16]
    ct = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-nosalt", "-K", key_hex, "-iv", iv.hex()],
                        input=veri, capture_output=True, check=True).stdout
    return BASLIK + iv + ct


def coz_bayt(veri, key_hex=None):
    key_hex = key_hex or _key_hex()
    if not veri.startswith(BASLIK):
        raise ValueError("kasa dosyası değil")
    iv = veri[len(BASLIK):len(BASLIK) + 16]
    return subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-nosalt", "-K", key_hex, "-iv", iv.hex()],
                          input=veri[len(BASLIK) + 16:], capture_output=True, check=True).stdout


def ac():
    """*.enc → düz dosya. Açılan yolları işaret dosyasına yazar (kapat silinenleri buradan bilir)."""
    key = _key_hex()
    acilan = {}
    for enc in _enc_dosyalar():
        duz = enc[:-4]
        veri = coz_bayt(open(os.path.join(KOK, enc), "rb").read(), key)
        hedef = os.path.join(KOK, duz)
        os.makedirs(os.path.dirname(hedef) or KOK, exist_ok=True)
        with open(hedef, "wb") as f:
            f.write(veri)
        acilan[duz] = hashlib.sha256(veri).hexdigest()
    os.makedirs(os.path.dirname(ISARET), exist_ok=True)
    with open(ISARET, "w", encoding="utf-8") as f:
        json.dump(acilan, f)
    print(f"kasa: {len(acilan)} dosya açıldı")


def _isaret():
    """ac'ın kaydı: {yol: açıldığı andaki içeriğin sha256'sı}."""
    if not os.path.exists(ISARET):
        return {}
    try:
        return json.load(open(ISARET, encoding="utf-8"))
    except ValueError:   # eski biçim (satır satır yol)
        return {y: None for y in open(ISARET, encoding="utf-8").read().split("\n") if y}


def kapat(gocur=False):
    """Düz dosyaları şifreler. 'ac' ile açılıp sonra silinen/taşınan dosyaların .enc'ini siler.
    gocur=True: düz dosyaları git takibinden çıkarır (tek seferlik geçiş)."""
    key = _key_hex()
    yazilan = 0
    duzler = set(_duz_dosyalar())
    isaret = _isaret()
    for duz in duzler:
        veri = open(os.path.join(KOK, duz), "rb").read()
        enc_yol = os.path.join(KOK, duz + ".enc")
        # 30 Kas 2026: açıldığından beri değişmeyen dosyaya dokunma. Böylece eski bir düz kopya (ör. git pull
        # sonrası yeniden açılmamış) depodaki daha yeni şifreli hâlin üstüne yazılamaz.
        if isaret.get(duz) and isaret[duz] == hashlib.sha256(veri).hexdigest():
            continue
        yeni = sifrele_bayt(duz, veri, key)
        if not os.path.exists(enc_yol) or open(enc_yol, "rb").read() != yeni:
            with open(enc_yol, "wb") as f:
                f.write(yeni)
            yazilan += 1
    silinen = 0
    if isaret:
        for duz in isaret:
            if duz not in duzler and os.path.exists(os.path.join(KOK, duz + ".enc")):
                os.remove(os.path.join(KOK, duz + ".enc"))
                silinen += 1
    if gocur:
        takipli = subprocess.run(["git", "ls-files", "-z"], cwd=KOK, capture_output=True, check=True).stdout
        cikar = [p for p in takipli.decode().split("\0") if p and kapsamda_mi(p)]
        for i in range(0, len(cikar), 200):
            subprocess.run(["git", "rm", "--cached", "-q", "--", *cikar[i:i + 200]], cwd=KOK, check=True)
        print(f"kasa: {len(cikar)} düz dosya git takibinden çıkarıldı")
    print(f"kasa: {yazilan} dosya şifrelendi, {silinen} eski şifreli dosya silindi")


# ---------------- Sürüm (release) dosyaları ----------------

def _sifreli_mi(yol):
    with open(yol, "rb") as f:
        return f.read(8) == b"Salted__"


def dosya_sifrele(kaynak, hedef):
    subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-pass", "env:KASA_SIFRE_TAM",
                    "-in", kaynak, "-out", hedef], check=True, env={**os.environ, "KASA_SIFRE_TAM": _anahtar()})


def dosya_coz(yol):
    """Sürümden inen dosya şifreliyse yerinde açar (eski şifresiz dosyalar olduğu gibi kalır)."""
    if not os.path.isfile(yol) or not _sifreli_mi(yol):
        return
    gecici = yol + ".acik"
    subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-pass", "env:KASA_SIFRE_TAM",
                    "-in", yol, "-out", gecici], check=True, env={**os.environ, "KASA_SIFRE_TAM": _anahtar()})
    os.replace(gecici, yol)


def _gh(args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def gh(*arg):
    """`gh` gibi çalışır; 'release upload' dosyaları şifreleyerek yükler, 'release download' açarak indirir."""
    arg = list(arg)
    if arg[:2] == ["release", "upload"]:
        tmp = tempfile.mkdtemp(prefix="kasa-")
        try:
            yeni = arg[:3]   # release upload <etiket>
            for a in arg[3:]:
                if a.startswith("-") or not os.path.isfile(a.split("#", 1)[0]):
                    yeni.append(a)
                    continue
                yol, _, etiket = a.partition("#")
                hedef = os.path.join(tmp, os.path.basename(yol))
                dosya_sifrele(yol, hedef)
                yeni.append(hedef + ("#" + etiket if etiket else ""))
            return _gh(yeni)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    if arg[:2] == ["release", "download"]:
        cikti = _gh(arg)
        klasor = arg[arg.index("-D") + 1] if "-D" in arg else "."
        desenler = [arg[i + 1] for i, a in enumerate(arg) if a in ("-p", "--pattern")]
        if "-O" in arg or "--output" in arg:
            k = "-O" if "-O" in arg else "--output"
            dosya_coz(arg[arg.index(k) + 1])
        else:
            for f in os.listdir(klasor):
                if not desenler or any(fnmatch.fnmatch(f, d) for d in desenler):
                    dosya_coz(os.path.join(klasor, f))
        return cikti
    return _gh(arg)


def gecici_yukle(yol):
    """Instagram gibi dosyayı kendi indiren servisler için: tahmin edilemez adla, ŞİFRESİZ, kısa süreli kopya.
    Döndürür: (adres, ad). İş biter bitmez gecici_sil(ad) çağrılmalı."""
    try:
        _gh(["release", "view", "gecici", "-R", DEPO])
    except subprocess.CalledProcessError:
        _gh(["release", "create", "gecici", "-R", DEPO, "--title", "Geçici",
             "--notes", "Paylaşım sırasında birkaç dakikalığına konan dosyalar; otomatik silinir."])
    uzanti = os.path.splitext(yol)[1]
    ad = f"g{secrets.token_hex(16)}{uzanti}"
    tmp = tempfile.mkdtemp(prefix="kasa-")
    try:
        hedef = os.path.join(tmp, ad)
        shutil.copyfile(yol, hedef)
        _gh(["release", "upload", "gecici", hedef, "--clobber", "-R", DEPO])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return f"https://github.com/{DEPO}/releases/download/gecici/{ad}", ad


def gecici_sil(ad):
    try:
        _gh(["release", "delete-asset", "gecici", ad, "-y", "-R", DEPO])
    except subprocess.CalledProcessError:
        pass


def gecicileri_temizle():
    """Yarıda kalmış işlerden kalan geçici dosyaları siler."""
    try:
        ciktilar = _gh(["api", f"repos/{DEPO}/releases/tags/gecici", "--jq", ".assets[].name"]).split()
    except subprocess.CalledProcessError:
        return
    for ad in ciktilar:
        gecici_sil(ad)
    if ciktilar:
        print(f"kasa: {len(ciktilar)} geçici dosya silindi")


if __name__ == "__main__":
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "ac":
        ac()
    elif komut == "kapat":
        kapat(gocur="--gocur" in sys.argv)
    elif komut == "gh":
        sys.stdout.write(gh(*sys.argv[2:]))
    elif komut == "temizle":
        gecicileri_temizle()
    else:
        sys.exit(__doc__)
