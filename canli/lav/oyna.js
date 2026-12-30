/* ---------- yayıncı oynar (29 Ara 2026) ----------
   Kendi kendine akan oyunu TikTok "kopya içerik" sayıyordu. Burada karakteri gerçekten yayıncı yürütür: joystick + ZIPLA.
   Yapay sunucu, hazır ses ve deneme mesajı yoktur. Eski hâl: ?izle */
const BEN=Object.assign(kisiYap("YAYINCI",false),{can:3,altin:0,yerde:0,ko:0,zb:0,ser:0,bk:.5,oto:0,rek:0,bit:0});BEN.rk={g:0xffc21a,p:0x7a1420,t:0xe2ab80,s:0x2a1a12};
const JOY={x:0,z:0,id:null,t:{}},ALT=[],TOP=[];let altM,topM,halka=[],altS=0,topS=2.5;const ATS=new Map();
const herkes=()=>OYNA?[BEN,...KL]:KL;
function oynaHazir(){if(!OYNA)return;document.body.classList.add("oyna");SURE.soru=20;ayM=false;/* 30 Ara 2026: kendi içinde dönen müzik "kopya içerik" şüphesi doğurabilir; efektler açık */KON.de=()=>{};KON.sira=async()=>{};SN.tepki=()=>{};SN.ciz=()=>{};UZ.sor=async()=>null;$("kr").textContent="Yayıncıyı geçebilir misin?";if(deneme&&!oku("ss_an"))$("dm").textContent="Yorumlar bağlı değil. Tek başına deneyebilirsin; yayından önce \"Yorumları bağla\"ya dokun.";
 KON.yukle=async()=>{RP=await fetch("replik.json?v=15").then(r=>r.json());RP.ad.forEach((a,i)=>ADI.set(kat(a),i))};
 BEYIN.son_=function(ad,m,h,p,ek,yeni){this.L.push({ad,m,c:ek||"",k:KS.get(ad)?.s??-1});this.L=this.L.slice(-7);this.ciz();return this.L[this.L.length-1]};
 const es=BEYIN.mesaj;BEYIN.mesaj=function(ad,m,...q){es.call(this,ad,m,...q);const a=String(ad).slice(0,18);if(/\bates\b/.test(kat(String(m||"")))&&!KOTU.test(m)&&!KOTU.test(a)&&G.asama=="soru"&&G.t-(ATS.get(a)??-99)>8){ATS.set(a,G.t);topAt(BEN.p.x,BEN.p.z,a);const e=this.L[this.L.length-1];if(e&&e.ad==a){e.c="Ateş topun yolda!";this.ciz()}}};
 if(oku("ss_an")){const k=$("akp");k.style.display="";k.onclick=async()=>{try{await navigator.clipboard.writeText(oku("ss_an"));k.textContent="Kopyalandı, oyunda yapıştır"}catch{k.textContent="Kopyalanamadı"}}}
 try{BEN.rek=+localStorage.getItem("lk_rekor")||0}catch{}
 const j=$("joy"),i=$("jt"),n=e=>{const b=j.getBoundingClientRect(),r=b.width/2;let x=(e.clientX-b.left-r)/r,y=(e.clientY-b.top-r)/r;const u=Math.hypot(x,y);if(u>1){x/=u;y/=u}JOY.x=u<.16?0:x;JOY.z=u<.16?0:y;i.style.transform=`translate(${x*r*.55}px,${y*r*.55}px)`},b=e=>{if(e.pointerId!==JOY.id)return;JOY.id=null;JOY.x=JOY.z=0;i.style.transform=""};
 j.onpointerdown=e=>{e.preventDefault();JOY.id=e.pointerId;j.setPointerCapture(e.pointerId);n(e)};j.onpointermove=e=>e.pointerId===JOY.id&&n(e);j.onpointerup=j.onpointercancel=b;$("zp").onpointerdown=e=>{e.preventDefault();BEN.zb=.16};
 for(const q of ["keydown","keyup"])addEventListener(q,e=>{if(e.target.tagName=="INPUT")return;JOY.t[e.code]=q=="keydown";if(e.code=="Space"&&q=="keydown"&&!e.repeat&&basladi){e.preventDefault();BEN.zb=.16}})}
