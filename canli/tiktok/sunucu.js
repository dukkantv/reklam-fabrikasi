/* Yapay zekâ sunucu: önceden çizilmiş katmanları telefonda canlandırır; ağzı klon sesin kendisi oynatır */
const SN={hz:0,bak:{yaw:0,pit:0,rol:0,tx:0,ty:0},hed:{yaw:0,pit:0,rol:0,tx:0,ty:0},v:{yaw:0,pit:0,rol:0,tx:0,ty:0},zar:null,z0:0,agw:new Float32Array(9),kirp:1.5,kt:0,hal:"",halB:0,hedT:0,fl:0,flR:[1,.2,.15],en:0,enY:0,gs:0,gi:-1,
 async yukle(k){const J=await fetch(k+"sunucu.json?v=3").then(r=>r.json()),im=u=>fetch(k+u+"?v=3").then(r=>r.blob()).then(b=>createImageBitmap(b,{premultiplyAlpha:"premultiply",colorSpaceConversion:"none"}));const [a,b,c,d,e,f]=await Promise.all(["arka.webp","adam.webp","mik.webp","derin.png","agiz.webp","goz.webp"].map(im));SN.J=J;SN.im=[a,b,c,d,e,f];return SN},
 kur(cv){const g=cv.getContext("webgl",{alpha:false,antialias:false,preserveDrawingBuffer:true,powerPreference:"low-power"});if(!g)return false;const J=SN.J,pr=g.createProgram(),sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw g.getShaderInfoLog(o);g.attachShader(pr,o)};
  sh(g.VERTEX_SHADER,"attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}");
  sh(g.FRAGMENT_SHADER,`precision highp float;varying vec2 v;uniform sampler2D A,B,C,D,E,F;uniform vec2 S;uniform vec4 ab,gb;uniform vec2 ah,gh;uniform vec3 ai,aw;uniform vec2 gi;uniform vec4 bas;uniform vec3 don;uniform vec4 gov;uniform vec4 fl;uniform float en,neon,kz;uniform vec2 piv,mk;
  vec4 hucre(sampler2D T,vec2 q,float i,vec2 n){vec2 c=vec2(mod(i,n.x),floor(i/n.x+.001));return texture2D(T,(c+clamp(q,.006,.994))/n);}
  float kenar(vec2 q,vec2 w){vec2 a=smoothstep(vec2(0.),w,q)*smoothstep(vec2(0.),w,1.-q);return a.x*a.y;}
  void main(){vec2 p=v*S;
   vec2 o=vec2(540.,640.);vec2 pb=p-vec2(gov.x*.25,0.);vec3 z=texture2D(A,(pb-S*.5)/1.02/S+.5).rgb;z*=1.+neon;z+=z*fl.rgb*fl.a*2.2;
   vec2 q=o+(p-o)/(1.+gov.z);q-=vec2(gov.x*(1.-q.y/S.y*.65),gov.y);
   vec3 d=texture2D(D,q/S).rgb;
   for(int i=0;i<2;i++){vec2 r=q;float m=d.g;vec2 c=piv;r-=bas.xy*m;float a=-don.z*m;r=c+mat2(cos(a),sin(a),-sin(a),cos(a))*(r-c);float dz=(d.r-.4286)*kz;r.x-=don.x*dz*m;r.y-=don.y*dz*m;r.y-=bas.w*d.b*sin((q.y-piv.y+24.)*.004);vec3 e=texture2D(D,r/S).rgb;d=vec3(e.r,mix(d.g,e.g,.5),e.b);if(i==1)q=r;}
   vec4 k=texture2D(B,q/S);
   vec2 u=(q-ab.xy)/(ab.zw-ab.xy);if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec4 t=hucre(E,u,ai.x,ah)*aw.x+hucre(E,u,ai.y,ah)*aw.y+hucre(E,u,ai.z,ah)*aw.z;k=mix(k,t,kenar(u,vec2(.10,.11))*(aw.x+aw.y+aw.z>0.?1.:0.));}
   u=(q-gb.xy)/(gb.zw-gb.xy);if(gi.y>.001&&u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){k=mix(k,hucre(F,u,gi.x,gh),gi.y*kenar(u,vec2(.14,.12)));}
   k.rgb*=1.10+.10*en;k.rgb+=k.rgb*fl.rgb*fl.a*.9;
   vec3 c=z*(1.-k.a)+k.rgb;vec2 pm=p-gov.xy*.0;vec4 m=texture2D(C,pm/S);c=c*(1.-m.a)+m.rgb;
   vec2 h=(p-mk)/vec2(1.,.62);c+=vec3(1.,.62,.16)*exp(-dot(h,h)/2600.)*(.04+.55*en);
   c*=1.-.24*smoothstep(.46,1.05,length((v-.5)*vec2(1.05,.92))*1.25);
   gl_FragColor=vec4(c,1.);}`);
  g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))throw g.getProgramInfoLog(pr);g.useProgram(pr);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(pr,"a");g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
  g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);SN.im.forEach((b,i)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,g.createTexture());g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,b);for(const [k,w] of [[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,w);g.uniform1i(g.getUniformLocation(pr,"ABCDEF"[i]),i)});
  const U={};SN.u=(n,...x)=>{const q=U[n]||(U[n]=g.getUniformLocation(pr,n));g["uniform"+x.length+"f"](q,...x)};SN.g=g;SN.cv=cv;SN.u("S",J.W,J.H);SN.u("ab",...J.AB);SN.u("gb",...J.GB);SN.u("ah",J.ag[2],J.ag[3]);SN.u("gh",J.gz[2],J.gz[3]);SN.u("piv",540,J.agz[1]+102);SN.u("mk",...J.halka);SN.u("kz",J.kz);return true},
 /* sesten ağız: 60'ta bir saniyelik dilimlerde şiddet ve ünlü rengi */
 coz(b){const x=b.getChannelData(0),sr=b.sampleRate,h=sr/60,N=1024,n=Math.ceil(x.length/h),FR=[260,360,470,600,760,940,1200,1500,1850,2200,2600,3000],R=new Float32Array(n),W=[];let pk=1e-5;const w=Float32Array.from({length:N},(_,i)=>.5-.5*Math.cos(6.2832*i/N));
  for(let k=0;k<n;k++){const s=Math.max(0,Math.min(x.length-N,(k*h-N/2+h/2)|0));let e=0;for(let i=0;i<N;i++){const q=(x[s+i]||0);e+=q*q}R[k]=Math.sqrt(e/N);pk=Math.max(pk,R[k]);const E=FR.map(f=>{const c=2*Math.cos(6.2832*f/sr);let a=0,b_=0;for(let i=0;i<N;i++){const t=(x[s+i]||0)*w[i]+c*a-b_;b_=a;a=t}return Math.sqrt(Math.max(0,a*a+b_*b_-c*a*b_))});W.push(E)}
  const o=new Float32Array(n),t=new Float32Array(n),hf=[],fr=[],V=[];for(let k=0;k<n;k++){const E=W[k],al=E[0]+E[1]+E[2],or=E[3]+E[4]+E[5]+E[6],yu=E[8]+E[9]+E[10]+E[11];hf.push(yu/(al+or+yu+1e-6));fr.push(or/(al+or+1e-6));const v=Math.min(1,Math.max(0,(R[k]/pk-.07)/.62));V.push(v);o[k]=Math.min(1,v**.75*(.50+.85*fr[k]))}
  const yz=(L,q)=>{const Q=L.filter((_,k)=>V[k]>.12).sort((a,b)=>a-b);return Q.length?Q[Math.min(Q.length-1,Q.length*q|0)]:0},h7=yz(hf,.72),h3=yz(hf,.34),f5=yz(fr,.52),T0=hf.map((h_,k)=>h_>=h7?1:h_<=h3&&fr[k]<=f5?-1:0);for(let k=0;k<n;k++){let q=0;for(let j=-3;j<=3;j++)q+=T0[Math.max(0,Math.min(n-1,k+j))];t[k]=q>=3?1:q<=-3?-1:0}
  const O=new Float32Array(n);for(let k=0;k<n;k++){const a=o[Math.max(0,k-1)],b1=o[k],c=o[Math.min(n-1,k+1)];O[k]=.25*a+.5*b1+.25*c}return{o:O,t,n}},
 konus(b,ms){SN.zar=SN.coz(b);SN.z0=ms},
 tepki(h,s=1.4){SN.hal=h;SN.halB=SN.hz+s;if(h=="sok"){SN.fl=.72;SN.flR=[1,.12,.10];SN.hed.pit=-.055;SN.hed.ty=-5;SN.hedT=SN.hz+.7}if(h=="guc"){SN.fl=.30;SN.flR=[1,.72,.15];SN.hed.pit=.05;SN.hedT=SN.hz+.8}if(h=="bak"){SN.hed.pit=.075;SN.hed.yaw=(Math.random()-.5)*.10;SN.hedT=SN.hz+1.0}},
 ciz(ms,dt){if(!SN.g)return;const s=ms/1000,r=Math.random;SN.hz=s;const Z=SN.zar;let o=0,t=0;if(Z){const k=((ms-SN.z0)/1000*60);if(k>=0&&k<Z.n){o=Z.o[k|0];t=Z.t[k|0]}else if(k>=Z.n)SN.zar=null}
  const kon=!!SN.zar;SN.en+=(o-SN.en)*Math.min(1,dt*18);SN.enY+=(o-SN.enY)*Math.min(1,dt*3);
  const H=new Float32Array(9),kar=(i,j,w)=>{H[i]+=1-w;H[j]+=w};if(t==1){const q=o*2.1;q<1?kar(0,5,q):kar(5,6,Math.min(1,q-1))}else if(t==-1){const q=o*2.1;q<1?kar(0,7,q):kar(7,8,Math.min(1,q-1))}else{const q=Math.min(3.999,o*4.2),i=q|0;kar(i,i+1,q-i)}
  const al=1-Math.exp(-dt*34);for(let i=0;i<9;i++)SN.agw[i]+=(H[i]-SN.agw[i])*al;const I=[...SN.agw.keys()].sort((a,b)=>SN.agw[b]-SN.agw[a]).slice(0,3),T=I.reduce((a,i)=>a+SN.agw[i],0)||1;
  if(s>SN.hedT){const g=kon?1:.62;SN.hedT=s+(kon?.35+r()*.9:1.1+r()*2.2);const a=r();SN.hed.yaw=(r()-.5)*.15*g;SN.hed.pit=(r()-.35)*.05*g;SN.hed.rol=(r()-.5)*.075*g;SN.hed.tx=(r()-.5)*11*g;SN.hed.ty=(r()-.5)*5*g;if(!kon&&a<.38&&!SN.hal)SN.tepki("bak",.9+r()*.8)}
  const K=kon?52:26,F=2*Math.sqrt(K)*.82;for(const k in SN.bak){const f=(SN.hed[k]-SN.bak[k])*K-SN.v[k]*F;SN.v[k]+=f*dt;SN.bak[k]+=SN.v[k]*dt}
  if(SN.hal&&s>SN.halB)SN.hal="";let gi=-1,gw=0;const du={bak:2,sok:3,gergin:4,guc:3}[SN.hal];if(du!=null){gi=du;gw=1}
  if(s>SN.kirp){SN.kt=s;SN.kirp=s+1.8+r()*3.4}const kz=s-SN.kt;if(SN.kt&&kz<.19){gi=kz<.045||kz>.13?0:1;SN.gs=1;gw=1}
  if(gi>=0){SN.gi=gi;SN.gs+=(gw-SN.gs)*Math.min(1,dt*(gi<2?40:16))}else SN.gs+=(0-SN.gs)*Math.min(1,dt*22);
  SN.fl*=Math.exp(-dt*3.1);const B=SN.bak,nef=Math.sin(s*1.55),nod=SN.en-SN.enY;
  const cw=Math.min(1080,Math.round(SN.cv.clientWidth*Math.min(devicePixelRatio||1,3))),ch=Math.round(cw*SN.J.H/SN.J.W);if(SN.cv.width!=cw){SN.cv.width=cw;SN.cv.height=ch}SN.g.viewport(0,0,SN.cv.width,SN.cv.height);
  SN.u("ai",...I);SN.u("aw",...I.map(i=>SN.agw[i]/T));SN.u("gi",Math.max(0,SN.gi),SN.gi<0?0:SN.gs);SN.u("bas",B.tx+1.6*Math.sin(s*.73),B.ty+nod*7-1.1*nef,0,2.2*nef);SN.u("don",B.yaw+.012*Math.sin(s*.61),B.pit+nod*.045,B.rol+.006*Math.sin(s*.9));SN.u("gov",2.2*Math.sin(s*.43)+B.tx*.28,1.2*nef,.010+.006*Math.sin(s*.37)+.012*SN.enY,0);SN.u("fl",...SN.flR,SN.fl);SN.u("en",SN.en);SN.u("neon",.03*Math.sin(s*9.1)*Math.sin(s*2.3)+.10*SN.en);SN.g.drawArrays(SN.g.TRIANGLES,0,3)}};
