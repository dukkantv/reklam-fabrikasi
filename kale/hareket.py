import numpy as np
def rot(ax,d):
    d=np.radians(d); c,s=np.cos(d),np.sin(d); return np.array({'X':[[1,0,0],[0,c,-s],[0,s,c]],'Y':[[c,0,s],[0,1,0],[-s,0,c]],'Z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def bvh(yol):
    L=open(yol).read().split('\n'); ad=[];ata=[];of=[];kan=[];yig=[];i=0;son=False
    while not L[i].startswith('MOTION'):
        q=L[i].split()
        if q and q[0] in('ROOT','JOINT'): ad.append(q[1]);ata.append(yig[-1] if yig else -1);of.append(None);kan.append([]);cur=len(ad)-1
        elif q and q[0]=='End': son=True
        elif q and q[0]=='{': yig.append(-9 if son else cur)
        elif q and q[0]=='}': son=False if yig.pop()==-9 else son
        elif q and q[0]=='OFFSET' and not son: of[cur]=[float(v) for v in q[1:]]
        elif q and q[0]=='CHANNELS': kan[cur]=q[2:]
        i+=1
    D=np.array([[float(v) for v in l.split()] for l in L[i+3:] if l.strip()]); return ad,ata,np.array(of),kan,D
def dunya(b,f):
    ad,ata,of,kan,D=b; v=D[f];k=0;G={};P={}
    for j,n in enumerate(ad):
        R=np.eye(3);t=of[j].copy()
        for c in kan[j]:
            if c.endswith('position'): t['XYZ'.index(c[0])]=v[k]
            else: R=R@rot(c[0],v[k])
            k+=1
        if ata[j]<0: G[n]=R;P[n]=t
        else: a=ad[ata[j]];G[n]=G[a]@R;P[n]=P[a]+G[a]@of[j]
    return G,P
