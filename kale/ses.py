import json, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; SURE=274; N=SR*SURE; rg=np.random.default_rng(7); T=lambda s:np.arange(int(s*SR))/SR
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
gur=lambda s:rg.standard_normal(int(s*SR))
nrm=lambda x,p=1:x/(np.abs(x).max()+1e-9)*p
MZ=np.zeros((2,N)); FX=np.zeros((2,N)); KO=np.zeros(N)
def koy(B,x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=N or i<0: return
    x=x[:N-i]; a=(pan+1)*np.pi/4; B[0,i:i+len(x)]+=x*g*np.cos(a)*1.3; B[1,i:i+len(x)]+=x*g*np.sin(a)*1.3
# --- efekt örnekleri ---
def kilic():
    t=T(.32); f=rg.uniform(1900,3600); x=sum(a*np.sin(6.283*f*m*t+rg.uniform(0,6))*np.exp(-t*d) for m,a,d in [(1,.6,16),(1.52,.5,20),(2.31,.4,26),(3.17,.3,34)]); return nrm(x+hp(gur(.32),3000)*np.exp(-t*70)*.8)
def bum(s=1.3,f=85,b=.9):
    t=T(s); ph=np.cumsum(6.283*(28+f*np.exp(-t*9)))/SR; return nrm(np.sin(ph)*np.exp(-t*3.4/s)+lp(gur(s),900)*np.exp(-t*7)*b*2.2+hp(gur(s),1500)*np.exp(-t*32)*.5)
def yikim(s=2.6):
    t=T(s); x=lp(gur(s),600)*np.exp(-t*1.7)*2.4+nrm(np.sin(np.cumsum(6.283*(25+60*np.exp(-t*5)))/SR))*np.exp(-t*2)*1.1
    for _ in range(int(38*s)):
        i=int(rg.beta(1.2,2.4)*(s-.15)*SR); q=T(.12); x[i:i+len(q)]+=bp(gur(.12),rg.uniform(200,700),rg.uniform(900,2600))*np.exp(-q*40)*rg.uniform(.5,2.2)
    return nrm(x)
def vinn(s=.9): t=T(s); return nrm(bp(gur(s),280,1300)*np.sin(np.pi*t/s)**2)
def okk(): t=T(.28); return nrm(hp(gur(.28),2600)*np.sin(np.pi*t/.28)**3)
def tas(): t=T(.4); return nrm(bp(gur(.4),150,1100)*np.exp(-t*13)+np.sin(6.283*70*t)*np.exp(-t*14)*.5)
def tik(): t=T(.05); return nrm(np.sin(6.283*1500*t)*np.exp(-t*110)+np.sin(6.283*720*t)*np.exp(-t*80)*.8+hp(gur(.05),2500)*np.exp(-t*240)*.5)
def adimm(): t=T(.7); return nrm(np.sin(np.cumsum(6.283*(30+38*np.exp(-t*12)))/SR)*np.exp(-t*6)+lp(gur(.7),220)*np.exp(-t*10)*2)
def boru(nota,s,g=1):
    t=T(s); z=np.minimum(1,t/.09)*np.minimum(1,(s-t)/.25); x=0
    for d in (-.0035,0,.004): 
        f=nota*(1+d)*(1+.004*np.sin(6.283*5*t)*np.minimum(1,t)); ph=np.cumsum(6.283*f)/SR; x=x+sum(np.sin(ph*k)/k**1.15 for k in range(1,11))
    return nrm(lp(x,1500+700*(s<1))*z)*g
def kalabalik(s,tiz=1):
    t=T(s); g=gur(s); x=0
    for f,w,a in [(520,160,1),(880,220,.9),(1250,260,.6),(2500,500,.25)]: x=x+bp(g,f*tiz-w,f*tiz+w)*a*(1+.35*np.interp(t,np.arange(0,s+.3,.13),rg.standard_normal(len(np.arange(0,s+.3,.13)))))
    return nrm(x)
def alkis(s):
    x=kalabalik(s,1.15); t=T(s); return nrm(x*np.minimum(1,t/.35)*np.minimum(1,(s-t)/1.6)+hp(gur(s),1400)*.02)
KL=[kilic() for _ in range(14)]; BM=[bum() for _ in range(5)]; TP=[bum(1.0,120,1.3) for _ in range(5)]; YK=[yikim() for _ in range(4)]; OK=[okk() for _ in range(5)]; TS=[tas() for _ in range(8)]; AD=[adimm() for _ in range(4)]; TI=tik(); VN=[vinn() for _ in range(3)]
O=json.load(open('olay.json')); son={}
def sik(k,t,a):
    if t-son.get(k,-9)<a: return False
    son[k]=t; return True
for o in O:
    t,k=o['t'],o['tip']; p=rg.uniform(-.6,.6); y=(-.45 if o.get('k')==0 else .45)
    if k=='kilic' and sik(k,t,.05): koy(FX,KL[rg.integers(14)],t,rg.uniform(.05,.14),p)
    elif k=='ok' and sik(k,t,.12): koy(FX,OK[rg.integers(5)],t,.06,p)
    elif k=='adim' and sik(k,t,.16): koy(FX,AD[rg.integers(4)],t,.30,p*.5)
    elif k=='firlat' and sik(k,t,.1): koy(FX,VN[rg.integers(3)],t+.05,.20,y)
    elif k=='isabet' and sik(k,t,.1): koy(FX,BM[rg.integers(5)],t,.42,y)
    elif k=='vurus' and sik(k,t,.1): koy(FX,TS[rg.integers(8)],t,.26,y)
    elif k=='top' and sik(k,t,.06): koy(FX,TP[rg.integers(5)],t,.50,y)
    elif k=='patla': koy(FX,BM[rg.integers(5)],t,.26,p)
    elif k=='cokus' and sik(k,t,.35): koy(FX,YK[rg.integers(4)],t,.72,y)
    elif k=='cokus2': koy(FX,yikim(4.2),t,1.05,0); koy(FX,bum(2.2,70),t,.7,0)
    elif k=='tik': koy(FX,TI,t,.30,y*.8)
CK=[30,105,185]; DON=[36.6,38.3,111.6,113.3,191.6,193.5]
# uğultu: savaş kalabalığı
z=np.arange(N)/SR; ug=np.stack([kalabalik(SURE),kalabalik(SURE)]); zarf=np.interp(z,[0,2,3.4,5,8,12,29,31,40,42,46,64,103,106,115,117,121,140,183,186,195,197,203,215,238,256.5,258,266,274],[.03,.04,.17,.20,.24,.17,.15,.05,.05,.17,.20,.16,.15,.05,.05,.19,.22,.18,.16,.05,.05,.22,.27,.24,.20,.20,.06,.05,.03]); FX+=ug*zarf*.55
for t,n,s in [(3.3,146.8,.55),(3.75,220,1.7),(41.3,146.8,.4),(41.65,196,1.3),(116.3,110,.5),(116.8,164.8,1.7),(196.3,110,.5),(196.8,220,1.9)]: koy(FX,boru(n,s),t,.26,0)
for t in DON:
    for i,f in enumerate([523,659,784,1047]): q=T(.55); koy(FX,nrm((np.sin(6.283*f*q)+.4*np.sin(12.566*f*q)+.2*np.sin(18.85*f*q))*np.exp(-q*7)),t+i*.065,.15,0)
    koy(FX,bum(1.1,90),t,.35,0)
for t in CK: koy(FX,nrm(bp(gur(1.0),300,4000)*np.linspace(0,1,SR)**2),t-.6,.16,0); koy(FX,bum(1.5,70),t+.4,.45,0)
koy(FX,alkis(13),258,.26,0); koy(FX,alkis(3.2),113.4,.15,.3); koy(FX,alkis(2.6),36.8,.10,-.3); koy(FX,alkis(3.6),193.6,.17,.3)
for b,e,g in [(3.5,8.6,.5),(41.4,50,.5),(116.4,128,.6),(196.4,206,.7)]:
    q=b
    while q<e: koy(FX,AD[rg.integers(4)],q,g*rg.uniform(.10,.24)*min(1,(q-b)/1.2+.3),rg.uniform(-.6,.6)); q+=rg.uniform(.035,.075)
# --- müzik: savaş davulları, yaylı, kalın koro ---
BPM=104; V=60/BPM; midi=lambda m:440*2**((m-69)/12)
def davul(g=1,f=62): t=T(.75); return nrm(np.sin(np.cumsum(6.283*(f+75*np.exp(-t*26)))/SR)*np.exp(-t*6)+bp(gur(.75),120,900)*np.exp(-t*26)*.9)*g
def kas(): t=T(.16); return nrm(bp(gur(.16),900,5200)*np.exp(-t*34))
D1,D2,KS=davul(),davul(1,92),kas()
def yay(m,s):
    t=T(s); f=midi(m); x=sum(((f*(1+d)*t)%1)*2-1 for d in (-.004,.0,.005)); return nrm(lp(x,min(3200,f*7)))*np.minimum(1,t/.012)*np.exp(-t*5.5/s*.9)
def ped(ms,s):
    t=T(s); x=0
    for m in ms: 
        f=midi(m); x=x+sum(((f*(1+d)*t+rg.uniform())%1)*2-1 for d in (-.006,-.002,.003,.007))
    return nrm(lp(x,900))*np.minimum(1,t/.5)*np.minimum(1,(s-t)/.5)
AK=[(38,[50,57,62,65]),(34,[46,53,58,62]),(36,[48,55,60,64]),(33,[45,52,57,61])]; YC={}
guc=lambda t:0.35 if t<3.4 else .8 if t<30 else .5 if t<41 else .8 if t<64 else .95 if t<105 else .5 if t<116 else .85 if t<140 else 1 if t<185 else .5 if t<196 else 1.0 if t<228 else 1.15 if t<256.6 else .7
olcu=4*V; n=0; t=0
while t<256.6:
    kok,ak=AK[n%4]; g=guc(t+.1); koy(MZ,ped(ak,olcu+.5),t,.17*g,0); koy(MZ,ped([kok],olcu+.5),t,.17*g,0)
    cark=any(c<=t+.6<c+11 for c in CK)
    for i in range(16):
        q=t+i*V/4; h=guc(q)
        if q>256.6: break
        if cark:
            if i%2==0: koy(MZ,KS,q,.07+.05*(i/16),.2)
            if i in(0,8): koy(MZ,D1,q,.40,0)
            continue
        if q>3.3:
            if i in (0,3,6,8,11,14): koy(MZ,D1,q,(.46 if i in(0,8) else .30)*h,-.1)
            if i in (4,12): koy(MZ,D2,q,.34*h,.15)
            if i%2==1: koy(MZ,KS,q,.055*h,.3)
            m=ak[[0,1,2,1,3,2,1,2][i%8]]-0
            if m not in YC: YC[m]=yay(m,V*.6)
            koy(MZ,YC[m],q,.10*h,-.25 if i%2 else .25)
    if n%2==0 and g>.9 and not cark:
        for a,m,s in [(0,62,1.5),(1.5,65,.5),(2,64,1),(3,60,1),(4,62,3.5)]: koy(MZ,boru(midi(m),s*V+.1),t+a*V,.115*g,.1)
    t+=olcu; n+=1
for i,(ms,s) in enumerate([([50,57,62,66],1.2),([55,59,62,67],1.2),([57,61,64,69],1.2),([50,57,62,66,69,74],9.5)]): koy(MZ,ped(ms,s+.4)+0,257.3+i*1.2,.34); koy(MZ,boru(midi(ms[2]+12-12),s),257.3+i*1.2,.20); koy(MZ,D1,257.3+i*1.2,.5)
# --- sunucu ---
kos=[]
for bas,sure,metin,k in json.load(open('plan.json')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'ses/{k}.ogg','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float); x=hp(x,85); r=np.sqrt((x[np.abs(x)>.02]**2).mean()); x=np.tanh(x/r*.20*1.15)/1.1; i=int(bas*SR); KO[i:i+len(x)]+=x[:N-i]; kos.append((bas,bas+len(x)/SR))
for a,b in zip(kos,kos[1:]): assert a[1]<b[0]+.02,(a,b)
zk=np.zeros(N)
for a,b in kos: zk[int(max(0,a-.12)*SR):int((b+.15)*SR)]=1
k=int(.16*SR); zk=fftconvolve(zk,np.hanning(k)/np.hanning(k).sum(),'same')
ir=rg.standard_normal((2,int(1.5*SR)))*np.exp(-T(1.5)*4.2); ir=np.stack([lp(q,3800) for q in ir]); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
fx=FX+.20*np.stack([fftconvolve(FX[c],ir[c])[:N] for c in (0,1)]); mz=MZ+.25*np.stack([fftconvolve(MZ[c],ir[c])[:N] for c in (0,1)])
mix=mz*.62*(1-.58*zk)+np.tanh(fx*.95)*(1-.42*zk)+KO*1.55; mix[:,-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))
mix=np.tanh(mix*.85)*.95
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','192k','ses.m4a'],input=mix.T.astype('<f4').tobytes(),check=True)
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
m=zk>.95; print('konuşma',round(db(KO[m]*1.55),1),'altındaki müzik+efekt',round(db((mix[0]-KO*1.55*.85)[m]),1),'fx',round(db(fx[0][m]*.58),1),'mz',round(db(mz[0][m]*.26),1)); print(len(kos),'cümle, son bitiş',kos[-1])
