/* Canlı yayın uzmanının ortak beyni: üç oyunun sayfası da bunu kullanır (28 Ara 2026).
   Defter: sunucu ne söyleyince sohbet canlandı, ölçer; işe yarayan sözü ve türü daha sık seçtirir. Bir oyunda öğrenilen ötekilere de geçer (aynı telefon).
   Bulut açılınca (BULUT dolu) dersler bütün yayınlarla ortaklaşır ve hazır sözü olmayan mesajlara doğaçlama cevap gelir. Kişi adı ve mesaj metni saklanmaz. */
const UZ=(()=>{const BULUT="https://canli-beyin.dukkan-tvstudio.workers.dev",G=75e3,GEC=12e3,oku=(k,v)=>{try{return JSON.parse(localStorage.getItem(k))||v}catch{return v}},yaz=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}},sin=(x,a,b)=>x<a?a:x>b?b:x;
 /* oyunların söz türleri → ortak ad (YouTube yayınıyla aynı) */
 const AD={muhabbet:"sohbet",hediyeiste:"hediye",begeniiste:"begeni",lbeg:"begeni",hatirlat:"hatirla",sessiz:"davet",davet:"davet",lsec:"davet",lgel:"davet",lnas:"davet",lbek:"merak",kapisma:"merak"};
 const U={oyun:"",D:oku("uz_ders",{tur:{},soz:{}}),H:[],M:[],I:[],K:new Set(),turler:{},n:{cevapsiz:0,akil:0},bas:0,son:[],canli:0,
  ac(oyun){this.oyun=oyun;this.bas=performance.now();this.id=Math.random().toString(36).slice(2,10);this.D.tur=this.D.tur||{};this.D.soz=this.D.soz||{};if(BULUT)fetch(BULUT+"/ders").then(r=>r.json()).then(d=>{for(const a of ["tur","soz"])for(const k in d[a]||{})if(d[a][k].n>=1)this.D[a][k]=d[a][k]}).catch(()=>{});setInterval(()=>this.olc(),3e4)},
  tur:g=>AD[g]||g,
  w(k){const v=this.D.soz[k];return v?sin(v.w,.3,2.5):1},
  wt(g){const v=this.D.tur[AD[g]||g];return v?sin(v.w,.35,2.2):1},
  /* ağırlığa göre söz seç */
  sec(L){let r=Math.random()*L.reduce((a,k)=>a+this.w(k),0);for(const k of L)if((r-=this.w(k))<=0)return k;return L[L.length-1]},
  hamle(g,k){this.H.push({t:performance.now(),g:AD[g]||g,k});if(this.H.length>400)this.H.shift()},
  mesaj(ad,t){const z=performance.now();this.M.push(z);if(this.M.length>6000)this.M.splice(0,2000);this.K.add(ad);if(t)this.turler[t]=(this.turler[t]||0)+1},
  izleyen(n){if(n>=0){this.canli=1;this.I.push([performance.now(),+n]);if(this.I.length>3000)this.I.splice(0,1000)}},
  _s(a,b){let n=0;for(const t of this.M)if(t>=a&&t<b)n++;return n},_i(t){let n=null;for(const [x,v] of this.I){if(x>t)break;n=v}return n},
  /* hamleden sonraki 75 sn'de mesaj öncekine göre ne oldu, izleyici kaldı mı; yalnız gerçek yayında öğrenir */
  olc(){const z=performance.now(),B={tur:{},soz:{}};let v=0;if(this.deneme||!this.K.size)return 0;const ort=this.M.length/Math.max(1,z-this.bas)*G;for(const h of this.H){if(h.o||h.t+GEC+G+3e4>z)continue;h.o=1;if(h.t-this.bas<G)continue;const on=this._s(h.t-G,h.t),so=this._s(h.t+GEC,h.t+GEC+G),a=this._i(h.t),b=this._i(h.t+15e4);const e=sin((so-on)/(1+Math.max(on,ort))+(a&&b!=null?1.5*(b-a)/Math.max(3,a):0),-1.5,1.5);v++;for(const [t,k] of [["tur",h.g],["soz",h.k]])if(k){const q=B[t][k]||(B[t][k]=[0,0]);q[0]+=e;q[1]++}}
   if(!v)return 0;for(const a in B)for(const k in B[a]){const q=B[a][k],d=this.D[a][k]||(this.D[a][k]={w:1,n:0,e:0}),n=d.n*.97;d.e=+((d.e*n+q[0])/(n+q[1])).toFixed(3);d.n=+Math.min(400,n+q[1]).toFixed(2);d.w=+sin(1+d.e*d.n/(d.n+8),.4,2).toFixed(3)}yaz("uz_ders",this.D);
   if(BULUT){const s=this.I.map(x=>x[1]);fetch(BULUT+"/ders",{method:"POST",keepalive:true,headers:{"content-type":"application/json"},body:JSON.stringify({oyun:this.oyun,platform:"tiktok",...B,yayin:{id:this.id,dk:(z-this.bas)/6e4,ort:s.length?s.reduce((a,b)=>a+b,0)/s.length:0,tepe:Math.max(0,...s),mesaj:this.M.length,kisi:this.K.size,cevapsiz:this.n.cevapsiz,akil:this.n.akil,turler:this.turler}})}).catch(()=>{})}return v},
  /* doğaçlama: hazır sözün tutmadığı mesaj → özel cevap ("" gelirse hazır söz kalır) */
  bek:0,async sor(mesaj,durum,sehir,once){if(!BULUT||this.deneme||mesaj.trim().length<6||this.bek>2||!/\p{L}{3}/u.test(mesaj))return "";this.bek++;try{const r=await fetch(BULUT+"/akil",{method:"POST",signal:AbortSignal.timeout(9000),headers:{"content-type":"application/json"},body:JSON.stringify({oyun:this.oyun,mesaj,durum,sehir,once,son:this.son.slice(-6)})}),j=await r.json();if(j.cevap){this.n.akil++;this.son.push(j.cevap);if(this.son.length>12)this.son.shift();return j.cevap}return j.gec?"O konu bu masanın konusu değil, biz oyunumuza dönelim!":""}catch{return ""}finally{this.bek--}}};
 return U})();