function oynaKur(){if(!OYNA)return;const g=new T.CylinderGeometry(.42,.42,.12,20);g.rotateX(1.5708);altM=new T.InstancedMesh(g,new T.MeshStandardMaterial({color:0xffc21a,metalness:.35,roughness:.3,emissive:0xff9a00,emissiveIntensity:.55}),8);altM.frustumCulled=false;altM.count=0;altM.castShadow=true;sc.add(altM);
 topM=new T.InstancedMesh(new T.IcosahedronGeometry(.55,1),new T.MeshBasicMaterial({color:0xffa030}),14);topM.frustumCulled=false;topM.count=0;sc.add(topM);
 const hg=new T.RingGeometry(.95,1.25,36);hg.rotateX(-1.5708);for(let i=0;i<14;i++){const m=new T.Mesh(hg,new T.MeshBasicMaterial({color:0xfff04a,transparent:true,depthWrite:false}));m.visible=false;sc.add(m);halka.push(m)}sc.fog.near=36;sc.fog.far=82}
const topAt=(x,z,ad="")=>{if(TOP.length>=14||G.asama!="soru")return;const k=x<0?0:1;TOP.push({x:cl(x,k?1.2:-9,k?9:-1.2),z:cl(z,-2.8,2.8),t:0,ad})};
const saglam=z=>!z.kir&&z.gel>.93;
/* ayağın altındaki yükseklik; boşluksa null */
function altY(x,z){for(let k=0;k<2;k++){const m=zemin[k];if(saglam(m)&&Math.abs(x-m.cx)<PW/2+.12&&Math.abs(z)<PD/2+.12)return 0}return null}
const cikU=(x,z)=>saglam(sahan)&&Math.abs(x)<7.9&&Math.abs(z-LEDZ)<1.75;
function benTur(){Object.assign(BEN,{can:3,altin:0,tp:0,seri:0,hal:"yok",bk:.6,oto:0,bek:0,bit:0,ser:0});ALT.length=TOP.length=0}
function benOldu(){sicra(BEN.p.x,BEN.p.z,26,9);duman(BEN.p.x,lavY+.6,BEN.p.z,2.6);S.cos(1);S.efekt("ele");G.sars=.8;BEN.hal="yok";BEN.seri=0;BEN.bek=0;BEN.bk=1.1;BEN.can--;if(BEN.can<=0){BEN.bit=1;ALT.length=TOP.length=0;turBitir(1)}else yaz(`LAVA DÜŞTÜN! ${BEN.can} CAN KALDI`,2.2)}
function benAdim(dt){if(!OYNA)return;const k=BEN,A=G.asama,t=JOY.t;topAdim(dt);altAdim(dt);if(k.bit)return;
 if(k.hal=="yok"){k.bk-=dt;if(k.bk<=0&&saglam(sahan)){k.p.set(ara(-3,3),12,LEDZ);k.v.set(0,0,0);k.rt=[0,0];k.hal="zip";k.yerde=0;k.oto=0}return}
 if(k.oto){kisiAdim(k,dt);if(k.hal=="dur"){k.oto=0;k.yerde=1;k.v.set(0,0,0)}return}
 if(A=="cvp"&&G.at>1.35&&k.yerde&&k.p.y<LEDY-.5){zipla(k,cl(k.p.x,-6,6),LEDY,LEDZ+.2,.85,3.2);k.oto=1;k.yerde=0;return}
 k.faz+=dt;k.ser=Math.max(0,k.ser-dt);k.zb=Math.max(0,k.zb-dt);k.ko=k.yerde?.11:Math.max(0,k.ko-dt);k.ez=Math.max(0,(k.ez||0)-dt*4);
 let x=JOY.x+(t.ArrowRight||t.KeyD?1:0)-(t.ArrowLeft||t.KeyA?1:0),z=JOY.z+(t.ArrowDown||t.KeyS?1:0)-(t.ArrowUp||t.KeyW?1:0);const u=Math.hypot(x,z);if(u>1){x/=u;z/=u}if(k.ser>0)x=z=0;
 const e=Math.min(1,dt*(k.ser>0?2:!k.yerde?5.5:G.oz=="buz"?2.4:14));k.v.x+=(x*7.4-k.v.x)*e;k.v.z+=(z*7.4-k.v.z)*e;k.yu=k.yerde&&u>.15&&k.ser<=0;if(u>.15&&k.ser<=0)k.yh=Math.atan2(x,z);
 if(k.zb>0&&k.ko>0&&k.ser<=0){k.v.y=11.6;k.zb=k.ko=0;k.yerde=0;S.nota(420,S.ac.currentTime,.12,.2,"square");toz(k.p.x,k.p.y,k.p.z,4,.8,1.5,[.6,.5,.5])}
 k.v.y-=26*dt;const y0=k.p.y;k.p.addScaledVector(k.v,dt);k.p.x=cl(k.p.x,-9.1,9.1);k.p.z=cl(k.p.z,-8.8,3.1);
 let y=cikU(k.p.x,k.p.z)?LEDY:altY(k.p.x,k.p.z);const vard=k.yerde;k.yerde=0;if(y!=null&&k.v.y<=0&&y0>=y-.3&&k.p.y<=y){k.p.y=y;if(!vard&&k.v.y<-6){k.ez=1;toz(k.p.x,y,k.p.z,4,.9,1.6,[.5,.42,.44])}k.v.y=0;k.yerde=1}
 k.hal=k.yerde?"dur":k.p.y<-1.5?"dus":"zip";if(k.hal=="dus"){k.rt[0]+=dt*3}else k.rt[0]=k.rt[1]=0;if(k.ser>0)k.rt[1]=Math.sin(k.faz*30)*.18;
 let d=(k.yh||0)-k.yaw;d=Math.atan2(Math.sin(d),Math.cos(d));k.yaw+=d*Math.min(1,dt*14);
 if(k.p.y<lavY-.2)return benOldu();
 if(k.bek&&A=="dus"&&G.at>1.9&&k.yerde){k.bek=0;const p=G.oz=="fin"?2:1;k.seri++;k.tp+=p;k.puan+=p;S.efekt("guc");yaz(k.seri>2?`KURTULDUN! ${k.seri} SERİ`:"KURTULDUN!",2.2)}}
