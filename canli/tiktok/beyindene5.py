import time,re
from playwright.sync_api import sync_playwright
STUB="""window.__soz=[];const Y={speak(u){if(u.volume===0)return;__soz.push(u.text);setTimeout(()=>{u.onstart&&u.onstart();setTimeout(()=>u.onend&&u.onend(),900)},50)},cancel(){},getVoices(){return[{name:'x',lang:'tr-TR'}]}};Object.defineProperty(window,'speechSynthesis',{value:Y,configurable:true});"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--autoplay-policy=no-user-gesture-required"]); s=b.new_context(viewport={"width":360,"height":780},device_scale_factor=1.5).new_page(); H=[]; s.on("pageerror",lambda e:H.append(str(e)))
    s.add_init_script(STUB); s.route("**/ses2.json*",lambda r:r.abort()); s.goto("http://127.0.0.1:8768/index.html"); s.evaluate("document.getElementById('git').click()"); t=time.time()
    while not s.evaluate("basladi") and time.time()-t<90: time.sleep(.3)
    s.evaluate("()=>{BEYIN.mesaj('Can','1');BEYIN.mesaj('Ece','2');BEYIN.mesaj('Ali','2')}"); s.evaluate("SORU.bas()"); q=s.evaluate("[SORU.i,SORU.s.s,SORU.s.d,SORU.s.c]"); print(q); time.sleep(3); s.screenshot(path="cikti/s1.png")
    c=s.evaluate("kat=>0","") if False else None
    cev=re.sub(r"\\b|\?|\(|\)","",q[2].split("|")[0]).replace("\\","")
    for a in ("Ece","Can","Yeni Kişi"): s.evaluate("([a,m])=>BEYIN.mesaj(a,m)",[a,"bence "+cev]); print(a,"→",s.evaluate("BEYIN.L[BEYIN.L.length-1].c")); time.sleep(.4)
    s.evaluate("([a,m])=>BEYIN.mesaj(a,m)",["Ece",cev]); print("tekrar →",s.evaluate("BEYIN.L[BEYIN.L.length-1].c")); time.sleep(2); s.screenshot(path="cikti/s2.png"); s.evaluate("()=>{SORU.bit=performance.now()+500}"); time.sleep(4); print("bitiş →",s.evaluate("BEYIN.L[BEYIN.L.length-1].c")); s.screenshot(path="cikti/s3.png"); print("SÖYLENEN:",*s.evaluate("__soz")[-9:],sep="\n- "); print("hata",H[:5])
