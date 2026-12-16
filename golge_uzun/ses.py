import json, sys, subprocess, numpy as np
sys.path.insert(0, "/home/claude/reklam-fabrikasi/yeni_format"); import kit; from kit import *
R="/home/claude/reklam-fabrikasi/sesler/"
src=open("/home/claude/golge3/ses.py").read()
def oku(y): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",y,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def birles(w):
    o=[]
    for x in w:
        if x[0].startswith("'") and o: o[-1]=[o[-1][0]+x[0],o[-1][1],x[2],x[3]]
        else: o.append(list(x))
    return o
def hazir(y,w):
    x=oku(y); n=SR//50; e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]); m=e.max(); son=w[-1][2]; k=int((son-.05)*50)
    while k<len(e) and e[k]>m*.045 and k<(son+.35)*50: k+=1
    a=max(0,np.where(e>m*.05)[0][0]-2)*n; y=x[a:min(len(x),(k+3)*n)].copy(); f=SR//100; y[:f]*=np.linspace(0,1,f); y[-4*f:]*=np.linspace(1,0,4*f); y*=.12/np.sqrt((y[np.abs(y)>.01]**2).mean()); return np.tanh(y*1.1)/1.1,a/SR
ESKI=json.load(open("zaman.json")); EZ=json.load(open(R+"golge/zaman.json")); ES=[2,1,0,0,0,1,1,2,1]; EON=[.10,.16,.20,.18,.16,.16,.20,.16,.18]
NZ={}; [NZ.update(json.load(open(f"{R}golgeu/zaman_{q}.json"))) for q in range(3)]
SEC={int(a.split(":")[0]):int(a.split(":")[1]) for a in sys.argv[1].split(",")}
AR={0:.35,1:.7,2:.55,3:.6,4:.9,5:.45,6:.45,7:.45,8:.55,9:.8,10:.7,11:.6,13:2.2}
BS={0:10,1:10,2:4,3:10,4:6,5:11,6:7,7:3,8:9,9:9,10:11,11:9,13:5}
SIRA=[("n",0),("n",1),("n",2),("n",3),("n",4),("e",1),("e",2),("e",3),("e",4),("e",5),("n",5),("n",6),("n",7),("n",8),("n",9),("e",6),("e",7),("e",8),("n",10),("n",11),("n",13)]
seg=[];kel={};vs=[];t=0.;T0={}
for tur,i in SIRA:
    if tur=="e":
        y,_=hazir(f"{R}golge/s{i}_{ES[i]}.flac",birles(EZ[f"{i}_{ES[i]}"])); on=EON[i]; d=ESKI["sure"][i]
    else:
        w=birles(NZ[f"{i}_{SEC[i]}"]); assert len(w)==BS[i],(i,len(w),BS[i],[q[0] for q in w]); y,at=hazir(f"{R}golgeu/s{i}_{SEC[i]}.flac",w); on=.18 if i else .10
        d=round((on+len(y)/SR+AR[i])*30)/30; kel[f"n{i}"]=[[q[0],max(0,q[1]-at)+on,q[2]-at+on] for q in w]
        if i==1: d=max(d,4.0)
    T0[(tur,i)]=t; vs.append((y,t+on)); seg.append(dict(tur=tur,i=i,bas=t,sure=d)); t+=d
