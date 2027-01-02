import numpy as np, json, fast_simplification as fs, struct
from hareket import *
D='mh/makehuman/data/'
V=[];F={};g=None
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): g=l.split()[1]
    elif l.startswith('f '): F.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
V=np.array(V)
def hedef(f,w):
    for l in open(D+'targets/macrodetails/'+f):
        q=l.split()
        if len(q)==4 and q[0][0]!='#': V[int(q[0])]+=w*np.array([float(x) for x in q[1:]])
hedef('caucasian-male-young.target',1); hedef('universal-male-young-averagemuscle-averageweight.target',.35); hedef('universal-male-young-maxmuscle-averageweight.target',.65)
S=json.load(open(D+'rigs/default.mhskel')); W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
J=lambda b,u='head':V[S['joints'][f'{b}____{u}']].mean(0)
# --- indirgenmiş iskelet
KM=['Hips','LowerBack','Spine','Spine1','Neck1','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot']
ATA=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,0,17,18]
def es(b):
    s='Left' if b.endswith('.L') else 'Right'; a=b.split('.')[0]
    for k,v in [('clavicle','Shoulder'),('shoulder','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('wrist','Hand'),('metacarpal','Hand'),('finger','Hand'),('upperleg','UpLeg'),('lowerleg','Leg'),('foot','Foot'),('toe','Foot')]:
        if a.startswith(k): return s+v
    return {'root':'Hips','pelvis':'Hips','spine05':'Hips','spine04':'LowerBack','spine03':'Spine','spine02':'Spine1','spine01':'Spine1','breast':'Spine1','neck01':'Neck1','neck02':'Neck1','neck03':'Neck1'}.get(a,'Head')
# parmakları kabzaya kapat
def R_ax(a,t): a=a/np.linalg.norm(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
VW=np.zeros((len(V),len(KM)));kok={}
for b,l in W.items():
    for i,w in l: VW[i,KM.index(es(b))]+=w
Wd={b:dict(map(tuple,l)) for b,l in W.items()}
for s in 'LR':
    yn=np.cross(J(f'finger2-1.{s}')-J(f'finger5-1.{s}'),J(f'finger3-1.{s}')-J(f'wrist.{s}'));yn/=np.linalg.norm(yn);yn*=-1 if yn[1]>0 else 1    # avuç içi yönü
    for p in range(1,6):
        M=[(np.eye(3),np.zeros(3))];Bn=[f'finger{p}-{k}.{s}' for k in (1,2,3)];Vy=V.copy();R=np.eye(3);o=None;x0=None
        pos=[J(b) for b in Bn]; d=J(Bn[0],'tail')-pos[0]; ek=np.cross(d,yn); T=[]
        R=np.eye(3);p0=pos[0]
        for k in range(3):
            if k: p0=p0+R@(pos[k]-pos[k-1])
            R=R_ax(ek,(.35 if p==1 else 1.15))@R; T.append((R.copy(),p0.copy(),pos[k]))
        for b,(R,a,c) in zip(Bn,T):
            for i,w in Wd[b].items(): Vy[i]+=w*((R@(V[i]-c)+a)-V[i])
        V[:]=Vy
P0=np.array([J(b) for b in ['root','spine04','spine03','spine02','neck01','head','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','clavicle.R','upperarm01.R','lowerarm01.R','wrist.R','upperleg01.L','lowerleg01.L','foot.L','upperleg01.R','lowerleg01.R','foot.R']])
UC={6:7,7:8,8:9,10:11,11:12,12:13,14:15,15:16,17:18,18:19}
yer0=V[F['body']].reshape(-1,3)[:,1].min(); BOY=V[np.unique(np.concatenate([np.array(f) for f in F['body']]))][:,1].max()-yer0; OL=1.8/BOY; print('boy',BOY)
# --- hareketler
def kisa(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c); return np.eye(3) if s<1e-6 else R_ax(c,np.arctan2(s,a@b))
def quat(R):
    from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(R).as_quat()
def klip(yol,a,b,hiz=1.,kapa=.22,fps=60):
    B=bvh(yol);G0,PP0=dunya(B,0); cad=dict(zip(['Hips','LowerBack','Spine','Spine1','Neck1','Head'],['Hips','LowerBack','Spine','Spine1','Neck1','Head']))
    Al=[np.eye(3) for _ in KM]
    for i,j in UC.items():
        if KM[i].endswith('Shoulder'): continue
        Al[i]=kisa(P0[j]-P0[i],PP0[KM[j]]-PP0[KM[i]])
    for i in (9,13): Al[i]=Al[i-1]
    ol=BOY*.53/PP0['Hips'][1]; n=int((b-a)/120*fps/hiz); K=int(kapa*fps); X=[]
    for q in range(n+K): X.append(dunya(B,min(len(B[4])-1,int(round(a+q*120/fps*hiz)))))
    fw=np.mean([x[0]['Spine1']@[0,0,1] for x in X],0) if 'sword' in yol or '02_0' in yol else 0; y=np.arctan2(fw[0],fw[2]); Y=rot('Y',-np.degrees(y))
    GG=np.array([[Y@x[0][k]@G0[k].T@Al[i] for i,k in enumerate(KM)] for x in X]); hp=np.array([Y@x[1]['Hips'] for x in X])*ol
    t=np.arange(len(hp)); egim=np.polyfit(t,hp[:,[0,2]],1); hp[:,[0,2]]-=np.outer(t,egim[0])+egim[1]
    Q=np.array([quat(g) for g in GG.reshape(-1,3,3)]).reshape(len(X),len(KM),4)
    from scipy.spatial.transform import Rotation as Ro
    for q in range(K):      # döngüyü kapat
        w=(q+.5)/K; w=w*w*(3-2*w); A=Q[n+q];C=Q[q].copy();C*=np.sign((A*C).sum(1,keepdims=True)); Q[q]=A*(1-w)+C*w; hp[q]=hp[n+q]*(1-w)+hp[q]*w
    Q=Q[:n]/np.linalg.norm(Q[:n],axis=2,keepdims=True); return Ro.from_quat(Q.reshape(-1,4)).as_matrix().reshape(n,-1,3,3),hp[:n]
def fk(G,hp):
    P=np.zeros((len(G),len(KM),3))
    for i,a in enumerate(ATA): P[:,i]=hp if a<0 else P[:,a]+np.einsum('nij,j->ni',G[:,a],P0[i]-P0[a])
    return P
KL={}
KL['kos']=klip('cmu/data/002/02_03.bvh',1,97)
KL['d1']=klip('cmu/data/002/02_08.bvh',390,690,1.25); KL['d2']=klip('cmu/data/002/02_07.bvh',46,316,1.2); KL['d3']=klip('cmu/data/002/02_09.bvh',150,480,1.35)
KL['dur']=klip('cmu/data/002/02_09.bvh',1,120,.5)
def yon(G,i,uc):      # kemiği verilen dünya yönüne çevir (alt kemik de döner)
    d=P0[UC[i]]-P0[i]; return kisa(d,np.array(uc,float))
# sevinç: kılıç havada
G,h=KL['dur'];n=50;G=np.repeat(G[:1],n,0).copy();h=np.repeat(h[:1],n,0).copy()
for q in range(n):
    s=np.sin(q/n*6.2832); G[q,11]=yon(G,11,[-.45,.85+.12*s,.15]);G[q,12]=yon(G,12,[-.12+.1*s,1,.10]);G[q,13]=G[q,12]; G[q,7]=yon(G,7,[.75,.25+.2*s,.3]);G[q,8]=yon(G,8,[.25,.9,.25]);G[q,9]=G[q,8]; h[q,1]+=.10*abs(s)
KL['sevin']=(G,h)
# düşme: diz çöküp sırtüstü / yana
from scipy.spatial.transform import Rotation as Ro, Slerp
G0,h0=KL['dur'][0][0],KL['dur'][1][0]; yat=rot('X',-88); sir=rot('Z',0)
def poz(ust,kol,bac,egil): 
    A=np.repeat(np.eye(3)[None],20,0); 
    for i in range(6): A[i]=rot('X',egil)
    for i,u in kol.items(): A[i]=yon(None,i,u)
    for i,u in bac.items(): A[i]=yon(None,i,u)
    A[9]=A[8];A[13]=A[12]; return np.array([ust@a for a in A])
k1=poz(rot('X',-12),{7:[.8,-.2,.5],8:[.5,.3,.8],11:[-.8,.1,.4],12:[-.5,.6,.6]},{14:[.15,-.75,.65],15:[.05,-.7,-.7],17:[-.2,-.8,.5],18:[-.05,-.6,-.8]},-14)
k2=poz(yat,{7:[.95,-.25,-.15],8:[.9,.3,.0],11:[-.9,.35,-.2],12:[-.6,.8,-.1]},{14:[.35,-.9,.32],15:[.1,-.8,-.55],17:[-.3,-1,.02],18:[-.2,-1,-.05]},-3)
_P=fk(*KL['dur']);DK=np.minimum(_P[:,16,1],_P[:,19,1]).min()-(P0[16,1]-yer0);DK=DK
T=[0,.30,.62,.74,1.]; Hh=[h0[1]-DK,5.6,1.25,1.45,1.25]; HZ=[0,-.8,-3.6,-3.9,-4.]
k2b=np.array([rot('X',4)@a for a in k2]); n=44; sl=[Slerp(T,Ro.from_matrix(np.array([G0[i],k1[i],k2b[i],k2[i],k2[i]]))) for i in range(20)]; u=np.linspace(0,1,n); u2=u**1.25
G=np.stack([s(u2).as_matrix() for s in sl],1); h=np.stack([0*u,np.interp(u2,T,Hh),np.interp(u2,T,HZ)],1); KL['dus']=(G,h)
MX=[];BAS={}
yr=None
for k,(G,h) in KL.items():
    TABAN={q:0 if q!='x' else 0 for q in KL}
    P=fk(G,h); ay=np.minimum(P[:,16,1],P[:,19,1]); 
    if k in('kos',): kay=np.percentile(ay,8)-(P0[16,1]-yer0)
    elif k=='dus': kay=0
    else: kay=ay.min()-(P0[16,1]-yer0)
    if k=='dur': KD=kay
    if k!='dus': P[:,:,1]-=kay
    BAS[k]=[len(MX),len(G)]
    for q in range(len(G)):
        m=np.zeros((20,3,4)); m[:,:,:3]=G[q]; m[:,:,3]=(P[q]-np.einsum('nij,nj->ni',G[q],P0))*OL; m[:,1,3]+=0; MX.append(m)
    print(k,len(G),'el',P[0,13]*OL)
MX=np.array(MX,np.float32)      # konum: x' = G (x*OL) + t ; x zaten OL ile ölçekli
# 'dus' için zemin: y=0 taban; diğerlerinde taban yer0 değil 0
# --- gövde parçaları
def ucg(fs_):
    o=[]
    for f in fs_:
        for i in range(1,len(f)-1): o.append((f[0],f[i],f[i+1]))
    return np.array(o)
def nor(v,f):
    n=np.zeros_like(v); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,i],c) for i in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
PAR=[]      # (v, f, w20, rk fonksiyonu sonucu, hedef yakın, hedef uzak)
def sec(ad,tut,sis=0,renk=None,hy=1,hu=.2):
    f=ucg(F[ad]); m=tut(V[f].mean(1)) if tut else np.ones(len(f),bool); f=f[m]; u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,3); v=V[u].copy(); n=nor(v,f); v=v+n*sis; PAR.append([v,f,VW[u]/(VW[u].sum(1,keepdims=True)+1e-9),(renk(v,n,VW[u]) if renk.__code__.co_argcount==3 else renk(v,n)),hy,hu])
