import sys,glob
from chk import *
import cv2
P={'neon':('Full Neon Grün','Glänzend'),'chrome':('Full Chrome','Glänzend'),'holomatt':('Full Holo','Matt'),'frozen':('Full Holo','Frozen'),'flakes':('Glänzend','Holo Flakes'),'gold':('Glänzend','Gold Flakes'),'matt':('Glänzend','Matt')}
def one(a):
    d,b,v=a;i=MA.index(d);n=B.index(b);im=Image.open(f'chk/b_{d}__{b}.webp').convert('RGB');W,H=im.size
    k=Image.open(f"chk/k_{b.replace('gilera','derbi')}.webp").convert('RGBA').resize((W,H),Image.BILINEAR)
    f=f'neu/t_{d}__{b}.npy'
    T=np.load(f) if os.path.exists(f) else np.array(Image.open(f'chk/s{i//3+1}.webp').convert('RGB'))[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060,i%3]
    hl=T>127;g=np.minimum(255,np.where(hl,255-T.astype(int),T)*2.125).astype(np.uint8)
    M=np.zeros((H,W,4),np.uint8);M[102:708,274:1334]=np.stack([g,g,np.where(hl,0,g).astype(np.uint8),np.full_like(g,255)],-1)
    pre=f'/dev/shm/q_{d}_{b}_{v}_';np.array(im.convert('RGBA')).tofile(pre+'b');np.array(k).tofile(pre+'k');M.tofile(pre+'g')
    subprocess.check_call(['node','w2.js',str(W),str(H),pre,'gold' if d=='sklair' else 'dunkel','1' if d in('buddy-v2','cenfox') else '0',*P[v]])
    o=np.fromfile(pre+'o',np.uint8).reshape(H,W,4)[102:708,274:1334,2::-1];cv2.imwrite(f'neu/v_{v}_{d}__{b}.jpg',o,[1,92])
    for x in 'bkgo':os.remove(pre+x)
if __name__=='__main__':
    A=[tuple(os.path.basename(f)[2:-5].split('__')) for f in sorted(glob.glob('chk/b_*.webp'))]
    J=[(d,b,'neon') for d,b in A]+[(d,b,v) for d,b in (('buddy','ktm-exc-2022'),('white-starchaser','beta-rr-2021'),('lucy','aprilia-2007'),('sklair','sherco-sm-50')) for v in ('chrome','holomatt','frozen','flakes','gold','matt') if (d,b) in A]
    with Pool(4) as p:p.map(one,J,chunksize=3)
    for s in range(6):
        Z=[]
        for d in MA[s*6:s*6+6]:
            r=[cv2.resize(cv2.imread(f),(430,246),interpolation=3) for f in (f'neu/v_neon_{d}__{b}.jpg' for b in B) if os.path.exists(f)];r+=[np.full((246,430,3),255,np.uint8)]*(12-len(r));R=np.vstack([np.hstack(r[:6]),np.hstack(r[6:])]);cv2.putText(R,d,(6,18),0,.6,(0,0,255),2);Z.append(R)
        if Z:cv2.imwrite(f'neu/N{s+1}.jpg',np.vstack(Z),[1,85])
    Z=[np.hstack([cv2.resize(cv2.imread(f'neu/v_{v}_{d}__{b}.jpg'),(430,246),interpolation=3) for v in ('chrome','holomatt','frozen','flakes','gold','matt')]) for d,b in dict.fromkeys((d,b) for d,b,v in J if v!='neon')]
    cv2.imwrite('neu/F1.jpg',np.vstack(Z),[1,88]);print(len(J))
