# Yapılan değişiklikleri commit edip main'e gönderir; iki iş aynı kaydı aynı anda değiştirdiyse ALAN ALAN birleştirir.
# 2 Oca 2027: 11:14 yayın turunda TikTok görevi aynı Drama Bite kaydına yazdığı için "git pull --rebase" çakıştı ve 4 videonun
# "yüklendi" bilgisi kayboldu (şifreli dosyaları git kendisi birleştiremez). Kullanım: python3 kuyruk_kaydet.py "mesaj" klasör...
import json
import os
import subprocess
import sys
import time

import kasa

KOK = os.path.dirname(os.path.abspath(__file__))


def git(*a, kontrol=True, ham=False):
    r = subprocess.run(["git", *a], cwd=KOK, capture_output=True)
    if kontrol and r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr.decode(errors='replace')[-300:]}")
    return r.stdout if ham else r


def icerik(surum, yol):
    r = git("show", f"{surum}:{yol}", kontrol=False)
    return r.stdout if r.returncode == 0 else None


def birlestir(yol, taban, bizim, onlar):
    """Kayıt (json) ise: onların hâli + bizim değiştirdiğimiz alanlar. Değilse bizim hâlimiz."""
    if not yol.endswith(".json.enc") or taban is None or onlar is None or onlar == taban:
        return bizim
    try:
        t, b, o = (json.loads(kasa.coz_bayt(x)) for x in (taban, bizim, onlar))
        if not all(isinstance(x, dict) for x in (t, b, o)):
            return bizim
    except Exception as e:
        print("birleştirilemedi, bizim hâl alındı:", yol, str(e)[:100])
        return bizim
    for k in b:
        if k not in t or b[k] != t[k]:
            o[k] = b[k]
    for k in t:
        if k not in b:
            o.pop(k, None)
    print("birleştirildi:", yol)
    return kasa.sifrele_bayt(yol[:-4], json.dumps(o, ensure_ascii=False, indent=1).encode())


def gonder(mesaj, klasorler, deneme=7):
    git("add", "-A", *[k for k in klasorler if os.path.exists(os.path.join(KOK, k))])
    if git("diff", "--cached", "--quiet", kontrol=False).returncode == 0:
        print("kaydedilecek değişiklik yok")
        return True
    git("commit", "-q", "-m", mesaj)
    bizim = git("rev-parse", "HEAD").stdout.decode().strip()
    taban = git("rev-parse", "HEAD~1").stdout.decode().strip()
    fark = [x.split("\t") for x in git("diff", "--name-status", "--no-renames", taban, bizim).stdout.decode().splitlines()]
    for i in range(deneme):
        if git("pull", "--rebase", "-q", "origin", "main", kontrol=False).returncode:      # aynı dosya değişmiş
            git("rebase", "--abort", kontrol=False)
            git("fetch", "-q", "origin", "main")
            git("reset", "-q", "--hard", "FETCH_HEAD")
            for durum, yol in fark:
                tam = os.path.join(KOK, yol)
                onlar = icerik("HEAD", yol)
                if durum == "D":
                    if os.path.exists(tam):
                        os.remove(tam)
                elif durum == "M" and onlar is None:
                    print("karşı taraf kaldırmış, dokunulmadı:", yol)
                    continue
                else:
                    os.makedirs(os.path.dirname(tam) or KOK, exist_ok=True)
                    veri = birlestir(yol, icerik(taban, yol), icerik(bizim, yol), onlar)
                    with open(tam, "wb") as f:
                        f.write(veri)
                git("add", "-A", "--", yol, kontrol=False)
            if git("diff", "--cached", "--quiet", kontrol=False).returncode:
                git("commit", "-q", "-m", mesaj)
        if git("push", "-q", "origin", "HEAD:main", kontrol=False).returncode == 0:
            print("kaydedildi", "" if not i else f"({i + 1}. denemede)")
            return True
        time.sleep((i + 1) * 3)
    return False


if __name__ == "__main__":
    if not gonder(sys.argv[1], sys.argv[2:]):
        sys.exit("KAYIT GÖNDERİLEMEDİ: sonraki turda yeniden denenecek")