def katı(v,f,kem,renk,hy=1,hu=1): v=np.array(v,float);w=np.zeros((len(v),20));w[:,KM.index(kem)]=1; PAR.append([v,np.array(f),w,np.repeat(np.array(renk,float)[None],len(v),0),hy,hu])
dz=P0[15,1]
sb=lambda c:(lambda v,n:np.repeat(np.array(c,float)[None],len(v),0))
el=P0[13]; boyun=P0[4]
bil=abs(P0[9,0]);bas=P0[5]
print('eklem',dict(zip(KM,np.round(P0,2).tolist())))
DIRS=lambda c:c
# ten: baş + boyun + eller
sec('body',lambda c:c[:,1]>P0[4,1]-.35,0,sb([.62,.40,.28,5]),1,.10)
kolR=lambda c,i:((c-P0[i])@((P0[i]-P0[i-1])/np.linalg.norm(P0[i]-P0[i-1])))
sec('body',lambda c:((kolR(c,9)>-.25)&(c[:,0]>2))|((kolR(c,13)>-.25)&(c[:,0]<-2)),.05,sb([.62,.40,.28,5]),.55,.10)
for s in 'lr': sec(f'helper-{s}-eye',None,0,sb([.9,.9,.88,6]),1,.3)
# çizme (ayak)
from scipy.spatial import ConvexHull
_b=np.unique(ucg(F['body']))
for sg,ib in ((1,16),(-1,19)):
    for a,bb,kk in ((-99,P0[16,1]+.1,ib),(P0[16,1]-.15,P0[16,1]+1.3,ib-1)):
        q=_b[(V[_b][:,1]>a)&(V[_b][:,1]<bb)&(V[_b][:,0]*sg>0)]; p_=V[q]; o_=p_.mean(0); hl=ConvexHull(p_); ix=hl.simplices.copy(); cc=p_[ix].mean(1); nn_=np.cross(p_[ix[:,1]]-p_[ix[:,0]],p_[ix[:,2]]-p_[ix[:,0]]); tr=((cc-o_)*nn_).sum(1)<0; ix[tr]=ix[tr][:,::-1]; uu,iv=np.unique(ix,return_inverse=True); vv=p_[uu]; vv=vv+(vv-o_)/np.linalg.norm(vv-o_,axis=1,keepdims=True)*.14; w=np.zeros((len(vv),20));w[:,kk]=1
        PAR.append([vv,iv.reshape(-1,3),w,np.repeat(np.array([[.20,.12,.07,0]]),len(vv),0),.35,.2])
