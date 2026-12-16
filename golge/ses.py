import json, sys, subprocess, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format"); import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/golge"
SEC=[int(x) for x in sys.argv[1].split(",")]; z=json.load(open(K+"/zaman.json")); N=len(SEC)
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
BEK=[len(x.split()) for x in json.load(open(K+"/metin.json"))]
BEK[2]=8
ON=[.10,.16,.20,.18,.16,.16,.20,.16,.18]; AR=[.18,.32,.34,.16,.16,.34,3.35,.55,.95]
bas,sure,kel,sesl=[],[],[],[]; t=0.
for i,s in enumerate(SEC):
    x=oku(f"{K}/s{i}_{s}.flac"); w=z[f"{i}_{s}"]; assert len(w)==BEK[i],(i,len(w),BEK[i],w)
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
sus(W(1,4)-.05,W(1,5)-.12); sus(W(6,-1)+.6,bas[7]-.02,.12)
m.buf[:len(mz.buf)]+=mz.buf*zar*.42
fx=lambda s,a,v=1.: m.add(s,max(0,a),v*.42)
rg=np.random.default_rng(3)
def gok(d=1.9):     # gok gurultusu
    x=np.cumsum(rg.standard_normal(int(d*SR))); x=x-np.convolve(x,np.ones(900)/900,"same"); x/=np.abs(x).max(); return (x*np.exp(-np.linspace(0,5.5,len(x)))).astype(np.float32)
for a,v in ((W(0,4)-.05,1.3),(W(1,4)-.05,1.2),(W(2,6)-.1,1.1),(bas[7],1.5)): fx(gok(),a,v); fx(sfx_thud(),a,.7)
fx(sfx_ding(),W(0,6)+.05,.6)
for j in range(5): fx(sfx_tick(),W(1,4)+j*.06,1.2)
fx(sfx_whoosh(.5),W(1,5)-.1,.6)
for j in range(3): fx(sfx_pop(420+60*j,.12),W(1,6)+j*.22,.8)
fx(sfx_ding(),W(1,9)-.1,.7)
for j in range(5): fx(sfx_pop(1900+260*j,.06),W(2,6)-.08+j*.03,.6)   # cam
for i in (3,4,5): fx(sfx_whoosh(.35),bas[i],.5); fx(sfx_pop(520,.12),bas[i]+.1,.7)
p=0.
while p<(W(6,4)-bas[6])*.72: fx(sfx_thud(.18),bas[6]+p,.45); p+=.285
fx(sfx_thud(),W(6,4)-.12,1.)
for j in range(3): fx(sfx_tick(),bas[6]+kel[6][-1][2]+.15+j,3.); fx(sfx_thud(.2),bas[6]+kel[6][-1][2]+.15+j,.8)
fx(sfx_whoosh(.5),W(7,2)-.12,.6); fx(sfx_thud(),W(7,7)-.1,1.); fx(sfx_whoosh(.4),bas[8],.4)
fx(sfx_thud(.5),W(8,2)+.16,1.6); fx(sfx_pop(260,.3),W(8,2)+.16,1.); fx(sfx_ding(),W(8,3)-.05,.8)
m.save("out/a.wav"); on=np.abs(vo)>.01; print("DUR",round(DUR,2),"ses-muzik dB",round(20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt((( mz.buf*zar*.42)[on]**2).mean())),1))
