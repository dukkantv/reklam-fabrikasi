# -*- coding: utf-8 -*-
"""Canlı konuşma: yayın işinin yanında ayrı bir makinede çalışır, sunucunun o an uydurduğu cümleyi Levent'in klon sesiyle söyler (28 Ara 2026).
Haberleşme: taslak (kimseye görünmeyen) bir GitHub sürümüne konan şifreli küçük dosyalar; yayın bitince silinir.
  python canli/uzman/konusmaci.py <no> <kaç>      (yayın işiyle aynı GITHUB_RUN_ID altında)"""
import json, os, queue, re, subprocess, sys, threading, time, urllib.error, urllib.request
import numpy as np
BURA = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURA)); sys.path[:0] = [BURA, KOK]
yaz = lambda *a: print(*a, flush=True)
DEPO = os.environ.get("GITHUB_REPOSITORY", "dukkantv/reklam-fabrikasi"); ETIKET = "canli-ses-" + os.environ.get("GITHUB_RUN_ID", "yerel")


class Posta:
    """şifreli mektup kutusu"""
    def __init__(s, kur=False):
        import kasa; s.kasa = kasa; s.t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"); s.et = {}; s.id = None; s.say = 0; s.gor = set()
        if kur: s.id = s._is("POST", f"repos/{DEPO}/releases", {"tag_name": ETIKET, "name": "canlı ses (geçici)", "draft": True, "body": "Yayın sırasında geçici; bitince silinir."})["id"]
    def _is(s, yontem, yol, govde=None, ham=None, ust=None, kabul="application/vnd.github+json", zaman=20):
        u = yol if yol.startswith("http") else "https://api.github.com/" + yol; b = {"Authorization": "Bearer " + s.t, "Accept": kabul, "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "canli-uzman", **(ust or {})}
        if ham is not None: b["Content-Type"] = "application/octet-stream"
        r = urllib.request.Request(u, method=yontem, headers=b, data=ham if ham is not None else json.dumps(govde).encode() if govde is not None else None)
        with urllib.request.urlopen(r, timeout=zaman) as c: d = c.read(); s.son_ust = c.headers; return json.loads(d) if kabul.endswith("json") and d else d
    def is_bitti(s):
        """aynı koşudaki yayın işi bitmişse (ör. planlı yayın yok) konuşmacı boşuna beklemesin"""
        try: J = s._is("GET", f"repos/{DEPO}/actions/runs/{os.environ['GITHUB_RUN_ID']}/jobs?per_page=30")["jobs"]; return any(j["name"] == "yayin" and j["status"] == "completed" for j in J)
        except Exception as e: yaz("  iş durumu okunamadı:", str(e)[:80]); return False
    def bul(s, bekle=600):
        """yayın işinin açtığı kutuyu bekler"""
        t = time.time(); n = 0
        while time.time() - t < bekle:
            try:
                for r in s._is("GET", f"repos/{DEPO}/releases?per_page=20"):
                    if r["tag_name"] == ETIKET: s.id = r["id"]; return True
            except Exception as e: yaz("  kutu aranıyor:", str(e)[:80])
            n += 1
            if n % 3 == 0 and s.is_bitti(): return False
            time.sleep(45 if time.time() - t > 120 else 5)      # GitHub sorgu hakkı bütün işlerle ortak (saatte 1.000)
        return False
    def koy_ayri(s, ad, veri): threading.Thread(target=s._koy_dene, args=(ad, veri), daemon=True).start()      # iki parça aynı anda yola çıksın
    def _koy_dene(s, ad, veri):
        for i in range(3):
            try: return s.koy(ad, veri)
            except Exception as e: yaz("  mektup gönderilemedi:", ad, str(e)[:80]); time.sleep(.6)
    def koy(s, ad, veri): s.say += 1; return s._is("POST", f"https://uploads.github.com/repos/{DEPO}/releases/{s.id}/assets?name={ad}", ham=s.kasa.sifrele_bayt(ad, veri))
    def yeni(s, onek):
        """onek ile başlayan yeni mektuplar → [(ad, veri)]. Değişiklik yoksa sorgu hakkı harcanmaz (ETag)."""
        try: L = s._is("GET", f"repos/{DEPO}/releases/{s.id}/assets?per_page=100", ust={"If-None-Match": s.et[onek]} if onek in s.et else None); s.et[onek] = s.son_ust.get("ETag", "")
        except urllib.error.HTTPError as e:
            if e.code == 304: return []
            raise
        R = []
        for x in sorted(L, key=lambda x: x["name"]):
            if x["name"].startswith(onek) and x["state"] == "uploaded" and x["id"] not in s.gor:
                s.gor.add(x["id"])
                try: v = s.kasa.coz_bayt(s._is("GET", x["url"], kabul="application/octet-stream"))
                except Exception as e: yaz("  mektup okunamadı:", x["name"], str(e)[:80]); s.et.pop(onek, None); continue
                R.append((x["name"], v)); threading.Thread(target=s.at, args=(x["id"],), daemon=True).start()
        return R
    def at(s, i):
        try: s._is("DELETE", f"repos/{DEPO}/releases/assets/{i}")
        except Exception: pass
    def sil(s):
        try: s._is("DELETE", f"repos/{DEPO}/releases/{s.id}")
        except Exception as e: yaz("  ses kutusu silinemedi:", str(e)[:100])


def bol(m, en=2):
    """cümleyi soluk yerlerinden böler: parçalar ayrı makinelerde aynı anda seslendirilir, cevap daha çabuk gelir"""
    P = [m]
    while len(P) < en:
        i = max(range(len(P)), key=lambda i: len(P[i])); u = P[i]; K = [z.end() for z in re.finditer(r"[.!?;,]\s+", u) if 14 <= z.end() <= len(u) - 14]
        if len(u) < 44 or not K: break
        k = min(K, key=lambda k: max(k, len(u) - k)); P[i:i + 1] = [u[:k].strip(), u[k:].strip()]
    return P


class Istek:
    """yayın işindeki uç: iste(metin) → numara; al() → {numara: (ses 44100 Hz, bilgi)}"""
    def __init__(s, kac=1, saatlik=140): s.q = queue.Queue(); s.C = {}; s.kilit = threading.Lock(); s.no = 0; s.kac = kac; s.dur = False; s.bek = {}; s.hazir = set(); s.saatlik = saatlik; s.zam = []; s.say = {"istek": 0, "geldi": 0, "geç": 0, "çıkmadı": 0}; s.sure = []; s.par = {}; s.hiz = {}; s.dolu = {}; s.atan = {}; s.hata = {}; s.tut = int(os.environ.get("KONUSAN_TUT", "3")); s.ilk = 0.; s.secildi = False; s.p = None; threading.Thread(target=s._don, daemon=True).start()
    def acik(s): s.zam = [z for z in s.zam if time.time() - z < 3600]; return bool(s.hazir) and len(s.bek) < 3 * len(s.hazir) and len(s.zam) < s.saatlik
    def iste(s, metin, tarz="sicak"):
        s.no += 1; P = bol(metin, min(3, len(s.hazir))); s.zam.append(time.time()); s.par[s.no] = (P, [None] * len(P)); s.bek[s.no] = time.time(); s.say["istek"] += 1
        for i, m in enumerate(P): s.q.put((s.no, i, m, tarz))
        return s.no
    # makinelerin hızı çok değişiyor (aynı cümle 4 sn de 13 sn de sürebiliyor; yavaş işlemcide ses de daha bozuk): en hızlı üçü tutulur, ötekiler bırakılır
    def _yeni_makine(s, w, v):
        try: h = float(json.loads(v)["hiz"])
        except Exception: h = 9.
        s.hiz[w] = h; s.ilk = s.ilk or time.time(); yaz(f"  canlı ses hazır, konuşmacı {w} (deneme cümlesi {h:.1f} sn)")
        if s.secildi and len(s.hazir) >= s.tut: s.p.koy_ayri(f"i{w}-cik", b"."); yaz(f"  konuşmacı {w} geç kaldı, bırakıldı")
        else: s.hazir.add(w)
    def _ele(s):
        if s.secildi or not s.ilk or (len(s.hiz) < s.kac and time.time() - s.ilk < 200) or s.bek: return
        s.secildi = True; L = sorted(s.hazir, key=lambda w: s.hiz[w])
        for w in L[s.tut:]: s.hazir.discard(w); s.p.koy_ayri(f"i{w}-cik", b".")
        yaz("  seçilen konuşmacılar:", {w: s.hiz[w] for w in L[:s.tut]}, "bırakılan:", L[s.tut:])
    def _sec(s, m):
        """en erken bitirecek makine"""
        if not s.hazir: return 0
        z = time.time(); w = min(s.hazir, key=lambda w: max(z, s.dolu.get(w, 0)) + s.hiz[w] * len(m) / 45); s.dolu[w] = max(z, s.dolu.get(w, 0)) + s.hiz[w] * len(m) / 45; return w
    def _birles(s, n):
        """parçaları soluk payıyla ekler"""
        P, X = s.par[n]; Y = []
        for i, x in enumerate(X): Y.append(x); i < len(X) - 1 and Y.append(np.zeros(int(44100 * (.30 if P[i][-1] in ".!?" else .20 if P[i][-1] == ";" else .12)), np.float32))
        return np.concatenate(Y)
    def al(s):
        with s.kilit: C, s.C = s.C, {}
        return C
    def _don(s):
        try: s.p = Posta(kur=True)
        except Exception as e: yaz("  canlı ses kapalı:", str(e)[:120]); return
        son = 0
        while not s.dur:
            try:
                try: n, i, m, tz = s.q.get(timeout=.25); w = s.atan[n, i] = s._sec(m); s.p.koy_ayri(f"i{w}-{n:05d}{i}", json.dumps({"n": n * 10 + i, "ad": f"{n:05d}{i}", "m": m, "t": tz}, ensure_ascii=False).encode())
                except queue.Empty: pass
                if time.time() - son > (.6 if s.bek else 6):
                    son = time.time()
                    for ad, v in s.p.yeni("c"):
                        if ad.startswith("c-hazir"): s._yeni_makine(int(ad[7:]), v); continue
                        n, i = int(ad[2:7]), int(ad[7]); t = s.bek.get(n); b, v = json.loads(v[:300].decode("utf-8", "ignore").strip()), v[300:]
                        s.hata[s.atan.pop((n, i), -1)] = 0
                        if t is None: s.say["geç"] += 1; continue
                        if not b.get("ok"): s.say["çıkmadı"] += 1; s.bek.pop(n); s.C[n] = (None, b); continue
                        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", "44100", "pipe:1"], input=v, stdout=subprocess.PIPE).stdout, np.float32); s.par[n][1][i] = x
                        if any(z is None for z in s.par[n][1]): continue
                        s.bek.pop(n); s.sure.append(time.time() - t); s.say["geldi"] += 1
                        with s.kilit: s.C[n] = (s._birles(n), b)
                s._ele()
                for n, t in list(s.bek.items()):
                    if time.time() - t > 28:
                        s.bek.pop(n); s.say["geç"] += 1; s.C[n] = (None, {"gec": 1})
                        for i, x in enumerate(s.par[n][1]):      # iki kez susan makine düşmüştür, ona iş verilmez
                            w = s.atan.pop((n, i), None)
                            if x is None and w is not None:
                                s.hata[w] = s.hata.get(w, 0) + 1
                                if s.hata[w] >= 2 and w in s.hazir: s.hazir.discard(w); yaz(f"  konuşmacı {w} cevap vermiyor, devre dışı")
            except Exception as e: yaz("  canlı ses hattı:", type(e).__name__, str(e)[:120]); time.sleep(5)
    def kapat(s):
        s.dur = True
        try: s.p and s.p.koy("i-son", b"son"); time.sleep(4); s.p and s.p.sil()
        except Exception as e: yaz("  canlı ses kapanışı:", str(e)[:100])
        L = sorted(s.sure); yaz("  canlı ses:", s.say, "bekleme orta", round(L[len(L) // 2], 1) if L else "-", "en çok", round(L[-1], 1) if L else "-")


def main():
    no = int(sys.argv[1]); import ses; t0 = time.time(); K = ses.Klon(hizli=True, nicem="kanal"); [K.ses(z) for z in ("sunucu", "sicak", "cosku")]; Q = ses.Kulak(os.environ.get("KULAK_CANLI", "small")); cum = "Merhaba, hoş geldiniz; çayınızı alın, yerinize oturun!"; K.dalga(K.birim(cum, "sicak", tohum=1)[0], "sicak"); t1 = time.time(); [K.dalga(K.birim(cum, "sicak", tohum=i)[0], "sicak") for i in (2, 3)]; hz = (time.time() - t1) / 2; yaz(f"konuşmacı {no} hazır, {time.time() - t0:.0f} sn; deneme cümlesi {hz:.1f} sn")
    p = Posta(); 
    if not p.bul(5 * 3600): yaz("yayın kutusu bulunamadı"); return
    p.koy(f"c-hazir{no}", json.dumps({"hiz": round(hz, 2)}).encode()); yaz("yayına bağlandı"); bas = time.time(); n_ = 0; yok = 0; son_is = time.time(); ben = (f"i{no}-", "i-son")
    while time.time() - bas < 5.5 * 3600:
        try: L = p.yeni(ben); yok = 0
        except urllib.error.HTTPError as e:
            if e.code == 404:                                    # GitHub taslak kutuyu arada bir anlık "yok" gösterebiliyor: 90 sn üst üste yoksa bitmiştir
                yok = yok or time.time()
                if time.time() - yok > 90: yaz("yayın bitti (kutu kapandı)"); break
            else: yaz("okuma:", e.code)
            time.sleep(5); continue
        except Exception as e: yaz("okuma:", str(e)[:100]); time.sleep(4); continue
        if any(a == "i-son" for a, _ in L): yaz("yayın bitti"); break
        if any(a.endswith("-cik") for a, _ in L): yaz("daha hızlı makineler var, bu makine bırakıldı"); return
        for ad, v in L:
            j = json.loads(v); t = time.time(); en = (-1, None); ok = ses.okunus(j["m"])
            for d in range(2):
                a_ = time.time(); U, tam = K.birim(ok, j["t"], tohum=j["n"] * 10 + d); b_ = time.time(); x = ses.uclar(K.dalga(U, j["t"])); x = ses.kirp.temizle(x, ok, ses.SR)[0] if len(x) > 2400 else x; c_ = time.time(); su = len(x) / ses.SR
                if su < .3: continue
                if tam and .05 < su / ses.kirp.harf(ok) < .125 and ses.kesik(x) < -20: en = (1., x); break      # yazı sonuna kadar söylendi, hız ve bitiş doğal: 2 sn'lik ikinci dinlemeyi bekleme
                y = Q.duy(x); r, kay = ses.Kulak.puan(j["m"], y); q = r - .12 * len(kay)
                if q > en[0]: en = (q, x)
                if q > .86 or time.time() - t > 16: break
            g = en[1] is not None and en[0] > .72; b = json.dumps({"ok": bool(g), "p": round(en[0], 2), "s": round(time.time() - t, 1)}).encode().ljust(300)
            if g: ses.ogg(ses.duzey(en[1]), "/tmp/c.ogg"); b += open("/tmp/c.ogg", "rb").read()
            p.koy(f"c-{j['ad']}", b); n_ += 1; yaz(f"{n_}. cümle: puan {en[0]:.2f}, {time.time() - t:.1f} sn · {su:.1f} sn ses: birim {b_ - a_:.1f}, dalga {c_ - b_:.1f}, kulak {time.time() - c_:.1f}")
        son_is = time.time() if L else son_is
        time.sleep(.5 if L else .8 if time.time() - son_is < 420 else 2.5)      # değişmeyen liste (304) sorgu hakkından düşmez; uzun sessizlikte yine de seyrekleş
    yaz("konuşmacı bitti:", n_, "cümle")
if __name__ == "__main__": main()
