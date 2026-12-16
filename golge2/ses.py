import json, sys, subprocess, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format"); import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/golge2"
SEC=[int(x) for x in sys.argv[1].split(",")]; z={}; [z.update(json.load(open(f"{K}/zaman_{q}.json"))) for q in (0,1,2,3,4,5)]; N=len(SEC)
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def birles(w):
    o=[]
    for x in w:
        if x[0].startswith(("'","’")) and o and x[0]!="''" and not x[0].startswith("''"): o[-1]=[o[-1][0]+x[0],o[-1][1],x[2],x[3]]
        else: o.append(list(x))
    return o
BEK=[len(x.split()) for x in json.load(open(K+"/metin.json"))]
ON=[.10,.16,.18,.22,.14,.14,.14,.18,.16,.16,.16]; AR=[.22,.95,2.3,.6,.14,.14,.30,5.35,.35,.55,.95]
bas,sure,kel,sesl=[],[],[],[]; t=0.
for i,s in enumerate(SEC):
    x=oku(f"{K}/s{i}_{s}.flac"); w=birles(z[f"{i}_{s}"]); assert len(w)==BEK[i],(i,len(w),BEK[i],w)
    n=SR//50; e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]); m=e.max(); son=w[-1][2]
    k=int((son-.05)*50)
    while k<len(e) and e[k]>m*.045 and k<(son+.35)*50: k+=1
    a=max(0,np.where(e>m*.05)[0][0]-2)*n; y=x[a:min(len(x),(k+3)*n)].copy(); f=SR//100; y[:f]*=np.linspace(0,1,f); y[-4*f:]*=np.linspace(1,0,4*f)
    y*=.12/np.sqrt((y[np.abs(y)>.01]**2).mean()); y=np.tanh(y*1.1)/1.1; at=a/SR
    d=round((ON[i]+len(y)/SR+AR[i])*30)/30; print(i,"kesim",round(k/50,2),"son",son,"dosya",round(len(x)/SR,2),"sahne",round(d,2))
    bas.append(t); sure.append(d); sesl.append(y); kel.append([[q[0],max(0,q[1]-at)+ON[i],q[2]-at+ON[i]] for q in w]); t+=d
DUR=t; kel[0][0][1]=0.
json.dump(dict(bas=bas,sure=sure,kelime=kel,env=[0]*int(DUR*30+9)),open("zaman.json","w"),ensure_ascii=False)
W=lambda i,k: bas[i]+kel[i][k][1]
m=kit.Mix(DUR); [m.add(y,bas[i]+ON[i]) for i,y in enumerate(sesl)]; vo=m.buf.copy()
mz=kit.Mix(DUR); tt=0.; ak=[(38,45,50,53),(36,43,48,51),(34,41,46,50),(33,40,45,49)]; n=0
while tt<DUR:
    for q in ak[n%4]: mz.add(note(hz(q),4.4,"pad",.07,a=.5,r=1.2),tt)
    for j,q in enumerate((74,77,81,77,74,72,69,72)): 
        if (n*8+j)%3!=2: mz.add(note(hz(q if n%4<2 else q-2),.5,"piano",.07,a=.004,r=.4),tt+j*.5)
    tt+=4.; n+=1
q=0.
while q<DUR: mz.add(sfx_tick()*.22,q); q+=.5
zar=np.ones(len(mz.buf),np.float32)
def sus(a,c,v=0.):
    i,j=int(a*SR),int(c*SR); r=int(.04*SR); zar[i:j]=v; zar[i-r:i]=np.linspace(1,v,r); zar[j:j+r]=np.linspace(v,1,len(zar[j:j+r]))