function altAdim(dt){if(G.asama=="soru"&&!BEN.bit){altS-=dt;if(altS<=0&&ALT.length<6&&saglam(zemin[0])){altS=ara(.7,1.5);const k=R()<.5?-1:1;ALT.push({x:k*PX+ara(-3.6,3.6),z:ara(-2.7,2.7),t:0})}}else if(G.asama!="bek")ALT.length=0;
 for(let i=ALT.length-1;i>=0;i--){const a=ALT[i];a.t+=dt;if(BEN.hal!="yok"&&Math.hypot(a.x-BEN.p.x,a.z-BEN.p.z)<1.05&&BEN.p.y<1.7&&BEN.p.y>-.6){ALT.splice(i,1);BEN.altin++;const t=S.ac.currentTime;S.nota(988,t,.08,.22,"square");S.nota(1319,t+.07,.16,.22,"square");for(let j=0;j<8;j++)G.pr.push({x:a.x,y:.9,z:a.z,vx:ara(-3,3),vy:ara(1,5),vz:ara(-3,3),b:.22,o:.5,t:0,r:[1,.8,.2],a:3,g:-9});if(BEN.altin%20==0&&BEN.can<3){BEN.can++;yaz("+1 CAN!",2)}}}
 altM.count=ALT.length;ALT.forEach((a,i)=>{M4.compose(VV.set(a.x,.85+Math.sin(a.t*3)*.12,a.z),Q4.setFromEuler(E4.set(0,a.t*3.4,0)),B1);altM.setMatrixAt(i,M4)});altM.instanceMatrix.needsUpdate=true}