def takim(v,n,w):
    r=np.zeros((len(v),4)); kol=(w[:,[7,8,9,11,12,13]].sum(1)>.5)
    r[:]=[1,1,1,1]
    r[kol]=[.50,.52,.57,4]; bac=(v[:,1]<P0[14,1]-.9)&~kol; r[bac]=[.33,.28,.22,0]; r[bac&(v[:,1]<dz-1.9)]=[.15,.085,.05,0]; return r
sec('helper-tights',lambda c:(c[:,1]>P0[16,1]+.1)&(c[:,1]<P0[4,1]+.25)&((c[:,1]>P0[1,1]-.9)|(c[:,1]<dz+.9)|(np.abs(c[:,0])>3)),.13,takim,.55,.16)
sec('helper-skirt',lambda c:(c[:,1]>dz-.2),.10,sb([1,1,1,1]),1,.35)
# --- zırh (katı)
def dondur(prof,n,yat=(1,1),k=6.28319,bas_=0):      # profil [(r,y)]
    v=[];f=[];m=len(prof);tam=k>6.28;nn=n if tam else n+1
    for i in range(nn):
        a=bas_+k*i/n
        for r,y in prof: v.append([np.sin(a)*r*yat[0],y,np.cos(a)*r*yat[1]])
    for i in range(n):
        for j in range(m-1): a,b=i*m+j,((i+1)%nn)*m+j; f+=[(a,b,b+1),(a,b+1,a+1)]
    return np.array(v),f
