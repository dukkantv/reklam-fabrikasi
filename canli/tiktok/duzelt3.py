p='arac/sehir.js'; s=open('arac/sehir_v2.js',encoding='utf-8').read()
def d(a,b,n=1):
    global s; assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# --- kural: süre yok, şehir tamamen yıkılınca biter
d("const SURE=180;","const AYAR={yik:.30,ana:.07,top:.26,dalga:3.2};")
d("bit:0,yaz:","bit:0,fz:R()*9,esk:[100,100],es:{},trend:0,ff:0,ver:new Map(),yaz:")
d('yaz("SAVAŞ BAŞLADI!");S.soyle("basla2",3)}','yaz("SAVAŞ BAŞLADI!");YORUM.ac()}')
d(";if(b.ana)bitir(b.y>0?0:1)}",";const e=b.y>0?1:0;if(!bn.some(q=>q.can>0&&(q.y>0)==(e==1)))bitir(1-e);else YORUM.bina(e,b)}")
d("BEYIN.soyle(`Maç bitti, kazanan ${TK[G.tk[k]].ad}! Yeni maç birazdan başlıyor.`,\"bekle\")}","YORUM.kapat(k)}")
d("x:y*(ilk?6+R()*27:SX+2+R()*7),z","x:y*(ilk?6+R()*27:Math.max(SX+2,y*G.f[cl((z/GEN+.5)*LN|0,0,LN-1)]+19)+R()*7),z")
d("if(g.bit)v=(g.kz?-1:1)*9;g.f[l]=cl(g.f[l]+v*dt,-SX-46,SX+46)}","v+=AYAR.dalga*(Math.sin(g.t*.071+g.fz)+.8*Math.sin(g.t*.173+g.fz*3)+.5*Math.sin(g.t*.41+l*.5+g.fz));if(g.bit)v=(g.kz?-1:1)*9;g.f[l]=cl(g.f[l]+v*dt,-SX-64,SX+64)}")
d("Math.abs(b.z)<GEN/2+14){b.can-=dt*(b.ana?.16:.62)*","Math.abs(b.z)<GEN/2+19){b.can-=dt*(b.ana?AYAR.ana:AYAR.yik)*")
# uzun top atışı: arada bir şehre düşer; savaş uzadıkça sıklaşır (kilitlenmesin)
d("const z=(R()-.5)*GEN*.8,l=(z/GEN+.5)*LN|0;","if(R()<Math.min(.8,.10+g.t/900)){const H=bn.filter(b=>b.can>0&&(b.y>0)!=(k==1)),b=H.sort((a,b)=>Math.abs(a.x)-Math.abs(b.x))[R()*Math.min(9,H.length)|0];if(b){g.mr.push({x0:y*(SX+9),z0:(R()-.5)*50,x1:b.x,z1:b.z,t:0,k,b,u:1.7,az:AYAR.top});continue}}const z=(R()-.5)*GEN*.8,l=(z/GEN+.5)*LN|0;")
d("S.bum(1.2);if(m.b.can>0)yik(m.b);return 0}","S.bum(m.az?.8:1.2);if(m.b.can>0){m.b.can-=m.az?m.az*(m.b.ana?.3:1):9;if(m.b.can<=0)yik(m.b)}return 0}")
a=s.index("if((g.an-=dt)<0)"); b=s.index("/* ---------- drone")
s=s[:a]+"YORUM.bak(dt);SORU.bak(performance.now());if(g.bit&&g.t-g.bit>11)yeni()}\n"+s[b:]
d('P=V(f*.18+Math.cos(a)*r','P=V(f*.28+Math.cos(a)*r'); d('H=V(f*.18,0,5);hz=1.35}','H=V(f*.28,0,5);hz=1.35}else if(this.ad=="dus"){const q=this.o.y;P=V(q*(14+t*1.2),58-t*1.6,78-t*1.5);H=V(q*62,0,-4);hz=1.6}')
# --- sunucunun beyni
a=s.index("const BEYIN={"); b=s.index("window.BEYIN=BEYIN")
s=s[:a]+open('arac/beyin.js',encoding='utf-8').read()+s[b:]
d("window.oyun=()=>({G,canY,SAH,bn})","window.YORUM=YORUM;window.KON=KON;window.SORU=SORU;window.oyun=()=>({G,canY,SAH,bn,adim,yeni,AYAR,skor})")
d('const L=["1","2","selam","1","kim önde","2","nasıl oynanır","1"]','const L=["1","2","selam","1","nasılsın","kim önde","2","sence kim kazanır","Bursa\'dan selamlar","1","haha süper","nasıl oynanır"]')
d('const q=Math.max(0,SURE-G.t|0);$("sr").textContent="Maç sonu "+(q/60|0)+":"+String(q%60).padStart(2,"0")','const q=G.t|0;$("sr").textContent="Savaş "+(q/60|0)+":"+String(q%60).padStart(2,"0")')
d("S.basla();try{doc","S.basla();KON.ac();try{doc"); d("Promise.all([S.yukle(),","Promise.all([KON.yukle().then(()=>KON.klon||S.yukle()),")
d('$("ac").textContent=v?"Anahtarı değiştir":"Yorumları bağla"','$("dn").style.display=v?"":"none";$("ac").textContent=v?"Anahtarı değiştir":"Yorumları bağla"')
# --- anahtar denetimi: kaydedince dener, nedenini Türkçe söyler
d('$("kay").onclick=()=>{const a=$("an").value.trim();if(a)sakla("ss_an",a);sakla("ss_ku",$("ku").value.trim().replace(/^@/,""));$("an").value="";$("kt").style.display="none";goster()};',
 """const temiz=a=>a.replace(/^.*apiKey=/i,"").replace(/[\\s\\u200b-\\u200f\\ufeff"'`<>]/g,"");const soy=m=>$("dm").textContent=m;let dw=null;
const dns=(ku,an)=>new Promise(coz=>{let bit=0,w;const son=(k,r="")=>{if(bit)return;bit=1;clearTimeout(t);coz([k,String(r).split(an).join("***").slice(0,160)]);try{w.close()}catch{}},t=setTimeout(()=>son(-1),15000);try{w=dw=new WebSocket(`wss://ws.eulerstream.com?uniqueId=${encodeURIComponent(ku)}&apiKey=${encodeURIComponent(an)}`)}catch{return son(-2)}w.onmessage=()=>son(1);w.onclose=e=>son(e.code,e.reason)});
async function dene(ku,an){soy("Deneniyor, bekle...");$("dn").disabled=true;const [k,r]=await dns(ku,an),iyi=[1,4404,4005];let m;
 if(k==1)m="Her şey DOĞRU, yayına bağlandı. BAŞLAT'a basabilirsin.";else if(iyi.includes(k))m="Anahtar DOĞRU. Yayın şu an kapalı, açınca yorumlar bağlanır.";
 else if(k==-1||k==1006)m="Servise ulaşılamadı. İnterneti kontrol edip yeniden dene.";
 else{const [k2,r2]=await dns("tv_asahi_news",an);m=iyi.includes(k2)?`Anahtar DOĞRU ama "${ku}" kullanıcı adı kabul edilmedi. TikTok profilindeki @ işaretinden sonraki adı aynen yaz.`:`Anahtar kabul edilmedi. Rapor: ${k}/${k2}, ${an.length} karakter, tür ${/^[0-9a-f]+$/i.test(an)?"A":/^[a-z]+_/i.test(an)?"B":"C"}, ayrık ${(an.match(/[^0-9a-f]/gi)||[]).length}, büyük ${(an.match(/[A-Z]/g)||[]).length}, işaret ${(an.match(/[^0-9a-z]/gi)||[]).length}.`;const n=r||r2;if(n)m+=" Servisin notu: "+n}
 soy(m);$("dn").disabled=false}
$("dn").onclick=()=>{const a=oku("ss_an");a?dene($("ku").value.trim().replace(/^@/,"")||"81ilturnuvasi",a):soy("Önce anahtarı kaydet.")};
$("kay").onclick=()=>{const h=$("an").value,a=temiz(h),ku=$("ku").value.trim().replace(/^@/,"");sakla("ss_ku",ku);if(h&&(/[*•…]|\\.\\.\\./.test(a)||/[^\\x21-\\x7e]/.test(a)))return soy("Bu, anahtarın yıldızlı ya da kısaltılmış hâli. Tamamı gerekiyor: yeni anahtar oluşturup kopyala simgesine dokun.");if(h&&a.length<16)return soy(`Bu yazı çok kısa (${a.length} karakter), anahtar olamaz. Anahtarın adını kopyalamış olabilirsin.`);if(a)sakla("ss_an",a);$("an").value="";const v=oku("ss_an");if(!v)return soy("Önce anahtarı yapıştır.");$("ac").textContent="Anahtarı değiştir";$("dn").style.display="";dene(ku||"81ilturnuvasi",v)};""")
d('w.onopen=()=>durum("CANLI MESAJLAR");','let tn=0;w.onopen=()=>{};')
d('w.onmessage=e=>{let d;try{d=JSON.parse(e.data)}catch{return}','w.onmessage=async e=>{let d;try{d=JSON.parse(typeof e.data=="string"?e.data:await new Response(e.data).text());if(!tn){tn=1;durum("CANLI MESAJLAR")}}catch{if(!tn)durum("MESAJ BİÇİMİ FARKLI");return}')
d('$("git").onclick=async()=>{','$("git").onclick=async()=>{try{dw&&dw.close()}catch{}')
open(p,'w',encoding='utf-8').write(s)
h=open('arac/sehir.html',encoding='utf-8').read()
h=h.replace('sehir.js?v=9','sehir.js?v=10').replace('sunucu.js?v=2','sunucu.js?v=3')
if 'id="alt"' not in h:
    h=h.replace('<canvas id="u"></canvas></div>','<canvas id="u"></canvas><div id="alt"></div></div>').replace('#msj{height','#alt{position:absolute;left:8px;right:8px;bottom:40px;text-align:center;font:800 17px/1.25 Roboto,system-ui,sans-serif;color:#fff;opacity:0;transition:opacity .2s;pointer-events:none}#alt span{background:rgba(8,9,20,.78);border-radius:8px;padding:4px 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone}\n#msj{height',1)
open('arac/sehir.html','w',encoding='utf-8').write(h)