function topAdim(dt){if(G.asama=="soru"&&!BEN.bit&&G.at>2&&SURE.soru-G.at>1.6){topS-=dt;if(topS<=0){topS=ara(.75,1.25)*Math.max(1.3,3.7-kat_*.24);if(R()<.55&&BEN.hal!="yok"&&BEN.p.z>-4)topAt(BEN.p.x+BEN.v.x*.5,BEN.p.z+BEN.v.z*.4);else{const k=R()<.5?-1:1;topAt(k*PX+ara(-3.8,3.8),ara(-2.8,2.8))}}}
 for(let i=TOP.length-1;i>=0;i--){const m=TOP[i];m.t+=dt/1.35;if(m.t<1){if(R()<dt*40)ates(m.x,17*(1-m.t)+.6,m.z,2,.9,2,.35);continue}TOP.splice(i,1);ates(m.x,.35,m.z,13,1.1,7,.45);S.bum(.3);G.sars=Math.max(G.sars,.28);
  const x=BEN.p.x-m.x,z=BEN.p.z-m.z,u=Math.hypot(x,z);if(BEN.hal!="yok"&&!BEN.oto&&u<1.45&&BEN.p.y<1.3&&BEN.p.y>-1){const a=u>.1?u:1;BEN.v.set(x/a*6.5,6.5,z/a*6.5);BEN.yerde=0;BEN.ko=0;BEN.ser=.75;BEN.altin=Math.max(0,BEN.altin-2);G.sars=.7;S.efekt("ele");yaz(m.ad?`${m.ad.toLocaleUpperCase("tr").slice(0,12)} SENİ VURDU!`:"VURULDUN! -2 ALTIN",1.6)}}
 topM.count=TOP.length;halka.forEach((h,i)=>{const m=TOP[i];h.visible=!!m;if(m){h.position.set(m.x,.06,m.z);h.scale.setScalar(1.5-.5*m.t);h.material.opacity=.45+.5*Math.abs(Math.sin(m.t*14))}});TOP.forEach((m,i)=>{M4.compose(VV.set(m.x,17*(1-m.t)+.5,m.z),Q4.setFromEuler(E4.set(m.t*9,m.t*7,0)),B1);topM.setMatrixAt(i,M4)});topM.instanceMatrix.needsUpdate=true}
let ustS="";function oynaUst(){if(!OYNA)return;const n=[0,0];for(const k of KL)if(!k.kuk&&k.s>=0&&k.hal!="yok"&&k.hal!="dus")n[k.s]++;for(let k=0;k<2;k++){const e=$("s"+k).firstChild,m=(k?"SAĞ":"SOL")+(n[k]?` · ${n[k]} kişi`:"");if(e.textContent!=m)e.textContent=m}
 const s=`<b>${Math.max(1,kat_)}/${TUR}<small>KAT</small></b><b class="cn">${"<i></i>".repeat(Math.max(0,BEN.can))}${"<i class='bo'></i>".repeat(Math.max(0,3-BEN.can))}<small>CAN</small></b><b>${BEN.altin}<small>ALTIN</small></b><b>${BEN.tp}<small>PUAN</small></b><em>${new Date().toLocaleTimeString("tr-TR")}</em>`;if(s!=ustS)$("ust").innerHTML=ustS=s;if(deneme)$("bsy").textContent="SOHBET";
 const L=herkes().filter(k=>k===BEN||!k.kuk&&k.puan).sort((a,b)=>b.puan-a.puan).slice(0,2);$("sr").textContent=L.map((k,i)=>`${i+1}. ${k.ad.slice(0,10)}: ${k.puan}`).join("   ")}
