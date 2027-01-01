import numpy as np,cv2
from ly.bz2 import *
from ly.ren import mask,ren,L as LL
RR={(r['d'],r['b']):r for r in LL}
def bau(b):
    N=cv2.resize(np.load(f'ly/bl_{b}.npy').astype(np.float32),(1200,600),interpolation=cv2.INTER_AREA);N=np.clip(N*1.15,0,255);t=mask('blaze',b).copy();zo=np.zeros((600,1200),np.uint8)
    for (q,i),z in Z.items():
        if q==b:cv2.fillPoly(zo,[np.array(z)],1)
    zo=cv2.dilate(zo,np.ones((13,13),np.uint8))>0;h=(t[zo]>127).mean();assert h<.02,(b,h);t[zo]=np.round(N[zo]/2.125);np.save(f'ly/n/blaze__{b}.npy',t);return RR['blaze',b],t
if __name__=='__main__':
    bs=sorted({b for b,_ in Z});J=[bau(b) for b in bs]
    with Pool(4) as p:p.starmap(ren,[(r,mask('blaze',r['b']),'alt') for r,_ in J]);p.starmap(ren,J)
    P=[]
    for b in bs:
        q=[BX[k] for k in BX if k[0]==b];x0=min(z[0] for z in q);y0=min(z[1] for z in q);x1=max(z[2] for z in q);y1=max(z[3] for z in q);s=880/(x1-x0)
        o=np.hstack([cv2.resize(cv2.imread(f'ly/o/{k}_blaze__{b}.png')[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=2) for k in('alt','h')]);cv2.putText(o,b,(4,16),0,.55,(200,0,0),2);P.append(o)
    cv2.imwrite('ly/X0.jpg',np.vstack(P[:6]),[1,90]);cv2.imwrite('ly/X1.jpg',np.vstack(P[6:]),[1,90])
    from ly.mw import kach
    b='aprilia-125sx';K=kach('voltage',b);print(len(K));A=[cv2.resize(t,(1200,600)) if t.shape[:2]!=(600,1200) else t for t in K]
    a=np.array(A);M=np.median(a.max(3),0);f=lambda g,x,y,w,h:cv2.resize(np.uint8(np.clip(g[y:y+h,x:x+w],0,255)),(900,900*h//w),interpolation=2)
    r=cv2.imread(f'ly/o/h_voltage__{b}.png')
    C=[(590,70,100,80),(190,150,260,110),(960,150,200,130)]
    V=[]
    for c in C:V.append(np.hstack([f(a[0][...,::-1],*c),cv2.cvtColor(f(M,*c),8),f(r,*c)]))
    cv2.imwrite('ly/V0.jpg',np.vstack(V),[1,88])
