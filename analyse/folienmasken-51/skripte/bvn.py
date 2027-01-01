import numpy as np,cv2,os,subprocess
from PIL import Image
from multiprocessing import Pool
from chk import MA,B
P='/home/user/Github/plugins/wf-folienmaske/wf-folie-schrift-%d-v%d.webp';S={};D=[]
for s in(3,7,11):
    a,b=[np.array(Image.open(P%(s,v)).convert('RGB')) for v in(3,4)]
    for c in range(3):
        for n in range(12):
            y,x=n//4*606,n%4*1060;p,q=a[y:y+606,x:x+1060,c],b[y:y+606,x:x+1060,c]
            if p.shape==(606,1060) and (p!=q).any():D.append((MA[(s-1)*3+c],B[n],p,q))
def r(d,b,T,k):
    W,H=Image.open(f'chk/b_{d}__{b}.webp').size;c=np.array(Image.open(f'chk/b_{d}__{b}.webp').convert('RGBA'));K=np.array(Image.open(f"chk/k_{b.replace('gilera','derbi')}.webp").convert('RGBA').resize((W,H),2));bx=(slice(102,708),slice(274,1334))
    hl=T>127;g=np.minimum(255,np.where(hl,255-T.astype(int),T)*2.125).astype(np.uint8);M=np.zeros((H,W,4),np.uint8);M[bx]=np.stack([g,g,np.where(hl,0,g).astype(np.uint8),np.full_like(g,255)],-1);pre=f'/dev/shm/v{k}_{d}_{b}_'
    c.tofile(pre+'b');M.tofile(pre+'g');K.tofile(pre+'k');subprocess.check_call(['node','w2.js',str(W),str(H),pre,'dunkel','0','Full Holo','Glänzend']);o=np.fromfile(pre+'o',np.uint8).reshape(H,W,4)[bx][...,2::-1].copy()
    for q in 'bgko':os.path.exists(pre+q) and os.remove(pre+q)
    return o
if __name__=='__main__':
    print(len(D),[x[:2] for x in D]);
    with Pool(2) as p:O=p.starmap(r,[(d,b,T,k) for d,b,o,n in D for k,T in((0,o),(1,n))])
    Z=[]
    for i,(d,b,o,n) in enumerate(D):
        y,x=np.nonzero(np.abs(o.astype(int)-n)>20);cx=(x.min()+x.max())//2;cy=(y.min()+y.max())//2;w=max(420,x.max()-x.min()+60);h=w*9//20;x0=int(np.clip(cx-w//2,0,1060-w));y0=int(np.clip(cy-h//2,0,606-h))
        q=np.hstack([cv2.resize(O[2*i+k][y0:y0+h,x0:x0+w],(900,405),interpolation=2) for k in(0,1)]);t=np.full((44,1800,3),255,np.uint8);N=lambda s:s.replace('-',' ').title()
        cv2.putText(t,f'{N(d)} / {N(b)}: VORHER',(10,31),0,.85,(0,0,190),2,16);cv2.putText(t,'NACHHER',(910,31),0,.85,(0,130,0),2,16);Z.append(np.vstack([t,q]))
    cv2.imwrite('v12/Bike-Vorher-Nachher.jpg',np.vstack(Z),[1,86])
