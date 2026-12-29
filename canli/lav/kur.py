# -*- coding: utf-8 -*-
"""Lav Kulesi sayfasını kurar.  python kur.py <sitenin klasörü> <üç kitaplığının klasörü (three+esbuild)>
Ortak parçalar Şehir Savaşı kaynağından alınır; çıktı: <site>/lav-kulesi/"""
import json, os, re, shutil, subprocess, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); TT = B + "/../tiktok"; SITE, UC = map(os.path.abspath, sys.argv[1:3]); SESK = B + "/../sunucu/uzman_ses"
C, SS = SITE + "/lav-kulesi", SITE + "/sehir-savasi"; os.makedirs(C, exist_ok=True); oku = lambda p: open(p, encoding="utf-8").read()
# --- Şehir Savaşı'nın birleşik kaynağı (duzelt3.py) → ortak parçalar
with tempfile.TemporaryDirectory() as t:
    shutil.copytree(TT, t + "/arac"); subprocess.run([sys.executable, "arac/duzelt3.py"], cwd=t, check=True); s = oku(t + "/arac/sehir.js")
def al(a, b, d=s): i = d.index(a); return d[i:d.index(b, i)]
by = oku(TT + "/beyin.js"); J = oku(B + "/lav.js")
beyin = al("let RP=null", "/* savaşı izler", by) + al("const NIYET=[", "/* bilgi yarışı", by) + oku(B + "/beyin_lav.js")
beyin = re.sub(r"\?v=15", "?v=4", beyin).replace("const e=this.q.shift();if(!e)return;", "const kd=G.asama=='bek'||G.asama=='dus'&&G.at<2.4||G.asama=='soru'&&SURE.soru-G.at<2.2,ix=this.q.findIndex(e=>!kd||e.on>=4);if(ix<0)return;const e=this.q.splice(ix,1)[0];")
assert "findIndex(e=>!kd" in beyin
for a, b in (("const kac_=0;/*KAC*/", re.search(r"const kac=s=>.*", s).group(0)), ("/*PARCACIK*/", al("const PN=900", "/* ---------- şehir")), ("/*BEYIN*/", beyin), ("/*BAGLAN*/", al("let deneme=true", "/* anahtar yokken")), ("/*OYNA*/", oku(B + "/oyna.js")), ("/*KAL*/", al("const KAL=", "/* ---------- çizim")), ("/*ANAHTAR*/", al("const oku=k", '$("git").onclick'))):
    assert J.count(a) == 1, a; J = J.replace(a, b)
os.makedirs(UC + "/src", exist_ok=True); open(UC + "/src/lav.js", "w", encoding="utf-8").write(J)
subprocess.run(["npx", "esbuild", "src/lav.js", "--bundle", "--minify", "--format=esm", f"--outfile={C}/lav.js", "--log-level=warning"], cwd=UC, check=True)
open(C + "/index.html", "w", encoding="utf-8").write(oku(B + "/lav.html").replace("/*SES*/", oku(TT + "/ses_parca.js")))
# --- sözler: savaşa özel olanlar ayıklanır, kule sözleri ve sorular eklenir
R0 = json.loads(oku(SS + "/replik.json")); KT = {ord(a): b for a, b in zip("çğıöşüâîû", "cgiosuaiu")}; kat = lambda x: x.replace("İ", "i").replace("I", "ı").lower().translate(KT)
SAV = re.compile(r"savas|asker|\bordu(n|y|\b)|takim|taraf|sehirler|sehri |saha|meydan|harita|kilic|\bbina|siper|kusat|nefer|orta hat|safini|fuze|\bkule|bir ya da iki|bir yaz|\bmasa.*harita|destegin|muhtac! ?$")
at = {"acilis", "kapisma", "basabas", "fark", "yikim", "kule", "hediye", "destek", "davet", "sonra", "nasil", "sure", "tahmin", "tarafin", "neredesin", "yas", "evli", "onde", "saka", "siyaset", "adin"}
D = {g: L2 for g, L in R0["d"].items() if g not in at and (L2 := [k for k in L if not SAV.search(kat(R0["m"][k]))])}; M = {k: R0["m"][k] for L in D.values() for k in L}
sys.path.insert(0, B); from sozler import G; from sorular import L as SO
for g, (_, L) in G.items(): D[g] = [f"{g}{i}" for i in range(len(L))]; M.update({f"{g}{i}": m for i, m in enumerate(L)})
# TikTok: sürekli "yaz, beğen, hediye" çağrısı yayını kısıtlatabiliyor (28 Ara 2026) → istekler çıkarıldı
SUS = {"be1","be2","be4","be5","he1","he2","he3","he4","he5","he6","he7","lbeg1","lsec0","lsec1","lsec2","lsec4","lson3","lgel1"}
for g in list(D): D[g] = [k for k in D[g] if k not in SUS]
lav = []
for i, o in SO.items(): q = R0["soru"][i]; lav.append({"i": i, "s": q["s"], "c": q["c"], "o": list(o)}); M[f"q{i}"], M[f"a{i}"] = q["s"], q["c"]
for k, m in R0["m"].items():
    if re.fullmatch(r"[by]\d\d", k) and not SAV.search(kat(m)): M[k] = m
json.dump({"d": D, "t": {}, "m": M, "ad": R0["ad"], "il": R0["il"], "lav": lav}, open(C + "/replik.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# --- sesler: ortak paketten gerekenler + yeni kule sesleri
I = json.loads(oku(SS + "/ses2.json")); b = open(SS + "/ses2.bin", "rb").read(); K = set(M) | {f"{t}{i}" for i in range(len(R0["ad"])) for t in ("hs", "du")}; V = {k: b[I[k][0]:sum(I[k])] for k in K if k in I}
UI = json.loads(oku(SESK + ".json")); ub = open(SESK + ".bin", "rb").read()
for k in K:
    if k.startswith("l") and k in UI: V[k] = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "48000", "-c:a", "libopus", "-b:a", "24k", "-map_metadata", "-1", "-f", "ogg", "pipe:1"], input=ub[UI[k][0]:sum(UI[k])], stdout=subprocess.PIPE, check=True).stdout
E, y = {}, 0
with open(C + "/ses2.bin", "wb") as f:
    for k in sorted(V): E[k] = [y, len(V[k])]; f.write(V[k]); y += len(V[k])
json.dump(E, open(C + "/ses2.json", "w"), separators=(",", ":"))
for a in ("yazi.woff2", "three-LICENSE.txt"): shutil.copy(SS + "/" + a, C)
shutil.copy(TT + "/sunucu.js", C); shutil.copytree(SS + "/sunucu", C + "/sunucu", dirs_exist_ok=True)
print(len(lav), "soru ·", len(M), "söz ·", len(V), "ses", round(y / 1e6, 1), "MB · sessiz:", sorted(k for k in M if k not in V)[:12], sum(k not in V for k in M), "\nboşalan söz türleri:", sorted(g for g in R0["d"] if g not in D and g not in at))
