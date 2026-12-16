# zaman.json kurar (secilen kayitlar + kelime zamanlari) ve sesi miksler
import json, sys, subprocess, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format")
import kit; from kit import *
K = "/home/claude/reklam-fabrikasi/sesler/joje"
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def kirp(x):
    """bas/son sessizligi at; (ses, atilan sn)"""
    n=SR//100; e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); on=np.where(e>max(.012,e.max()*.05))[0]
    a=max(0,on[0]-4)*n; b=min(len(x),(on[-1]+10)*n); y=x[a:b].copy(); f=n; y[:f]*=np.linspace(0,1,f); y[-4*f:]*=np.linspace(1,0,4*f); return y,a/SR
SEC=[2,0,0,2,2,1,1]; z=json.load(open(K+"/zaman.json"))
bas,sure,kel,sesl=[],[],[],[]; t=0.0
ON=[.12,.16,.16,.14,.14,.14,.16]; AR=[.10,.85,.22,.55,.30,.50,.85]
for i,s in enumerate(SEC):
    x=oku(f"{K}/s{i}_{s}.flac"); w=z[f"{i}_{s}"]; son=w[-1][2]
    n=SR//50; e=[np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]; m=max(e)
    k=int((son-.05)*50)                       # son kelimeden sonraki ilk sessizlik
    while k<len(e) and e[k]>m*.045 and k<(son+.35)*50: k+=1
    print(i,"son kelime",son,"kesim",k/50,"dosya",round(len(x)/SR,2),"kuyruk enerjisi",round(max(e[k:] or [0])/m,2))
    y,at=kirp(x[:min(len(x),(k+3)*n)]); y*= .12/np.sqrt((y[np.abs(y)>.01]**2).mean())
    y=np.tanh(y*1.1)/1.1
    d=round((ON[i]+len(y)/SR+AR[i])*30)/30
    bas.append(t); sure.append(d); sesl.append(y); kel.append([[q[0],max(0,q[1]-at)+ON[i],q[2]-at+ON[i]] for q in w]); t+=d
DUR=t
kel[0][0][1]=0.0
m=kit.Mix(DUR); env=np.zeros(int(DUR*30)+10)
for i,y in enumerate(sesl):
    m.add(y,bas[i]+ON[i],1.0)
    for f in range(len(env)):
        a=int((f/30-bas[i]-ON[i])*SR)
        if 0<=a<len(y): env[f]=np.sqrt((y[a:a+SR//30]**2).mean())
env=np.clip((env/(np.percentile(env[env>0],90)))-.12,0,1)
json.dump(dict(bas=bas,sure=sure,kelime=kel,env=[round(float(v),3) for v in env]),open("zaman.json","w"),ensure_ascii=False)
W=lambda i,k: bas[i]+kel[i][k][1]
# muzik: ozgun, neseli pizzicato dongusu (118 bpm)
mz=kit.Mix(DUR); b=60/118; ak=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]; mel=[76,None,72,74,76,None,79,None,77,None,74,72,74,None,71,None]
q0=0; n=0; tt=0
while tt<DUR:
    ch=ak[(n//8)%4]; h=n%8
    if h in(0,3,6): mz.add(note(hz(ch[0]-12),.3,"piano",.34,a=.004,r=.2),tt)
    if h%2==1: [mz.add(note(hz(c+12),.16,"piano",.10,a=.003,r=.1),tt) for c in ch]
    g=mel[(n//1)%16]
    if g and (n//32)%2==0 or (g and n%4==0): mz.add(note(hz(g),.22,"piano",.12,a=.003,r=.12),tt)
    if h in(0,4): mz.add(sfx_thud(.22)*.28,tt)
    mz.add(sfx_tick()*.10,tt)
    n+=1; tt+=b/2
zar=np.ones(len(mz.buf),np.float32)
def sus(a,c):
    i,j=int(a*SR),int(c*SR); zar[i:j]=0; r=int(.03*SR); zar[i-r:i]=np.linspace(1,0,r); zar[j:j+r]=np.linspace(0,1,r)
sus(W(0,4)-.05,bas[1]-.02)           # "Peki...": muzik durur
sus(W(5,6)-.1,W(5,10)-.14)           # uzun selam: muzik kesilir
m.buf[:len(mz.buf)]+=mz.buf*zar*.21
# efektler (joje.py'deki anlarla ayni)
fx=lambda s,a,v=1.: m.add(s,max(0,a),v*.42)
for j in range(9): fx(sfx_tick(),j*.09,.5)
fx(sfx_ding(),.85,1.1); fx(sfx_thud(.4),W(0,4)-.05,.8); fx(sfx_pop(500,.12),W(0,4)+.08)
fx(sfx_whoosh(.4),bas[1],.8); fx(sfx_pop(1200,.1),W(1,4),1.2)
for j in range(5):
    a=W(1,9)+.05+j*.32
    if a+.2<bas[2]: fx(sfx_whoosh(.26),a,.9); fx(sfx_pop(1200+90*j,.1),a+.2,1.1)
fx(sfx_whoosh(.7),bas[2]+.3,.6); fx(sfx_thud(),W(2,5)+.1,.9); fx(sfx_ding(),W(2,5)+.2,.9)
g0,g1=W(3,1),W(3,5)-.1
for j in range(7): fx(sfx_whoosh(.3),g0+.1+j*(g1-g0)/8,.5)
fx(sfx_ding(),W(3,6),1.0)
for j,k in enumerate((2,5,6,7)): fx(sfx_whoosh(.25),W(4,k)-.1,.5); fx(sfx_pop(660*1.19**j,.12),W(4,k)+.14,1.3)
fx(sfx_thud(),W(5,3)-.1,.7)
fx(sfx_type(22,.06),W(5,6)-.05,.8); fx(sfx_whoosh(.35),W(5,10)-.46,1.)
fx(sfx_thud(.6),W(5,10)-.12,1.5); fx(sfx_ding(),W(5,10)+.02,1.)
fx(sfx_pop(900,.12),W(6,3)-.1,1.); fx(sfx_pop(1300,.12),W(6,3)+.3,1.1)
m.save("out/a.wav"); print("sure",round(DUR,2),[round(x,2) for x in bas])
v=kit.Mix(DUR); [v.add(y,bas[i]+ON[i]) for i,y in enumerate(sesl)]
on=np.abs(v.buf)>.01; mu=mz.buf*zar*.21
print("ses-muzik farki dB",round(20*np.log10(np.sqrt((v.buf[on]**2).mean())/np.sqrt((mu[on]**2).mean())),1))