def kutu(w,h,d,x=0,y=0,z=0):
    v=[[sx*w/2+x,sy*h/2+y,sz*d/2+z] for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; return np.array(v),[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
bm=V[np.unique(ucg(F['body']))]; km=bm[bm[:,1]>P0[5,1]]; tepe=bm[:,1].max(); goz=V[np.unique(ucg(F['helper-l-eye']))].mean(0); hc=np.array([0,0,(km[km[:,1]>goz[1]][:,2].max()+km[km[:,1]>goz[1]][:,2].min())/2]); gr=(km[km[:,1]>goz[1]+.2][:,0].max()); dr=(km[km[:,1]>goz[1]+.3][:,2].max()-km[km[:,1]>goz[1]+.3][:,2].min())/2; kas=goz[1]+.36; print('baş',tepe,goz,gr,dr)
yt=(1,dr/gr)
v,f=dondur([(gr*1.13,kas),(gr*1.14,kas+.35),(gr*1.05,kas+.75),(gr*.80,kas+1.15),(gr*.42,kas+1.5),(.04,kas+1.95)],18,yt); katı(v+hc,f,'Head',[.66,.69,.75,2],1,.5)
v,f=dondur([(gr*1.11,kas-.04),(gr*1.20,kas-.02),(gr*1.20,kas+.22),(gr*1.13,kas+.24)],18,yt); katı(v+hc,f,'Head',[.85,.62,.22,2],1,.4)
v,f=kutu(.17,1.0,.10,0,kas-.35,hc[2]+dr*1.19); katı(v,f,'Head',[.66,.69,.75,2])
v,f=dondur([(.02,0),(.16,.05),(.20,.35),(.13,.8),(.02,1.15)],8,(1,1)); v[:,2]-=v[:,1]**2*.35; katı(v+[0,kas+1.9,hc[2]],f,'Head',[1,1,1,1],1,.6)
# zincir başlık (yüz açık)
v,f=dondur([(gr*1.07,kas+.05),(gr*1.12,kas-.7),(gr*1.10,kas-1.4),(gr*1.35,kas-2.0),(gr*2.3,kas-2.55)],16,(1,dr/gr*.98),4.6,.84); katı(v+hc+[0,0,-.03],f,'Head',[.48,.50,.55,4],1,.5)
# omuzluk, kolluk
for s,a,b,c in [(1,'LeftArm',7,8),(-1,'RightArm',11,12)]:
    d=P0[c]-P0[b];d/=np.linalg.norm(d); y=np.array([0,1,0.]);R=kisa(y,d)
    for k,(r,ofs) in enumerate([(.98,-.30),(.86,.28),(.74,.80)]):
        v,f=dondur([(.10 if k==0 else r*.8,-.34),(r*.72,-.26),(r*.97,.0),(r,.40),(r*.94,.46)],12); katı(v@R.T+P0[b]+d*ofs,f,a,[.66,.69,.75,2] if k!=1 else [.80,.58,.20,2],1,.35 if k==0 else .25)
    w=c+1;d=P0[w]-P0[c];L=np.linalg.norm(d);d/=L;R=kisa(y,d); v,f=dondur([(.60,L*.25),(.64,L*.35),(.47,L*.92),(.50,L*.97)],10); katı(v@R.T+P0[c],f,a.replace('Arm','ForeArm'),[.30,.18,.10,0],1,.4)
# kemer + toka
tm=V[np.unique(ucg(F['helper-tights']))]; by=P0[1,1]-.15; kb=tm[(abs(tm[:,1]-by)<.25)&(abs(tm[:,0])<2)]; kx,kz0,kz1=abs(kb[:,0]).max(),kb[:,2].min(),kb[:,2].max()
v,f=dondur([(1,-.20),(1.07,-.18),(1.07,.18),(1,.20)],20,(kx+.22,(kz1-kz0)/2+.22)); katı(v+[0,by,(kz0+kz1)/2],f,'LowerBack',[.20,.11,.06,0],1,.4); v,f=kutu(.42,.46,.12,0,by,kz1+.28); katı(v,f,'LowerBack',[.9,.66,.24,2])
# çapraz kayış, kın
v,f=kutu(.20,4.6,.14); R=rot('Z',14)@rot('X',-24); katı(v@R.T+[kx+.35,by-2.0,-.6],f,'Hips',[.16,.09,.05,0])
# göğüs arması: açık renk şerit (kumaş)
# pelerin
n1,n2=7,8; gg=tm[(abs(tm[:,1]-P0[7,1])<.4)&(abs(tm[:,0])<1)][:,2].min(); v=[];f=[]
for j in range(n2):
    q=j/(n2-1)
    for i in range(n1): x=(i/(n1-1)-.5)*2; v.append([x*(1.45+1.15*q),P0[7,1]+.35-7.4*q,gg-.42-1.5*q**1.3+.30*(1-x*x)*-1+.22*np.cos(x*9)*q])
for j in range(n2-1):
    for i in range(n1-1): a=j*n1+i; f+=[(a,a+1,a+n1+1),(a,a+n1+1,a+n1)]
v=np.array(v); w=np.zeros((len(v),20)); q=np.clip((P0[7,1]-v[:,1])/7,0,1); w[:,3]=1-.55*q; w[:,0]=.55*q; PAR.append([v,np.array(f),w,np.repeat(np.array([[.92,.92,.92,7.]]),len(v),0),1,.6])
# kalkan: ön kola paralel
d=(P0[9]-P0[8]);d/=np.linalg.norm(d); dis=np.array([.35,.45,.8]);dis-=d*(dis@d);dis/=np.linalg.norm(dis); yan=np.cross(d,dis);B=np.stack([yan,dis,d],1); c=P0[8]+d*1.5+dis*.72
for prof,rk,hu in [([(.02,.34),(.8,.30),(1.6,.16),(2.28,-.04)],[1,1,1,8],.45),([(2.2,-.10),(2.44,-.10),(2.46,.06),(2.24,.06)],[.66,.69,.75,2],.4),([(.02,.72),(.28,.64),(.46,.40),(.52,.28)],[.85,.62,.22,2],.5),([(.02,.1),(2.25,-.12)],[.30,.19,.10,0],.4)]:
    v,f=dondur(prof,20); katı(v@B.T+c,f,'LeftForeArm',rk,1,hu)
# kılıç: sağ el, kabzaya dik
d=(P0[13]-P0[12]);d/=np.linalg.norm(d); pm=V[np.array(S['joints']['finger3-1.R____head'])].mean(0); ek=np.cross(d,[0,1,0.]);ek/=np.linalg.norm(ek); il=(V[np.array(S['joints']['finger2-1.R____head'])].mean(0)-V[np.array(S['joints']['finger5-1.R____head'])].mean(0));il-=d*(il@d);il/=np.linalg.norm(il); il=il*.93+d*.37;il/=np.linalg.norm(il);yn=np.cross(il,d);yn/=np.linalg.norm(yn);d2=np.cross(yn,il);B=np.stack([d2,il,yn],1);c=P0[13]+d*.95+np.array([0,-.28,0])
v=[];pr=[(-.0,.9),(.0,7.6),(.0,8.5)];bl=[]
for y,g_ in [(.75,.31),(7.2,.24),(8.6,.01)]: bl+=[[g_,y,0],[0,y,.075],[-g_,y,0],[0,y,-.075]]
f=[]
for j in range(2):
    for i in range(4): a,b=j*4+i,j*4+(i+1)%4; f+=[(a,a+4,b+4),(a,b+4,b)]
# düz gölgeli bıçak
bl=np.array(bl);f=np.array(f);bv=bl[f].reshape(-1,3);bf=np.arange(len(bv)).reshape(-1,3)
katı(bv@B.T+c,bf,'RightHand',[.86,.89,.95,2])
for w_,h_,d_,y,rk in [(1.75,.22,.26,.66,[.85,.62,.22,2]),(.20,1.25,.20,0,[.20,.11,.06,0]),(.38,.34,.34,-.72,[.85,.62,.22,2])]: v,f=kutu(w_,h_,d_,0,y,0); katı(v@B.T+c,f,'RightHand',rk)
# --- birleştir, iki ayrıntı düzeyi
def paket(k):
    O=[[],[],[],[],[]];o=0;IX=[]
    for v,f,w,r,hy,hu in PAR:
        h=(hy,hu,max(.05,hu*.30))[k]; v0,f0=v,f
        if h<1 and len(f)>(24 if k==2 else 12):
            a=np.repeat(0,len(v)); v1,f1=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=float(1-h)); 
            from scipy.spatial import cKDTree; nn=cKDTree(v).query(v1)[1]; v,f,w,r=v1.astype(float),f1,w[nn],r[nn]
        n=nor(v,f); s=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,s,1); ww/=ww.sum(1,keepdims=True)
        O[0].append(v*OL);O[1].append(n);O[2].append(s);O[3].append(ww);O[4].append(r);IX.append(f+o);o+=len(v)
    return [np.concatenate(x) for x in O]+[np.concatenate(IX)]
par={};buf=b''
def ekle(ad,a,t):
    global buf; a=np.asarray(a,t); buf+=b'\0'*((4-len(buf)%4)%4); par[ad]=[len(buf),a.size,a.dtype.str[1:]];buf+=a.tobytes()
for k,ad in enumerate('YUZ'):
    p=paket(k); print(ad,'köşe',len(p[0]),'üçgen',len(p[5]))
    for x,n,t in zip(p,['pos','nor','kem','agr','rk','ix'],['<f4']*5+['<u2']): ekle(ad+n,x,t)
ekle('mx',MX,'<f4')
json.dump({'par':par,'klip':BAS,'kare':len(MX),'goz':(goz*OL).tolist(),'boy':1.8,'kas':kas*OL,'yer0':yer0*OL,'agiz':(J('oris05')*OL).tolist(),'cene':(J('jaw','tail')*OL).tolist()},open('asker.json','w')); open('asker.bin','wb').write(buf); print(len(buf)/1e6,'MB',BAS)
