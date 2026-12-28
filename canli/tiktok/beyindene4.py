import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--autoplay-policy=no-user-gesture-required"]); s=b.new_context(viewport={"width":360,"height":780},device_scale_factor=1.5).new_page(); H=[]; s.on("pageerror",lambda e:H.append(str(e))); s.on("console",lambda m:m.type=="error" and H.append(m.text))
    s.goto("http://127.0.0.1:8768/index.html"); s.evaluate("localStorage.setItem('ss_defter',JSON.stringify({Fatma:{n:2,t:Date.now()-864e5}}))"); s.reload(); s.evaluate("document.getElementById('git').click()")
    t=time.time()
    while not s.evaluate("basladi") and time.time()-t<90: time.sleep(.3)
    M=[["Fatma","1"],["Can","Trabzon'dan selamlar"],["Ece","Bursa"],["Ali","beni hatırla"],["Ali","2"],["Mehmet","nasılsın"],["Zeynep","rizeliyim abi"],["Ali","beni unut"]]
    for a,m in M: s.evaluate("([a,m])=>BEYIN.mesaj(a,m)",[a,m]); print(a,"|",m,"→",s.evaluate("BEYIN.L[BEYIN.L.length-1].c")); time.sleep(.15)
    for n in (1,20,120): s.evaluate("n=>BEYIN.mesaj('Kaan','','hediye',n)",n); print("hediye",n,"→",s.evaluate("BEYIN.L[BEYIN.L.length-1].c"))
    for i in range(9): s.evaluate("()=>BEYIN.mesaj('Ece','1')")
    print("9. mesaj →",s.evaluate("BEYIN.L[BEYIN.L.length-1].c")); print("defter",s.evaluate("localStorage.getItem('ss_defter')")); print("hata",H[:5]); time.sleep(12); s.screenshot(path="cikti/b4.png")
