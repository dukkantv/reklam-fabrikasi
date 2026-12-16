import json, sys, subprocess, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format"); import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/golge3"
SEC=[int(x) for x in sys.argv[1].split(",")]; z={}; [z.update(json.load(open(f"{K}/zaman_{q}.json"))) for q in (0,1,2)]; N=len(SEC)
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def birles(w):
    o=[]
    for x in w:
        if x[0].startswith(("'","’")) and o and x[0]!="''" and not x[0].startswith("''"): o[-1]=[o[-1][0]+x[0],o[-1][1],x[2],x[3]]
        else: o.append(list(x))
    return o
BEK=[len(x.split()) for x in json.load(open(K+"/metin.json"))]
ON=[.10,.16,.16,.18,.22,.14,.14,.14,.18,.16,.16,.16]; AR=[.75,.40,.35,1.2,.45,.14,.14,.25,5.35,.45,.55,.95]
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
kara=W(3,1)-.05; sus(kara,bas[4]-.02); sus(bas[8]+kel[8][-1][2]+.1,bas[9]-.02,.12)
m.buf[:len(mz.buf)]+=mz.buf*zar*.42
fx=lambda s,a,v=1.: m.add(s,max(0,a),v*.42)
rg=np.random.default_rng(3)
def gok(d=1.9):     # gok gurultusu
    x=np.cumsum(rg.standard_normal(int(d*SR))); x=x-np.convolve(x,np.ones(900)/900,"same"); x/=np.abs(x).max(); return (x*np.exp(-np.linspace(0,5.5,len(x)))).astype(np.float32)
def gicir(d=1.):      # ahsap tepsi gicirtisi
    n=int(d*SR); f=np.interp(np.arange(n),np.linspace(0,n,9),[210,260,230,300,250,330,270,240,200]); ph=np.cumsum(f)/SR; x=np.sign(np.sin(2*np.pi*ph))*(np.sin(2*np.pi*ph*.07*np.arange(1,2))**2); k=np.ones(24)/24
    x=x-np.convolve(x,k,"same"); return (x*.5*np.hanning(n)).astype(np.float32)
def yudum(): return np.concatenate([sfx_pop(260,.09)*.7,np.zeros(int(.07*SR),np.float32),sfx_pop(220,.10)*.7]).astype(np.float32)
def duduk(d=1.1):
    n=int(d*SR); tt_=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*tt_*(1+.004*np.sin(2*np.pi*5*tt_))) for f in (622,740,932))/3; h=rg.standard_normal(n)*.12
    return ((x+h)*np.minimum(1,tt_/.08)*np.minimum(1,(d-tt_)/.25)).astype(np.float32)
def takirti(a,b,v):      # ray sesi: cift vurus
    q=a
    while q<b-.15: [fx(sfx_thud(.12),q+o,v) for o in (0,.13)]; q+=.52
def puf(a,b,v):
    q=a
    while q<b-.2: n=int(.2*SR); x=rg.standard_normal(n); x=np.convolve(x,np.ones(9)/9,"same"); fx((x*np.exp(-np.linspace(0,6,n))).astype(np.float32),q,v); q+=.26
def ugultu(d):
    n=int(d*SR); x=np.cumsum(rg.standard_normal(n)); x=x-np.convolve(x,np.ones(1200)/1200,"same"); x/=np.abs(x).max(); return (x*np.minimum(1,np.arange(n)/SR/.3)*np.minimum(1,(n-np.arange(n))/SR/.3)).astype(np.float32)
ic=W(0,3)-.1; fx(duduk(.95),.0,.55); puf(0,ic,.55); takirti(0,bas[3],.22); takirti(bas[4],bas[8],.18); takirti(bas[9],DUR-1.5,.16)
fx(ugultu(.9),ic-.2,.8); fx(gok(),W(0,7)-.05,1.2); fx(sfx_thud(.5),W(0,7)-.05,1.4)
for j in range(4): fx(sfx_pop(480+60*j,.1),bas[1]+.1+j*.14,.6)
fx(sfx_ding(),W(1,4)-.1,.6); fx(sfx_pop(620,.12),W(1,7)-.1,.9)
fx(sfx_whoosh(.6),bas[2],.8); puf(W(2,2),bas[3],.6); fx(duduk(.8),W(2,4),.35)
fx(duduk(.7),bas[3]-.1,.4); fx(sfx_thud(),kara,1.1); kl=bas[4]-kara; fx(ugultu(kl),kara,1.0)
q=kara
while q<bas[4]-.2: [fx(sfx_thud(.14),q+o,.55) for o in (0,.10)]; q+=.36
for j in range(10): fx(sfx_tick(),kara+.2+j*(kl-.5)/10,2.2)
fx(sfx_whoosh(.4),kara+1.2,.9); fx(sfx_thud(.35),kara+1.85,1.3)      # karanlikta hareket
fx(sfx_shutter(),bas[4],.8); fx(gok(),W(4,5)-.1,1.); fx(sfx_thud(.5),W(4,5)-.1,1.1)
for i in (5,6,7): fx(sfx_whoosh(.35),bas[i],.6); fx(sfx_pop(520,.12),bas[i]+.1,.7)
q=W(8,2); u=0.
while q+u<bas[9]-.2: fx(sfx_whoosh(.2),q+u,.6); fx(sfx_shutter(),q+u,.6); u+=1.6
s8=bas[8]+kel[8][-1][2]+.15
for j in range(5): fx(sfx_tick(),s8+j,3.); fx(sfx_thud(.2),s8+j,.7)
fx(ugultu(2.5),bas[9]+.1,.5); fx(sfx_whoosh(.9),W(9,3),.7); fx(sfx_ding(),W(9,8)-.1,.8)
fx(sfx_pop(520,.14),W(10,1),.8); fx(gok(),W(10,4)-.1,.9); fx(sfx_thud(),W(10,4)-.1,1.3)
fx(sfx_whoosh(.8),bas[11]+.2,.8); fx(gok(),W(11,4)-.15,1.); fx(sfx_thud(.5),W(11,5)+.31,1.7); fx(sfx_pop(260,.3),W(11,5)+.31,1.); fx(sfx_ding(),W(11,6)+.05,.8)
m.save("out/a.wav"); on=np.abs(vo)>.01; print("DUR",round(DUR,2),"ses-muzik dB",round(20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt((( mz.buf*zar*.42)[on]**2).mean())),1))
