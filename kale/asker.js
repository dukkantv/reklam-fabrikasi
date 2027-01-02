// Gerçek insan vücutlu tek tip kılıçlı asker: kemik hareketi dokudan okunur, 3 ayrıntı düzeyi
import * as T from "three";
export let KLIP;
export async function askerYukle(){const [j,b]=await Promise.all([fetch("asker.json").then(r=>r.json()),fetch("asker.bin").then(r=>r.arrayBuffer())]);KLIP=j.klip;return {j,b}}
const ORTAK=`attribute vec4 kem,agr,rk,yer,hal,han;uniform sampler2D mx;
mat4 kmat(float b,float f){int x=int(b+.5)*3,y=int(f+.5);vec4 a=texelFetch(mx,ivec2(x,y),0),c=texelFetch(mx,ivec2(x+1,y),0),d=texelFetch(mx,ivec2(x+2,y),0);return mat4(a.x,c.x,d.x,0.,a.y,c.y,d.y,0.,a.z,c.z,d.z,0.,a.w,c.w,d.w,1.);}
mat4 der(float f){mat4 m=kmat(kem.x,f)*agr.x;if(agr.y>.02)m+=kmat(kem.y,f)*agr.y;
#if SEV<2
if(agr.z>.02)m+=kmat(kem.z,f)*agr.z;if(agr.w>.02)m+=kmat(kem.w,f)*agr.w;
#endif
return m;}
void boz(inout vec3 p,inout vec3 q){mat4 m=der(hal.x);if(hal.z>.01){mat4 m2=der(hal.y);m=m*(1.-hal.z)+m2*hal.z;}m/=m[3][3];vec3 r=p;p=(m*vec4(p,1.)).xyz;q=mat3(m)*q;
 if(rk.a>6.5&&rk.a<7.5){float a=max(0.,.62-r.y);p.z-=han.y*a*a*1.5;p.xz+=vec2(sin(han.z+r.y*7.)*.05,cos(han.z*1.3+r.y*6.+r.x*5.)*.07)*a*(1.+han.y);}
 p*=abs(hal.w);float c=cos(yer.w),s=sin(yer.w);p.xz=vec2(c*p.x+s*p.z,-s*p.x+c*p.z);q.xz=vec2(c*q.x+s*q.z,-s*q.x+c*q.z);p+=yer.xyz;}`;
