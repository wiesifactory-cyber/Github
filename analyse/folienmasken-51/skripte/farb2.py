import json,os,sys,subprocess,glob,numpy as np,cv2
from PIL import Image
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
from chk import MA,B
import ly.ren as R
L=[r for r in json.load(open('ly/l.json')) if r['f']!='rot']
bk={tuple(os.path.basename(f)[2:-4].split('__')) for f in glob.glob('neu/t_*.npy')};lk={tuple(f[:-4].split('__')) for f in os.listdir('ly/n')}
J=[r for r in L if r['i']==1 and r['d'] in('survivor','influ','pornstar') and (r['d'],r['b']) in lk]
def hol(u):
    f='ly/f/'+os.path.basename(u)
    if not os.path.exists(f):subprocess.run(['curl','-sf','--retry','3','-o',f,'https://wiesi-factory.at'+u])
def one(r):
    d,b,f=r['d'],r['b'],r['f'];im=Image.open('ly/f/'+os.path.basename(r['u'])).convert('RGB');w,h=im.width/r['c'],im.height/r['r'];x,y=r['n']%r['c']*w,r['n']//r['c']*h;c=im.crop((round(x),round(y),round(x+w),round(y+h)))
    pre=f"/dev/shm/c{r['i']}_{d}_{b}_{f}_"
    if r['i']==0:
        W,H=Image.open(f'chk/b_{d}__{b}.webp').size;c=c.resize((W,H),Image.BILINEAR);T=np.load(f'neu/t_{d}__{b}.npy');k=Image.open(f"chk/k_{b.replace('gilera','derbi')}.webp").convert('RGBA').resize((W,H),Image.BILINEAR);bx=(slice(102,708),slice(274,1334))
    else:
        W,H=1200,600;c=c.resize((W,H),Image.BILINEAR);T=np.load(f'ly/n/{d}__{b}.npy');n=B.index(b);k=R.U.crop((n%4*1200,n//4*600,n%4*1200+1200,n//4*600+600));bx=(slice(0,600),slice(0,1200))
    hl=T>127;g=np.minimum(255,np.where(hl,255-T.astype(int),T)*2.125).astype(np.uint8);M=np.zeros((H,W,4),np.uint8);M[bx]=np.stack([g,g,np.where(hl,0,g).astype(np.uint8),np.full_like(g,255)],-1)
    a=np.array(c.convert('RGBA'));a.tofile(pre+'b');M.tofile(pre+'g');g1,s1='gold' if d=='sklair' else 'dunkel','1' if d in('buddy-v2','cenfox') else '0'
    if r['i']==0:np.array(k).tofile(pre+'k');cmd=['node','w2.js',str(W),str(H),pre,g1,s1,'Full Holo','Glänzend']
    else:np.array(k).tofile(pre+'u');cmd=['node','ly/fl.js',pre,g1,s1,'Full Holo']
    subprocess.check_call(cmd);o=np.fromfile(pre+'o',np.uint8).reshape(H,W,4)[bx][...,2::-1]
    for q in glob.glob(pre+'*'):os.remove(q)
    o=cv2.resize(o,(480,274 if r['i']==0 else 240),interpolation=3);cv2.putText(o,f'{d} {b} {f}',(4,12),0,.36,(200,0,0),1);return o
if __name__=='__main__':
    with ThreadPoolExecutor(6) as p:list(p.map(hol,{r['u'] for r in J}))
    with Pool(4) as p:O=p.map(one,J,chunksize=3)
    for i in (0,1):
        Q=[o for o,r in zip(O,J) if r['i']==i];print(i,len(Q))
        for s in range(0,len(Q),40):
            q=Q[s:s+40];q+=[np.full_like(q[0],255)]*(-len(q)%5);cv2.imwrite(f'neu/D{i}_{s//40}.jpg',np.vstack([np.hstack(q[j:j+5]) for j in range(0,len(q),5)]),[1,86])
