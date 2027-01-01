import pickle,os
from ly.wiesi2 import *
from ly.ren import mask,ren
from ly.ren import L as LL
R=pickle.load(open('ly/wiesi2.pkl','rb'));RR={(r['d'],r['b']):r for r in LL};J=[]
for b in dict.fromkeys(r[0] for r in R):
    a=cv2.imread(f'ly/o/b_survivor__{b}.png').astype(np.float32);bg=((a-np.array([239,237,236])).__abs__().max(2)>14).astype(np.uint8);bg=cv2.morphologyEx(cv2.morphologyEx(bg,cv2.MORPH_CLOSE,e(5)),cv2.MORPH_OPEN,e(5))
    # Teileform: Umriss-Karte aus dem Shop
    from ly.ren import U,B as BB
    n=BB.index(b);u=np.array(U.crop((n%4*1200,n//4*600,n%4*1200+1200,n//4*600+600)))[...,0]
    t=(np.load(f'ly/n/survivor__{b}.npy') if os.path.exists(f'ly/n/survivor__{b}.npy') else mask('survivor',b)).copy()
    if b=='rieju-mrt-2022':t=mask('survivor',b).copy();t[:]=np.where(np.arange(1200)[None]>600,np.load('ly/n_rieju.npy'),t) if os.path.exists('ly/n_rieju.npy') else t
    for q in [r for r in R if r[0]==b]:
        P=q[4];N=np.minimum(male(P,2.0),np.clip(u.astype(int)*2,0,255).astype(np.uint8));h=np.zeros((600,1200),np.uint8);cv2.fillConvexPoly(h,cv2.convexHull(np.round(np.vstack(P)).astype(np.int32)),1);h=cv2.dilate(h,e(25))>0
        t[h]=np.round(N[h]/2.125).astype(np.uint8)
    np.save(f'ly/n/survivor__{b}.npy',t);J.append((RR['survivor',b],t))
if __name__=='__main__':
    with Pool(4) as p:p.starmap(ren,J);p.starmap(ren,[(r,t,'neon','Full Neon Grün') for r,t in J])
    I=[]
    for r,_ in J:
        b=r['b'];q=[x for x in R if x[0]==b]
        for x in q:
            v=np.vstack(x[4]);x0,y0=np.maximum(v.min(0)-15,0).astype(int);x1,y1=(v.max(0)+15).astype(int);o=[cv2.resize(cv2.imread(f'ly/o/{k}_survivor__{b}.png')[y0:y1,x0:x1],None,fx=600/(x1-x0),fy=600/(x1-x0),interpolation=2) for k in 'bh'];o=np.hstack(o);cv2.putText(o,b,(4,14),0,.5,(0,0,200),1);I.append(o)
    Z=[[],[]]
    for i in sorted(I,key=len):Z[sum(map(len,Z[0]))>sum(map(len,Z[1]))].append(i)
    Z=[np.vstack(z) for z in Z];h=max(map(len,Z));cv2.imwrite('ly/S5.jpg',np.hstack([np.pad(z,((0,h-len(z)),(0,0),(0,0)),constant_values=255) for z in Z]),[1,90])