export function askerKur(sc,veri,renk,gun,sis,UC){const {j,b}=veri,al=(ad)=>{const [o,n,t]=j.par[ad];return t=="f4"?new Float32Array(b,o,n):new Uint16Array(b,o,n)};
 const M=al("mx"),kare=j.kare,tx=new Float32Array(60*kare*4);for(let f=0;f<kare;f++)for(let k=0;k<20;k++)for(let r=0;r<3;r++)for(let c=0;c<4;c++)tx[(f*60+k*3+r)*4+c]=M[f*240+k*12+r*4+c];const mx=new T.DataTexture(tx,60,kare,T.RGBAFormat,T.FloatType);mx.needsUpdate=true;
 const u={mx:{value:mx},a1:{value:renk[0][0]},a2:{value:renk[0][1]},b1:{value:renk[1][0]},b2:{value:renk[1][1]},gun:{value:gun},sis:{value:sis},goz:{value:new T.Vector3(...j.goz)},agz:{value:new T.Vector3(...j.agiz)}};
 return ["Y","U","Z"].map((d,i)=>{const g=new T.InstancedBufferGeometry();for(const [k,a,n] of [["position","pos",3],["normal","nor",3],["kem","kem",4],["agr","agr",4],["rk","rk",4]])g.setAttribute(k,new T.BufferAttribute(al(d+a),n));g.setIndex(new T.BufferAttribute(al(d+"ix"),1));for(const k of ["yer","hal","han"])g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(UC[i]*4),4).setUsage(T.DynamicDrawUsage));g.instanceCount=0;const D=`#define SEV ${i}\n`;
 const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:u,vertexShader:D+ORTAK+`uniform vec3 a1,a2,b1,b2;varying vec3 c,n,bk,rp,rn;varying float dz,me;varying vec4 hn;void main(){vec3 p=position,q=normal;boz(p,q);float tk=step(0.,hal.w);vec3 c1=mix(b1,a1,tk),c2=mix(b2,a2,tk);me=rk.a;c=me>.5&&me<1.5?c1*.72:me>6.5?c1*.70:rk.rgb;rp=position;rn=normal;hn=vec4(han.x,tk,0.,0.);n=q;bk=cameraPosition-p;vec4 e=viewMatrix*vec4(p,1.);dz=-e.z;gl_Position=projectionMatrix*e;}`,
 fragmentShader:D+`uniform vec3 gun,sis,goz,agz,a2,b2;varying vec3 c,n,bk,rp,rn;varying float dz,me;varying vec4 hn;
 float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
 void main(){vec3 N=normalize(n),B=normalize(bk);if(!gl_FrontFacing)N=-N;vec3 k=me>.5&&me<1.5||me>6.5?c:pow(c,vec3(1.75));float met=step(1.5,me)*step(me,2.5),zin=step(3.5,me)*step(me,4.5),te=step(4.5,me)*step(me,5.5),par=14.;vec3 kd=mix(b2,a2,hn.y);
 if(me>.5&&me<1.5){float y=rp.y;if(y<-.1){float e=step(.72,fract(y*2.4+.1))*0.;k=mix(k,kd,smoothstep(.02,-.3,y)*.25);}
  float ser=step(abs(rp.x),.055)*step(0.,rp.z);k=mix(k,vec3(.66,.62,.52),ser*step(-9.,y));k*=.90+.10*sin(rp.x*95.)*smoothstep(25.,6.,dz)+.05*sin(rp.x*23.+rp.y*5.);k*=.93+.10*h1(floor(rp.xy*190.))*smoothstep(18.,5.,dz);}
 if(zin>.5){vec2 q=vec2(atan(rp.x,rp.z)*13.+rp.x*55.,rp.y*85.);if(abs(rp.x)>.2)q=vec2(rp.z*85.,(rp.x+rp.y)*60.);q.x+=.5*floor(q.y);vec2 f=fract(q)-.5;float r=length(f);float z=smoothstep(.16,.30,r)*smoothstep(.52,.36,r);float y=smoothstep(26.,9.,dz);k*=mix(.72,.35+1.05*z,y);}
 if(me>6.5&&me<7.5){k=mix(c*.80,kd,.35);k*=.90+.12*sin(rp.x*40.+rp.y*4.);if(rp.y<-.13)k=vec3(.80,.62,.25);}
 if(me>7.5){float r=length(rp-vec3(.0))*0.;k=c;}
 if(te>.5){vec3 g=vec3(abs(rp.x),rp.yz)-goz;float ton=mix(.78,1.16,hn.x);k*=ton*1.75;k=mix(k,k*vec3(1.16,.80,.74),smoothstep(.05,.0,length((rp-agz-vec3(0.,.075,.01))*vec3(.6,1.2,1.)))*.45);
  float yz=step(0.05,rp.z);float ka=smoothstep(.0085,.004,abs(g.y-.0235+g.x*g.x*6.))*smoothstep(.030,.022,abs(g.x))*yz;
  float a=rp.y-agz.y;float ic=smoothstep(.016,.006,length(vec2(rp.x*.42,a-.003)))*yz;float sa=smoothstep(.018,.004,a)*smoothstep(-.02,.045,rp.z)*smoothstep(-.085,-.06,a);float by=smoothstep(.013,.007,abs(a-.017))*smoothstep(.040,.028,abs(rp.x))*yz;float yanak=smoothstep(.045,.075,abs(rp.x))*smoothstep(.10,.03,a)*smoothstep(-.02,.03,rp.z);float s=max(max(sa,by),yanak)*(1.-ic*.9);vec3 sc=mix(vec3(.045,.028,.018),vec3(.15,.085,.04),step(.66,fract(hn.x*7.3)));s*=step(.18,fract(hn.x*3.7))*.72+.28;s*=.80+.20*h1(floor(rp.xy*700.));
  k=mix(k,sc,clamp(max(s*.92,ka*.9),0.,1.));k=mix(k,k*vec3(1.05,.62,.58),ic*.6);k=mix(k,k*.45,smoothstep(.020,.010,length(g.xy*vec2(1.,1.5)))*.55*yz);}
 if(me>5.5&&me<6.5){vec3 g=vec3(abs(rp.x),rp.yz)-goz;float r=length(g.xy-vec2(0.,-.0005));k=mix(vec3(.55,.53,.50),vec3(.13,.075,.035),smoothstep(.0070,.0060,r));k=mix(k,vec3(.01),smoothstep(.0032,.0026,r));}
 float l=max(0.,dot(N,gun));if(te>.5)l=max(0.,(dot(N,gun)+.25)/1.25);float ao=.60+.40*smoothstep(-.85,.2,rp.y);vec3 Fx=vec3(.90,.44,.05);float l2=max(0.,dot(N,normalize(vec3(.8,.45,.35))))*.28;
 vec3 o=k*(vec3(.24,.30,.42)*(.60+.40*N.y)*ao+vec3(1.32,1.10,.82)*l*mix(1.,.72,met)+vec3(.8,.9,1.)*l2);vec3 H=normalize(gun+B);float nh=max(0.,dot(N,H)),fr=pow(1.-max(0.,dot(N,B)),4.);
 float yn=reflect(-B,N).y;if(met>.5){vec3 cev=mix(vec3(.16,.14,.10),vec3(.62,.74,.92),smoothstep(-.35,.45,yn));o=k*(cev*.85+vec3(1.3,1.1,.85)*l*.55)+k*vec3(1.,.9,.74)*pow(nh,42.)*1.6+fr*.18*vec3(.8,.9,1.);}
 else if(zin>.5)o+=vec3(1.,.92,.8)*pow(nh,18.)*.30*k*2.;else o+=vec3(1.,.9,.75)*pow(nh,te>.5?22.:12.)*(te>.5?.10:.03)+k*fr*.30;
 o=mix(o,sis,1.-exp(-dz*dz*.0000009));gl_FragColor=vec4(o,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
 const k=new T.Mesh(g,m);k.frustumCulled=false;k.castShadow=true;k.customDepthMaterial=new T.ShaderMaterial({side:T.DoubleSide,uniforms:u,vertexShader:D+ORTAK+`varying vec2 z;void main(){vec3 p=position,q=normal;boz(p,q);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);z=gl_Position.zw;}`,fragmentShader:`#include <packing>
 varying vec2 z;void main(){gl_FragColor=packDepthToRGBA(.5*z.x/z.y+.5);}`});sc.add(k);return k})}
