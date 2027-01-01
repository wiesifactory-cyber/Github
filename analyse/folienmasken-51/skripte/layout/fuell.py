import cv2,sys,numpy as np
from ly.ren import L,ren,bild
from ly.v2 import dec
from ly.uebertrag import t_dunkel
from ly.ren import mask
S=3
def barr(a,d):
    a=a.astype(float);mn,mx=a.min(2),a.max(2)
    if d=='buddy':return a[...,2]-a[...,:2].max(2)>38
    if d in('voltage',):return mn>105
    if d in('influ-black',):return (mn>75)
    if d=='influ':return (mn>120)|((mx-mn<60)&(mx>70))
    if d=='survivor':return (mn>150)|(a[...,2]>150)
def zellen(d,b):
    a=cv2.imread(f'ly/o/b_{d}__{b}.png');g=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    P=cv2.resize((np.abs(a.astype(int)-a[4,4]).max(2)>25).astype(np.uint8),None,fx=S,fy=S,interpolation=0)>0
    frei=(~barr(g,d)&P).astype(np.uint8);return cv2.connectedComponentsWithStats(frei,connectivity=4)
def ergaenze(d,b,max_f=3.2):
    o=dec(d,b);k,l,s,_=zellen(d,b);O=cv2.resize(o,None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)>110
    zahl=np.bincount(l[O],minlength=k);neu=np.zeros(l.shape,np.uint8);log=[]
    for i in range(1,k):
        A=s[i,4]
        if A<150 or zahl[i]<.3*A:continue
        neu[l==i]=255;log.append((A//9,round(zahl[i]/A,2),*(s[i,:2]//S)))
    neu=cv2.morphologyEx(neu,cv2.MORPH_CLOSE,np.ones((3,3)));N=cv2.resize(neu,(1200,600),interpolation=cv2.INTER_AREA)
    return o,N,log
if __name__=='__main__':
    from grid import tile
    P=[]
    for z in sys.argv[2:]:
        d,b=z.split(':');o,N,log=ergaenze(d,b);a=cv2.imread(f'ly/o/b_{d}__{b}.png').astype(float)
        def ue(m):q=m[...,None]/255.;return (a*(1-q*.75)+np.array([60,255,60])*q*.75).astype(np.uint8)
        ys,xs=np.where((o>100)|(N>100));y0,y1,x0,x1=max(0,ys.min()-10),ys.max()+10,max(0,xs.min()-10),xs.max()+10
        for m in (o,N):
            q=ue(m)[y0:min(y1,400),x0:x1];f=900/q.shape[1];q=cv2.resize(q,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC);cv2.putText(q,z,(4,14),0,.5,(0,0,255),1,16);P.append(q)
    H=0;rows=[]
    for i in range(0,len(P),2):h=max(P[i].shape[0],P[i+1].shape[0]);rows.append(np.hstack([P[i],P[i+1]]))
    cv2.imwrite(sys.argv[1],np.vstack(rows),[1,86])