DUR=t; kel["n0"][0][1]=0.; json.dump(dict(seg=seg,kel=kel),open("uzun_zaman.json","w"),ensure_ascii=False)
E=lambda i,k: T0[("e",i)]+ESKI["kelime"][i][k][1]; N=lambda i,k: T0[("n",i)]+kel[f"n{i}"][k][1]; S=lambda a,i: T0[(a,i)]
m=kit.Mix(DUR); [m.add(y,a) for y,a in vs]; vo=m.buf.copy()
mz=kit.Mix(DUR); tt=0.; ak=[(38,45,50,53),(36,43,48,51),(34,41,46,50),(33,40,45,49)]; n=0
while tt<DUR:
    bl=(n//8)%3       # tekduze olmasin: uc doku
    for q in ak[n%4]: mz.add(note(hz(q),4.4,"pad",.07,a=.5,r=1.2),tt)
    dz={0:(74,77,81,77,74,72,69,72),1:(62,None,65,None,69,None,65,None),2:(86,None,None,81,None,84,None,None)}[bl]
    for j,q in enumerate(dz):
        if q and (n*8+j)%3!=2: mz.add(note(hz(q if n%4<2 else q-2),.5,"piano",.07,a=.004,r=.4),tt+j*.5)
    if bl==1: [mz.add(note(hz(ak[n%4][0]),.3,"piano",.22,a=.004,r=.2),tt+j) for j in range(4)]
    tt+=4.; n+=1
q=0.
while q<DUR: mz.add(sfx_tick()*.18,q); q+=.5
zar=np.ones(len(mz.buf),np.float32)
def sus(a,c,v=0.):
    i,j=int(a*SR),min(int(c*SR),len(zar)-1); r=int(.04*SR); zar[i:j]=v; zar[max(0,i-r):i]=np.linspace(1,v,len(zar[max(0,i-r):i])); zar[j:j+r]=np.linspace(v,1,len(zar[j:j+r]))
sus(N(2,2)-.35,N(2,2)-.05); sus(E(1,4)-.05,E(1,5)-.12); sus(S("e",6)+ESKI["kelime"][6][-1][2]+.1,S("e",7)-.02,.12); sus(N(13,4)+.1,DUR)
m.buf[:len(mz.buf)]+=mz.buf*zar*.42
fx=lambda s,a,v=1.: m.add(s,max(0,a),v*.42)
rg=np.random.default_rng(3)
i=src.index("def gok("); j=src.index("\n",src.index("return",i)); exec(src[i:j])
def kalem(a,d,v=.5): 
    x=rg.standard_normal(int(d*SR)); x=x-np.convolve(x,np.ones(6)/6,"same"); g=np.abs(np.sin(np.arange(len(x))/SR*2*np.pi*4.3))**.5*(rg.random(len(x)//2000+2)>.2).repeat(2000)[:len(x)]; fx((x*.16*g).astype(np.float32),a,v)
fx(gok(),0,1.1); fx(sfx_thud(.5),0,1.2)
for j in range(12): fx(sfx_pop(360+40*j,.07),j*.05,.45)
fx(gok(),N(0,2)-.05,.9); fx(sfx_ding(),N(0,7),.8)
p=0.
while p<1.5: fx(sfx_thud(.18),S("n",1)+p,.5); p+=.285
fx(sfx_thud(.4),S("n",1)+max(1.2,N(1,1)-S("n",1)),1.); fx(sfx_thud(),N(1,6)-.05,.8)
fx(sfx_whoosh(.3),N(2,1),.9); fx(sfx_ding(),N(2,2)-.05,1.); fx(sfx_whoosh(.4),N(2,2)-.1,.7)
for j in range(4): fx(sfx_whoosh(.25),S("n",3)+.05+j*.12,.5); fx(sfx_thud(.15),S("n",3)+.3+j*.12,.6)
fx(gok(),N(3,4)-.1,1.); fx(sfx_thud(),N(4,2)-.05,1.)
for j in range(3): fx(sfx_pop(420+60*j,.14),N(4,4)-.05+j*.16,.9)
fx(gok(),E(1,4)-.05,1.2); [fx(sfx_tick(),E(1,4)+j*.06,1.2) for j in range(5)]; fx(sfx_whoosh(.5),E(1,5)-.1,.6); [fx(sfx_pop(420+60*j,.12),E(1,6)+j*.22,.8) for j in range(3)]; fx(sfx_ding(),E(1,9)-.1,.7)
kalem(E(1,1),.7); kalem(E(1,9),.7); kalem(E(2,6),.7)
fx(gok(),E(2,6)-.1,1.1); [fx(sfx_pop(1900+260*j,.06),E(2,6)-.08+j*.03,.6) for j in range(5)]; fx(sfx_thud(),E(2,6)-.1,.8)
for i in (3,4,5): fx(sfx_whoosh(.35),S("e",i),.5); fx(sfx_pop(520,.12),S("e",i)+.1,.7); kalem(S("e",i)+1.2,1.2)
for j in range(3): fx(sfx_shutter(),S("n",5)+.1+j*.16,.8)
for i,k in ((6,5),(7,1),(8,7)): fx(sfx_thud(.3),N(i,k)-.03,1.1)
[fx(sfx_pop(1500+120*j,.06),N(6,5)+j*.08,.7) for j in range(7)]
x=rg.standard_normal(int(.5*SR))*np.exp(-np.linspace(0,4,int(.5*SR)))*(rg.random(int(.5*SR)//300+1)>.35).repeat(300)[:int(.5*SR)]; fx((x*.3).astype(np.float32),N(7,1)+.1,.8)
fx(sfx_whoosh(.4),S("n",9),.5); fx(sfx_ding(),N(9,2)-.1,.6); fx(sfx_thud(.4),N(9,5)-.05,1.2)
p=0.
while p<(E(6,4)-S("e",6))*.72: fx(sfx_thud(.18),S("e",6)+p,.45); p+=.285
fx(sfx_thud(),E(6,4)-.12,1.); [(fx(sfx_tick(),S("e",6)+ESKI["kelime"][6][-1][2]+.15+j,3.),fx(sfx_thud(.2),S("e",6)+ESKI["kelime"][6][-1][2]+.15+j,.8)) for j in range(3)]
fx(gok(),S("e",7),1.5); fx(sfx_thud(),S("e",7),.9); fx(sfx_whoosh(.5),E(7,2)-.12,.6); fx(sfx_thud(),E(7,7)-.1,1.); kalem(S("e",7)+.5,.3,.8)
fx(sfx_thud(.5),E(8,2)+.16,1.6); fx(sfx_pop(260,.3),E(8,2)+.16,1.); fx(sfx_ding(),E(8,3)-.05,.8)
fx(sfx_whoosh(.4),S("n",10),.5); fx(sfx_whoosh(.3),N(10,5)-.1,.7); kalem(N(10,5)+.2,max(.6,S("n",11)-N(10,5)-.7),.9); fx(sfx_thud(.3),N(10,8)-.1,1.1); fx(sfx_ding(),N(10,8),.7)
[fx(sfx_whoosh(.22),S("n",11)+.3+j*1.11,.45) for j in range(int((S("n",13)-S("n",11))/1.11))]; fx(sfx_thud(.3),N(11,6)-.1,1.1); fx(sfx_ding(),N(11,6),.7)
fx(sfx_tick(),N(13,4)+.10,5.); fx(sfx_thud(),N(13,4)+.12,1.4); fx(gok(),N(13,4)+.5,.8); fx(sfx_thud(.5),N(13,4)+.62,1.)
m.save("out/a.wav"); print("DUR",round(DUR,2)); on=np.abs(vo)>.01; print("fark dB",round(20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt(((mz.buf*zar*.42)[on]**2).mean())),1))
