import cv2,numpy as np,sys
from ly.v2 import dec
from ly.ren import L
from multiprocessing import Pool
D=sorted({r['d'] for r in L});H={(r['d'],r['b']) for r in L}
def f(b):
    a=cv2.imread(f'ly/o/b_survivor__{b}.png').astype(np.float32);g=a.min(2);e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,e(7));th=np.clip(th,0,80);im=cv2.imread(f'ly/o/b_survivor__{b}.png',0);bg=cv2.erode((cv2.absdiff(a,np.full_like(a,0)+np.array([239,237,236],np.float32)).max(2)>25).astype(np.uint8),e(9));th*=bg
    R=[]
    for d in D:
        if (d,b) not in H or d=='survivor':continue
        m=(dec(d,b)>110).astype(np.uint8);k=cv2.morphologyEx(m,cv2.MORPH_OPEN,e(3));ed=cv2.morphologyEx(k,cv2.MORPH_GRADIENT,e(3)).astype(np.float32)
        if ed.sum()<300:continue
        best=max((float((np.roll(ed,(dy,dx),(0,1))*(th-th[bg>0].mean())).sum()/ed.sum()),dx,dy) for dx in range(-4,5,1) for dy in range(-4,5,1));R.append((round(best[0],1),d,best[1],best[2]))
    return b,sorted(R)[::-1][:4]
with Pool(4) as p:
    for r in p.map(f,[b for d,b in sorted(H) if d=='survivor']):print(*r)
