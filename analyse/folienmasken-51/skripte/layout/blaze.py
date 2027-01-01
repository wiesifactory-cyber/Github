import cv2,sys,numpy as np
from ly.bau import *
from ly.v2 import dec
def lin(b):
    a=cv2.imread(f'ly/o/b_blaze__{b}.png').astype(np.float32);r=a[...,2]-a[...,:2].max(2)
    r3=cv2.resize(r,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    th=np.minimum(r3-cv2.morphologyEx(r3,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))),255)
    alt=dec('blaze',b);z=(alt>110).astype(np.uint8)
    # Schriftfelder: alte Folie, grob zusammengefasst
    K=cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));k,l,s,_=cv2.connectedComponentsWithStats(K);feld=np.zeros(z.shape,np.uint8)
    for i in range(1,k):
        x,y,w,h,A=s[i]
        if (z*(l==i)).sum()<60:continue
        p=cv2.findNonZero(((l==i)).astype(np.uint8));cv2.fillConvexPoly(feld,cv2.convexHull(p),1)
    f3=cv2.resize(feld,None,fx=3,fy=3,interpolation=0)
    m=((th>38)&(f3>0)).astype(np.uint8);k,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    keep=np.array([False]+[max(s[i][2],s[i][3])>=24 for i in range(1,k)]);m=np.where(keep[l],np.clip((th-22)*5,0,255),0).astype(np.uint8)
    N=cv2.resize(m,(1200,600),interpolation=cv2.INTER_AREA);N=np.clip(N*1.5,0,255).astype(np.uint8)
    return alt,N,feld
if __name__=='__main__':
    P=[]
    for b in sorted({r['b'] for r in L}):
        alt,N,feld=lin(b);a=cv2.imread(f'ly/o/b_blaze__{b}.png').astype(float)*.6;o=[]
        for M in (alt,N):
            q=M[...,None]/255.;o.append((a*(1-q)+np.array([90,255,90])*q).astype(np.uint8))
        o[1][cv2.morphologyEx(feld,cv2.MORPH_GRADIENT,np.ones((3,3)))>0]=(255,120,0)
        I=np.hstack(o);cv2.putText(I,b,(10,590),0,.8,(0,200,255),2);P.append(I)
    cv2.imwrite('ly/B1.jpg',np.vstack(P[:6]),[1,85]);cv2.imwrite('ly/B2.jpg',np.vstack(P[6:]),[1,85])
