# -*- coding: utf-8 -*-
"""İller Savaşıyor telefon sayfasını kurar: temel.html (harita oyunu) + ortak sunucu.  python kur.py <site klasörü>"""
import json, os, re, shutil, subprocess, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); TT = B + "/../tiktok"; SITE = os.path.abspath(sys.argv[1]); C, SS = SITE + "/iller-savasi", SITE + "/sehir-savasi"; oku = lambda p: open(p, encoding="utf-8").read(); V = "?v=5"
with tempfile.TemporaryDirectory() as t: shutil.copytree(TT, t + "/arac"); subprocess.run([sys.executable, "arac/duzelt3.py"], cwd=t, check=True); s = oku(t + "/arac/sehir.js")
al = lambda a, b, d=s: d[d.index(a):d.index(b, d.index(a))]
by = oku(TT + "/beyin.js"); beyin = al("let RP=null", "/* savaşı izler", by) + al("const NIYET=[", "const BEYIN={", by)
def dg(m, a, b, n=1): assert m.count(a) == n, (a[:70], m.count(a)); return m.replace(a, b)
beyin = re.sub(r"\?v=15", V, beyin); beyin = dg(beyin, "for(const x of e.p)if(S.ix2[x.k]){await this.cal(S.bin2,S.ix2[x.k]);c=1}", "for(const x of e.p){const I=x.es?S.ix:S.ix2;if(I&&I[x.k]){await this.cal(x.es?S.bin:S.bin2,I[x.k]);c=1}}")
beyin = dg(beyin, 'if(e.alt){A.innerHTML', 'if(e.alt&&e.p.some(x=>x.m)&&!e.p.some(x=>/^q\\d/.test(x.k))){A.innerHTML'); beyin = dg(beyin, 'this.v("sr5")', 'this.v("sr1")')
bag = re.sub(r"\bdurum\b", "bagYaz", al("let deneme=true", "/* anahtar yokken")); an = al("const oku=k", '$("git").onclick')
h = oku(B + "/temel.html"); H = lambda a, b, n=1: globals().__setitem__("h", dg(h, a, b, n))
CSS = '''
#oyun{padding:0;gap:0;max-width:560px;margin:auto}#spk{position:relative;width:100%;height:20%;flex:none;overflow:hidden;background:#05070f}#sc{position:absolute;left:50%;top:0;width:70%;transform:translate(-50%,0);-webkit-mask-image:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent);mask-image:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent)}
.tk{position:absolute;z-index:2;bottom:9px;width:112px;text-shadow:0 1px 3px #000}.tk.b{right:12px;text-align:right}.tk.a{left:12px}.tk b{display:block;font-weight:400;font-size:33px;line-height:.95;color:#ffc93a}.tk span{display:block;font-size:13px;line-height:1.1}.tk b.az{color:#ff4b55}
#yz{position:absolute;z-index:3;left:50%;bottom:5px;transform:translateX(-50%);font:800 9px/1 Roboto,system-ui,sans-serif;letter-spacing:.35px;color:#1a1005;background:#ffc93a;border-radius:5px;padding:5px 7px 4px;white-space:nowrap}
#hrt{position:relative;flex:1 1 0;min-height:0;width:100%;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly}#afis{height:38px;font-size:18px}
#so{position:absolute;left:8px;right:8px;bottom:2px;padding:7px 12px 9px;border-radius:12px;background:rgba(10,14,34,.98);border:2px solid #ffc43d;font:800 16px/1.25 Roboto,system-ui,sans-serif;text-align:center;opacity:0;transition:opacity .3s;pointer-events:none;z-index:4}#so b{display:block;color:#ffc43d;font-size:12px;margin-bottom:2px}
#alt{position:absolute;left:8px;right:8px;bottom:66px;text-align:center;font:800 16px/1.3 Roboto,system-ui,sans-serif;opacity:0;transition:opacity .2s;pointer-events:none;z-index:4}#alt span{background:rgba(8,9,20,.84);border-radius:8px;padding:4px 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
#kr{flex:none;width:100%;background:#d71f30;text-align:center;font-size:16px;line-height:28px}
#msj{height:34%;width:100%;flex:none;background:#0b0d18;padding:8px 10px 10px;overflow:hidden;display:flex;flex-direction:column}#bs{display:flex;justify-content:space-between;gap:8px;font-size:13px;color:#ffc93a;margin-bottom:6px;flex:none;white-space:nowrap}#bs em{font:700 13px Roboto,system-ui,sans-serif;color:#cfd8f5;overflow:hidden}
#ls{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:flex-end;gap:6px;overflow:hidden}.m{height:auto}#ls .m{flex:none;border-radius:11px;background:#171b31;color:#fff;padding:7px 10px;font:600 16px/1.25 Roboto,system-ui,sans-serif;border-left:5px solid #56608c}#ls .m b{font-weight:800}#ls .m p{color:#ffd976;font-size:15px;margin-top:2px}#ls .m p i{font:400 11px K;color:#1a1005;background:#ffc93a;border-radius:4px;padding:1px 5px;margin-right:5px}
.kc{border:2px solid #39436f;background:#171b31;color:#fff;font:16px K;border-radius:12px;height:44px;padding:0 20px}#kt{width:100%;flex-direction:column;gap:10px}#kt label{font:600 14px Roboto,system-ui,sans-serif;color:#b9c3ea}#kt input{display:block;width:100%;height:44px;margin-top:5px;border-radius:12px;border:2px solid #39436f;background:#171b31;color:#fff;padding:0 12px;font-size:16px;user-select:text;-webkit-user-select:text}
</style>'''
H("</style>", CSS); H("<title>İller Savaşı · Canlı", "<title>İller Savaşıyor · Canlı")
i, j = h.index('<div id="oyun">'), h.index('<div id="son">')
h = h[:i] + '''<div id="oyun"><div id="spk"><canvas id="sc"></canvas><div class="tk a"><b id="ky">81</b><span>İL KALDI</span></div><div class="tk b"><b id="sy"></b><span id="ty"></span></div><div id="yz">YAPAY ZEKÂ SUNUCU</div></div>
<div id="hrt"><div id="cer"><canvas id="h"></canvas><canvas id="e"></canvas></div><div id="afis" class="m"></div><div id="so"></div><div id="alt"></div></div><div id="kr">81 il savaşıyor, son kalan kim olacak?</div>
<div id="msj"><div id="bs"><span id="bsy">DENEME MESAJLARI</span><em id="sr"></em></div><div id="ls"></div></div></div>
<div style="display:none"><div id="ad"></div><small id="kalan"></small><div id="saat"><b id="sn"></b><span id="tur"></span></div><div id="bl"></div><div id="tl"></div><div id="gun"></div><div id="tus"></div></div>
''' + h[j:]
H("<h1>İLLER SAVAŞI</h1>", "<h1>İLLER SAVAŞIYOR</h1>")
h = re.sub(r"<p>Haritayı seç, başlat\..*?</p>", "<p>Haritayı seç, başlat. Yorumda adı geçen il kendiliğinden güçlenir, sunucu cevap verir. İstersen haritada ile dokunarak sen de güçlendirebilirsin.</p>", h, count=1)
H('<button id="git">BAŞLAT</button><p id="dr"></p>', '<button id="git">BAŞLAT</button><p id="dm"></p><button id="dn" class="kc" style="display:none;border-color:#ffc93a;color:#ffc93a">ANAHTARI DENE</button><button id="ac" class="kc"></button><div id="kt" style="display:none"><label>TikTok kullanıcı adı<input id="ku" autocomplete="off" autocapitalize="none"></label><label>Yorum anahtarı<input id="an" type="password" autocomplete="off" placeholder="Buraya yapıştır"></label><button id="kay" class="kc">KAYDET</button></div><p id="dr"></p>')
# --- oyun
H("const GEN=d=>Math.min(EN(),560,Math.max(EN()*.72,(BOY()-470)*d.w/d.h));", "const GEN=d=>Math.min(EN(),560,Math.max(EN()*.5,(BOY()*.46-80)*d.w/d.h));")
H("function gucver(i,oto){const g=G;", "function gucver(i,oto,yrm){const g=G;"); H('S.soyle("g"+pl(i),oto?1:2);', 'if(!yrm)S.soyle("g"+pl(i),oto?1:2);')
H('{afis(ad(L)+" ÖNE GEÇTİ!","m");gun(ad(L)+" liderliği aldı")}', '{afis(ad(L)+" ÖNE GEÇTİ!","m");gun(ad(L)+" liderliği aldı");BEYIN.olay(L,"gozaydin")}')
H("g.eleme=Y;", 'g.eleme=Y;Y.forEach(v=>BEYIN.olay(v,"me5"));'); H('S.soyle("tebrik",4);', 'S.soyle("tebrik",4);BEYIN.olay(s,"sampiyonum");')
H('S.kuy=[];S.soyle(d.ad,4);', 'KON.q=[];S.soyle(d.ad,4);'); H('S.kuy=[];S.soyle("s"+pl(s),5);', 'KON.q=[];S.soyle("s"+pl(s),5);')
H('if(z-aT>3600&&!g.bit&&g.t>0)durum()}', 'if(z-aT>3600&&!g.bit&&g.t>0)durum();denemeAkis(dt);SN.ciz(z,Math.min(.05,dt));if(z-uS>250){uS=z;SORU.bak(z);YON.bak();$("ky").textContent=g.kal;$("sy").textContent=$("sn").textContent;$("sy").className=$("saat").className;$("ty").textContent=$("tur").textContent;const b=SORU.ilk();$("sr").textContent=b||(g.lid>=0?"Lider: "+ad(g.lid):"")}}let uS=0;')
H("/* ---------- giriş ---------- */", "/* ---------- sunucu ---------- */\n" + re.search(r"const kac=s=>.*", s).group(0) + "\n" + beyin + oku(B + "/beyin_iller.js") + bag + an + "\n/* ---------- giriş ---------- */")
H("if(!S.bin&&!S.den){S.den=1;await S.yukle()}", 'if(!S.den){try{dw&&dw.close()}catch{}KON.ac();await Promise.all([S.yukle(),KON.yukle(),SN.yukle("../sehir-savasi/sunucu/")]);S.den=1;const c=$("sc");c.style.aspectRatio=SN.J.W+"/"+SN.J.H;SN.kur(c);baglan(oku("ss_ku")||"81ilturnuvasi",oku("ss_an"));UZ.deneme=deneme;UZ.ac("iller");YAYINCI.kur()}')
H('<script>\n// Chrome', '<script src="../ortak/uzman.js?v=2"></script><script src="../sehir-savasi/sunucu.js?v=3"></script><script>\n// Chrome')
open(C + "/index.html", "w", encoding="utf-8").write(h)
# --- sözler
R0 = json.loads(oku(SITE + "/lav-kulesi/replik.json")); RS = json.loads(oku(SS + "/replik.json")); BB = json.loads(oku(B + "/../uzman/bilgi.json")); D = {g: L for g, L in R0["d"].items() if not re.fullmatch(r"l[a-z]{3}", g)}; ATLA = {"me9", "be3", "be1", "be2", "be4", "be5", "da1", "da4", "he1", "he2", "he3", "he4", "he5", "he6", "he7"}      # TikTok: beğeni ve hediye isteği yok (28 Ara 2026)
for g in ("muhabbet", "hediyeiste", "begeniiste", "hatirlat", "sessiz"): D.pop(g, None)
M = {k: R0["m"][k] for L in D.values() for k in L}
for g in ("merak", "davet", "sohbet", "hatirla", "begeni", "hediye", "rakip", "bilge"): L = [x for x in BB["hamle"][g] if x["k"] not in ATLA]; D[g] = [x["k"] for x in L]; M.update({x["k"]: x["m"] for x in L})
for k in ("gozaydin", "sampiyonum", "moral", "gec", "dusun", "bilmem"): M[k] = BB["tepki"][k]
D["gec"] = ["gec"]; M.update({x["k"]: x["m"] for x in BB["hamle"]["soru"]})
for p, v in BB["il"].items(): M["b" + p], M["y" + p] = v["b"], v["y"]
for i, q in enumerate(RS["soru"]): M[f"q{i}"], M[f"a{i}"] = q["s"], q["c"]
TR = json.load(open(C + "/turkiye.json", encoding="utf-8"))["uye"]; iller = {"ad" + p: a for p, a in TR}
json.dump({"d": D, "t": {}, "m": {**M, **iller}, "ad": RS["ad"], "il": RS["il"], "soru": RS["soru"]}, open(C + "/replik.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# --- sesler
X = {}
for y in (B + "/../sunucu/uzman_ses", SS + "/ses2"): J = json.loads(oku(y + ".json")); b = open(y + ".bin", "rb").read(); X.update({k: (b[a:a + n], "uzman" in y) for k, (a, n) in J.items()})
K = set(M) | {f"{t}{i}" for i in range(len(RS["ad"])) for t in ("hs", "du")}; E, y = {}, 0
with open(C + "/ses2.bin", "wb") as f:
    for k in sorted(K & set(X)):
        v, bk = X[k]; v = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "48000", "-c:a", "libopus", "-b:a", "24k", "-map_metadata", "-1", "-f", "ogg", "pipe:1"], input=v, stdout=subprocess.PIPE, check=True).stdout if bk else v; E[k] = [y, len(v)]; f.write(v); y += len(v)
json.dump(E, open(C + "/ses2.json", "w"), separators=(",", ":")); print(len(M), "söz ·", len(E), "ses", round(y / 1e6, 1), "MB · sessiz", [k for k in M if k not in E][:9])
os.makedirs(SITE + "/ortak", exist_ok=True); shutil.copy(B + "/../ortak/uzman.js", SITE + "/ortak/uzman.js")
