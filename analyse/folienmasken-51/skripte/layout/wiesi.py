import cv2,sys,numpy as np
from ly.v2 import dec
from ly.surv import seiten,e
from grid import tile
from scipy.optimize import differential_evolution as DE
from multiprocessing import Pool
G=[[(313,189.5),(337,193),(332.5,199),(346,196),(352.5,197),(354.5,205),(361.5,199),(378,201.5),(357,222.5),(341,220),(337.5,208),(317.5,216),(297,212),(314,195)],
[(378.5,201.5),(404,205.5),(383,228),(362,223.5),(379,206)],
[(404.5,205.5),(457,215),(452,219.5),(425,215),(421.5,218.5),(443,222.5),(438,227.5),(416.5,223.5),(414,226.5),(446,231.5),(442,237),(394,229.5),(392,223.5),(404.5,210.5)],
[(457,215),(514,224),(509,230),(491,229),(491,226),(479,224.5),(476.5,227.5),(506,233),(498,241.5),(489.5,245.5),(442,237),(447,231.3),(465,233),(466.5,236),(477,238),(480,234),(450,228.5),(458,220.5)],
[(514,224),(541,229.5),(520,250.5),(498,247),(514,230.5)]]
G=[np.array(g,float) for g in G];C0=np.vstack(G).mean(0);G=[g-C0 for g in G]
t0=np.arctan2(41,228);R0=np.array([[np.cos(t0),np.sin(t0)],[-np.sin(t0),np.cos(t0)]]);G=[g@R0.T for g in G]   # Grundlinie waagrecht
def kante(g,n):
    o=[]
    for a,b in zip(g,np.roll(g,-1,0)):
        L=np.hypot(*(b-a));o.append(a+(b-a)*np.linspace(0,1,max(2,int(L/n)),endpoint=False)[:,None])
    return np.vstack(o)
E_=np.vstack([kante(g,1.) for g in G])
def AT(x):
    c,s=np.cos(x[2]),np.sin(x[2]);return np.array([[c,-s],[s,c]])@np.array([[x[3],x[5]],[0,x[4]]])
def karte(b):
    a=cv2.imread(f'ly/o/b_survivor__{b}.png').astype(np.float32);g=a.min(2)
    th=np.clip(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,e(7)),0,60);bh=np.clip(cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,e(5))-12,0,40)
    bg=cv2.erode((cv2.absdiff(a,np.full_like(a,0)+np.array([239,237,236],np.float32)).max(2)>25).astype(np.uint8),e(7));return a,cv2.GaussianBlur(np.maximum(th,bh),(0,0),.7)*bg
def f(j):
    b,n=j;S=seiten('tropical',b);m,c,s=S[n];a,v=karte(b);p=np.argwhere(m>60)[:,::-1].astype(float);u=np.linalg.svd(p-p.mean(0),full_matrices=False)[2][0];w0=np.arctan2(u[1],u[0])
    if np.cos(w0)<0:w0+=np.pi
    if b=='derbi-2018' and c[1]<300 :w0+=np.pi
    L=np.ptp((p-p.mean(0))@u)/235;c=p.mean(0);V2=cv2.GaussianBlur(v,(0,0),2.2);V1=cv2.GaussianBlur(v,(0,0),.9)
    def w(x,V):
        q=(E_@AT(x).T+x[:2]);return -cv2.remap(V,q[:,0].astype(np.float32).reshape(1,-1),q[:,1].astype(np.float32).reshape(1,-1),1).mean()
    best=None
    for sd in (1,2,3):
        r=DE(w,[(c[0]-45,c[0]+45),(c[1]-28,c[1]+28),(w0-.2,w0+.2),(L*.72,L*1.4),(L*.65,L*1.5),(-.5,.5)],args=(V2,),popsize=18,maxiter=140,seed=sd,tol=1e-7,polish=False);x=r.x
        d=np.array([4,4,.03,.05*L,.08*L,.08]);r=DE(w,list(zip(x-d,x+d)),args=(V1,),popsize=14,maxiter=90,seed=sd,tol=1e-7)
        if best is None or r.fun<best.fun:best=r
    T=AT(best.x);return b,n,-best.fun,[g@T.T+best.x[:2] for g in G]
def male(P,strich=1.9):
    M=np.zeros((4800,9600),np.uint8);q=[np.round(p*8).astype(np.int32) for p in P]
    for z in q:cv2.fillPoly(M,[z],255)
    cv2.polylines(M,q,True,0,int(strich*8));return cv2.resize(M,(1200,600),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    B=['aprilia-125sx','aprilia-2007','aprilia-2018','beta-rr-2021','derbi-2012','derbi-2018','rieju-mrt-2018','rieju-mrt-2022','sherco-sm-50']
    with Pool(4) as p:R=p.map(f,[(b,n) for b in B for n in (0,1)],chunksize=1)
    import pickle;pickle.dump(R,open('ly/wiesi.pkl','wb'));I=[]
    for b,n,s,P in R:
        print(b,n,round(s,1));a=cv2.imread(f'ly/o/b_survivor__{b}.png');q=np.vstack(P);x0,y0=np.maximum(q.min(0)-12,0).astype(int);x1,y1=(q.max(0)+12).astype(int);c=cv2.resize(a[y0:y1,x0:x1],None,fx=3.2,fy=3.2,interpolation=2);o=c.copy()
        cv2.polylines(o,[np.round((p-[x0,y0])*3.2).astype(np.int32) for p in P],True,(0,255,0),2,16);v=np.vstack([c,o]);cv2.putText(v,f'{b} {n} {s:.1f}',(4,16),0,.55,(0,0,255),2);I.append(v)
    h=max(i.shape[0] for i in I);w=max(i.shape[1] for i in I)
    I=[np.pad(i,((0,h-i.shape[0]),(0,w-i.shape[1]),(0,0)),constant_values=255) for i in I];cv2.imwrite('ly/S3.jpg',tile(I,3),[1,86])
