import numpy as np,cv2
from ly.mw import ink,L
from multiprocessing import Pool
S=3
def grat(M,n=24,ab=2.0,lang=7):
    "heller als beide Seiten, entlang der Linie gemittelt"
    G=cv2.resize(M.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);h,w=G.shape;best=np.zeros_like(G);r=int(lang*S/2)
    for k in range(n):
        t=np.pi*k/n;dx,dy=np.cos(t),np.sin(t);K=np.zeros((2*r+1,2*r+1),np.float32);cv2.line(K,(round(r-dx*r),round(r-dy*r)),(round(r+dx*r),round(r+dy*r)),1,1);K/=K.sum()
        A=cv2.filter2D(G,-1,K);sh=lambda s:cv2.warpAffine(A,np.float32([[1,0,s*dy*ab*S],[0,1,-s*dx*ab*S]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
        best=np.maximum(best,np.minimum(A-sh(1),A-sh(-1)))
    return np.clip(best,0,1)
def f(b):
    n,M=ink('blaze',b);M=cv2.resize(M.astype(np.float32),(1200,600)) if M.shape!=(600,1200) else M
    R=grat(M);np.save(f'ly/gr_{b}.npy',R.astype(np.float16));np.save(f'ly/ink_{b}.npy',M.astype(np.float16));return b,n
if __name__=='__main__':
    bs=sorted({r['b'] for r in L if r['d']=='blaze'})
    with Pool(4) as p:print(p.map(f,bs,chunksize=1))
    P=[]
    for b in('sherco-sm-50','aprilia-2018','beta-rr-2021','derbi-2012'):
        x,y={'sherco-sm-50':(250,70),'aprilia-2018':(290,190),'beta-rr-2021':(300,120),'derbi-2012':(190,140)}[b];R=np.load(f'ly/gr_{b}.npy').astype(np.float32);P.append(np.uint8(np.clip(cv2.resize(R[y*S:(y+130)*S,x*S:(x+260)*S],(1040,520))*3,0,1)*255))
    cv2.imwrite('ly/MW2.jpg',np.vstack([np.hstack(P[:2]),np.hstack(P[2:])]),[1,92])
    P=[]
    for b in bs:
        m=np.load(f'ly/ink_{b}.npy').astype(np.float32);q=np.uint8(np.clip(m,0,1)**.7*255);q=cv2.cvtColor(q,8)
        for x in range(0,1200,50):cv2.line(q,(x,0),(x,600),(0,160,160) if x%100==0 else (80,80,0),1);x%100==0 and cv2.putText(q,str(x),(x+2,12),0,.4,(0,0,255),1)
        for y in range(0,600,50):cv2.line(q,(0,y),(1200,y),(0,160,160) if y%100==0 else (80,80,0),1);y%100==0 and cv2.putText(q,str(y),(2,y+12),0,.4,(0,0,255),1)
        cv2.putText(q,b,(500,590),0,.8,(0,0,255),2);P.append(q)
    cv2.imwrite('ly/MG0.jpg',np.vstack([np.hstack(P[i:i+2]) for i in(0,2,4)]),[1,86]);cv2.imwrite('ly/MG1.jpg',np.vstack([np.hstack(P[i:i+2]) for i in(6,8,10)]),[1,86])