sus(W(2,2)-.05,bas[3]-.02); sus(bas[7]+kel[7][-1][2]+.1,bas[8]-.02,.12)
m.buf[:len(mz.buf)]+=mz.buf*zar*.42
fx=lambda s,a,v=1.: m.add(s,max(0,a),v*.42)
rg=np.random.default_rng(3)
def gok(d=1.9):     # gok gurultusu
    x=np.cumsum(rg.standard_normal(int(d*SR))); x=x-np.convolve(x,np.ones(900)/900,"same"); x/=np.abs(x).max(); return (x*np.exp(-np.linspace(0,5.5,len(x)))).astype(np.float32)
def gicir(d=1.):      # ahsap tepsi gicirtisi
    n=int(d*SR); f=np.interp(np.arange(n),np.linspace(0,n,9),[210,260,230,300,250,330,270,240,200]); ph=np.cumsum(f)/SR; x=np.sign(np.sin(2*np.pi*ph))*(np.sin(2*np.pi*ph*.07*np.arange(1,2))**2); k=np.ones(24)/24
    x=x-np.convolve(x,k,"same"); return (x*.5*np.hanning(n)).astype(np.float32)
def yudum(): return np.concatenate([sfx_pop(260,.09)*.7,np.zeros(int(.07*SR),np.float32),sfx_pop(220,.10)*.7]).astype(np.float32)
fx(yudum(),.05,1.2)
for j in range(5): fx(sfx_pop(1800+240*j,.06),.95+j*.03,.5)
fx(gok(),W(0,4)-.05,1.3); fx(sfx_thud(.5),W(0,4)+.1,1.5)
for j in range(3): fx(sfx_pop(420+70*j,.12),W(0,5)+.1+j*.16,.8)
for j in range(4): fx(sfx_pop(500+50*j,.1),bas[1]+.1+j*.10,.6); fx(sfx_pop(900+90*j,.1),W(1,4)+.05+j*.13,.7)
fx(gicir(1.1),W(1,9),.8)
fx(sfx_thud(),W(2,2)-.05,1.2); fx(sfx_tick(),W(2,2)-.05,2.)
z0=W(2,2)+.15; kl=bas[3]-z0
for j in range(5): fx(sfx_thud(.2),z0+j*kl/5,1.); fx(sfx_tick(),z0+j*kl/5,2.4)
fx(gicir(1.15),z0+kl*.42,1.0)
fx(gok(),bas[3],1.); fx(yudum(),W(3,5)+.1,1.2); fx(sfx_thud(.5),W(3,8)-.1,1.4); fx(gok(),W(3,8)-.1,.9)
for i in (4,5,6): fx(sfx_whoosh(.35),bas[i],.6); fx(sfx_pop(520,.12),bas[i]+.1,.7)
fx(gicir(.7),W(6,4)+.1,.5)
fx(sfx_whoosh(.4),bas[7],.5); fx(sfx_ding(),W(7,1)+.45,.7)
q=W(7,6)-.1; u=0.
while q+u<bas[8]-.2: fx(sfx_whoosh(.2),q+u,.6); fx(sfx_shutter(),q+u,.6); u+=1.35
s7=bas[7]+kel[7][-1][2]+.15
for j in range(5): fx(sfx_tick(),s7+j,3.); fx(sfx_thud(.2),s7+j,.7)
fx(sfx_thud(),bas[8],1.2); fx(sfx_ding(),bas[8]+.1,.9); fx(sfx_whoosh(.3),W(8,7)-.1,.7); fx(sfx_shutter(),W(8,7)-.1,.8)
fx(gicir(.85),W(9,2)-.15,.9); fx(gicir(1.),W(9,5)+.45,.9); fx(gok(),W(9,9)-.1,1.2); fx(sfx_thud(),W(9,9)-.1,1.3)
fx(sfx_whoosh(.4),bas[10],.5); fx(sfx_thud(.5),W(10,1)+.26,1.7); fx(sfx_pop(260,.3),W(10,1)+.26,1.); fx(sfx_ding(),W(10,2)+.05,.8)
m.save("out/a.wav"); on=np.abs(vo)>.01; print("DUR",round(DUR,2),"ses-muzik dB",round(20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt((( mz.buf*zar*.42)[on]**2).mean())),1))
