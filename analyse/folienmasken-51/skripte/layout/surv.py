import cv2,numpy as np
from ly.v2 import dec
from grid import tile
from scipy.optimize import differential_evolution as DE
from multiprocessing import Pool
e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
Q={'rieju-mrt-2022'}
def seiten(d,b):
    m=dec(d,b);z=(m>110).astype(np.uint8);K=cv2.morphologyEx(cv2.morphologyEx(z,cv2.MORPH_OPEN,e(3)),cv2.MORPH_CLOSE,e(25));k,l,s,c=cv2.connectedComponentsWithStats(K)
    i=sorted(range(1,k),key=lambda i:-int((z*(l==i)).sum()))[:2];return [(np.where(cv2.dilate((l==j).astype(np.uint8),e(7))>0,m,0),c[j],s[j]) for j in i]
def f(a):
    b,n,src=a;S=seiten(src,b)
    if len(S)<=n:return None
    m,c,s=S[n];a=cv2.imread(f'ly/o/b_survivor__{b}.png').astype(np.float32);g=a.min(2)
    th=np.clip(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,e(7)),0,70);bh=np.clip(cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,e(5)),0,60)
    bg=cv2.erode((cv2.absdiff(a,np.full_like(a,0)+np.array([239,237,236],np.float32)).max(2)>25).astype(np.uint8),e(9));v=cv2.GaussianBlur((th+.5*bh)*bg,(0,0),.9)
    M=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);ct,_=cv2.findContours((M>110).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);p=np.vstack([x[:,0] for x in ct if len(x)>40]).astype(np.float32)/2;p=p[::max(1,len(p)//1200)]-c
    def tr(x):return np.array([[1+x[2],x[3]],[x[4],1+x[5]]])
    def w(x,V=v):
        q=p@tr(x).T+c+x[:2];return -cv2.remap(V,q[:,0].astype(np.float32).reshape(1,-1),q[:,1].astype(np.float32).reshape(1,-1),1).mean()
    V2=cv2.GaussianBlur(v,(0,0),2.5);bd=[(-18,18),(-18,18)]+[(-.16,.16)]*4
    r=DE(lambda x:w(x,V2),bd,popsize=14,maxiter=90,seed=1,tol=1e-6);x0=r.x
    r=DE(w,[(t-d,t+d) for t,d in zip(x0,(4,4,.05,.05,.05,.05))],popsize=14,maxiter=90,seed=2,tol=1e-7);T=tr(r.x);A=np.hstack([T,(c+r.x[:2]-T@c).reshape(2,1)])
    N=cv2.warpAffine(m,A,(1200,600),flags=cv2.INTER_CUBIC);N[bg==0]=0
    x,y,ww,h=s[:4];x0,y0=max(0,x-25),max(0,y-25);o=a.astype(np.uint8);q=(N[...,None]/255.)*.6;o2=(a*(1-q)+np.array([60,255,60])*q).astype(np.uint8)
    I=np.vstack([cv2.resize(t[y0:y+h+25,x0:x+ww+25],None,fx=3,fy=3,interpolation=2) for t in (o,o2)]);cv2.putText(I,f'{b} {n} {src} {-r.fun:.1f}',(5,16),0,.55,(0,0,255),2);return b,n,src,-r.fun,N,I
if __name__=='__main__':
    B=['aprilia-125sx','aprilia-2007','aprilia-2018','derbi-2012','derbi-2018','rieju-mrt-2018','rieju-mrt-2022','sherco-sm-50']
    with Pool(4) as p:R=[r for r in p.map(f,[(b,n,'tropical') for b in B for n in (0,1)],chunksize=1) if r]
    for r in R:print(r[0],r[1],round(r[3],1))
    np.savez_compressed('ly/surv.npz',**{f'{r[0]}|{r[1]}':r[4] for r in R})
    h=max(r[5].shape[0] for r in R);w=max(r[5].shape[1] for r in R);P=[np.pad(r[5],((0,h-r[5].shape[0]),(0,w-r[5].shape[1]),(0,0)),constant_values=255) for r in R];cv2.imwrite('ly/S2.jpg',tile(P,3),[1,86])
