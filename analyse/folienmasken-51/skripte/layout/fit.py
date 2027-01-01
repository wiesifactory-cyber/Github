import cv2,numpy as np
from ly.ren import L,ren
from ly.v2 import dec
from ly.uebertrag import misch,t_dunkel
from multiprocessing import Pool
def kontur(b):
    a=cv2.imread(f'ly/o/b_buddy__{b}.png').astype(float);rot=np.clip((a[...,2]-a[...,:2].max(2)-40)/110,0,1)
    return cv2.GaussianBlur(rot,(0,0),.8)
def punkte(n):
    c,_=cv2.findContours((n>120).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);c=[x[:,0] for x in c if len(x)>14];return np.concatenate(c).astype(float) if c else None
def wert(R,V,p,c,q):
    dx,dy,s,w,sh=q;u=p-c;co,si=np.cos(w),np.sin(w);x=s*(co*u[:,0]-si*u[:,1])+sh*u[:,1]+c[0]+dx;y=s*(si*u[:,0]+co*u[:,1])+c[1]+dy
    xi=np.clip(x.round().astype(int),0,1199);yi=np.clip(y.round().astype(int),0,599);ok=V[yi,xi];return R[yi,xi][ok].sum()/max(ok.sum(),len(p)*.6)
def eine(r):
    b=r['b'];n=dec('buddy-v2',b);R=kontur(b);a=cv2.imread(f'ly/o/b_buddy__{b}.png').astype(int)
    V=cv2.erode((np.abs(a-a[4,4]).max(2)>25).astype(np.uint8),np.ones((5,5)))>0;P=(np.abs(a-a[4,4]).max(2)>25)
    G=cv2.dilate((n>120).astype(np.uint8),np.ones((11,11),np.uint8));k,l,s,_=cv2.connectedComponentsWithStats(G);neu=np.zeros_like(n);out=[];g=np.random.default_rng(1)
    for i in range(1,k):
        m=np.where(l==i,n,0).astype(np.uint8)
        if (m>120).sum()<500:neu=np.maximum(neu,m);continue
        mc=np.argwhere(m>120).mean(0)[::-1];beta=b=='beta-rr-2021' and abs(mc[1]-196)<25 and 350<mc[0]<850
        best=np.array([(33 if mc[0]<600 else -22),0,1,0,0.]) if beta else np.array([0,0,1,0,0.]);kand=[]
        for e in (1,3,5,7):
            pp=punkte(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(e,e))));kand.append((wert(R,V,pp,pp.mean(0),best),e,pp))
        w0,e0,p=max(kand,key=lambda z:z[0]);p=kand[2][2] if w0<.3 else p;c=p.mean(0);w0=wb=wert(R,V,p,c,best)
        for st,N in () if not beta else ((np.array([14,9,.08,.05,.12]),9000),(np.array([5,3,.02,.012,.02]),1500),(np.array([1.2,1.2,.006,.004,.006]),1200)):
            z=best.copy()
            for q in z+g.uniform(-1,1,(N,5))*st:
                v=wert(R,V,p,c,q)
                if v>wb:wb,best=v,q
        if not beta:best=np.array([0,0,1,0,0.])
        dx,dy,sc,w,sh=best;A=np.array([[sc*np.cos(w),-sc*np.sin(w)+sh],[sc*np.sin(w),sc*np.cos(w)]]);t=c+[dx,dy]-A@c
        neu=np.maximum(neu,cv2.warpAffine(m,np.c_[A,t],(1200,600),flags=cv2.INTER_LINEAR));out.append((int(c[0]),int(c[1]),e0,round(w0,2),round(wb,2),best.round(2).tolist()))
    neu=np.where(P,neu,0).astype(np.uint8);t=t_dunkel(misch(neu,dec('buddy',b)));np.save(f'ly/n/buddy__{b}.npy',t);ren(r,t);return b,out
if __name__=='__main__':
    with Pool(4) as p:
        for b,o in p.imap(eine,[r for r in L if r['d']=='buddy' and r['b']!='ktm-exc-2022']):
            print(b);[print('  ',*x) for x in o]
