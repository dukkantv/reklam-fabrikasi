"""Google Play yorumları (3 Ara 2026, Levent: "Android uygulamalarına gelen mesajlara da sen cevap ver").

Play Console'daki "play-yorum-robotu" servis hesabı yalnız "Yorumlara yanıt verme" iznine sahip.
Anahtarı kasa/play_servis.json'da (şifreli). Ek kütüphane gerekmez: JWT imzası openssl ile atılır.

Google Play API yalnız son 7 günde yazılan/düzenlenen ve metni olan yorumları verir.
Cevap en fazla 350 karakter olabilir.
"""
import base64
import json
import os
import subprocess
import tempfile
import time
import urllib.parse

from yt_ortak import istek

KOK = os.path.dirname(os.path.abspath(__file__))
ANAHTAR = os.path.join(KOK, "kasa", "play_servis.json")
API = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications"
UYGULAMALAR = {
    "tv.dukkan.dolmusduragi": "Dolmuş Durağı: Bulmaca Oyunu",
    "tv.dukkan.akilvarmi": "Akıl Var Mı?: Bulmaca Oyunu",
    "tv.dukkan.borckaza": "Ezan Vakti, Kaza, Borç Defteri",
}
_token = {}
KAPSAM_PLAY = "https://www.googleapis.com/auth/androidpublisher"
KAPSAM_DEPO = "https://www.googleapis.com/auth/devstorage.read_only"


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=")


def erisim(kapsam=KAPSAM_PLAY):
    """Servis hesabıyla 1 saatlik erişim anahtarı (kapsam başına ayrı)."""
    t = _token.get(kapsam, {})
    if t.get("bitis", 0) > time.time() + 60:
        return t["deger"]
    k = json.load(open(ANAHTAR, encoding="utf-8"))
    simdi = int(time.time())
    bas = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    govde = _b64(json.dumps({"iss": k["client_email"], "scope": kapsam,
                             "aud": k["token_uri"], "iat": simdi, "exp": simdi + 3600}).encode())
    imzalanacak = bas + b"." + govde
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(k["private_key"])
        pem = f.name
    try:
        imza = subprocess.run(["openssl", "dgst", "-sha256", "-sign", pem], input=imzalanacak,
                              capture_output=True, check=True).stdout
    finally:
        os.remove(pem)
    jwt = (imzalanacak + b"." + _b64(imza)).decode()
    kod, _, veri = istek(k["token_uri"], veri={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                               "assertion": jwt}, method="POST")
    if kod != 200:
        raise RuntimeError(f"Play anahtarı alınamadı: {kod} {str(veri)[:160]}")
    _token[kapsam] = {"deger": veri["access_token"], "bitis": simdi + int(veri.get("expires_in", 3600))}
    return veri["access_token"]


def yorumlar(paket):
    """Son 7 günün yorumları (sayfa sayfa)."""
    hepsi, sayfa = [], None
    for _ in range(10):
        q = {"maxResults": 100, "translationLanguage": "tr"}
        if sayfa:
            q["token"] = sayfa
        kod, _, veri = istek(f"{API}/{paket}/reviews?{urllib.parse.urlencode(q)}",
                             headers={"Authorization": f"Bearer {erisim()}"})
        if kod != 200:
            raise RuntimeError(f"{kod} {str(veri)[:200]}")
        hepsi += veri.get("reviews", [])
        sayfa = (veri.get("tokenPagination") or {}).get("nextPageToken")
        if not sayfa:
            break
    return hepsi


def cevapla(paket, yorum_id, metin):
    kod, _, veri = istek(f"{API}/{paket}/reviews/{yorum_id}:reply", method="POST",
                         json_govde={"replyText": metin[:350]},
                         headers={"Authorization": f"Bearer {erisim()}"})
    return kod == 200, (None if kod == 200 else f"{kod} {str(veri)[:200]}")
