import json,subprocess,os,numpy as np
from PIL import Image,ImageDraw
from multiprocessing import Pool
MA=json.loads(open('src.js').read().split('for(const D of ')[1].split('){const')[0])
B=['aprilia-125sx','aprilia-2007','aprilia-2018','beta-rr-2021','derbi-2012','derbi-2018','gilera-2012','gilera-2018','ktm-exc-2022','rieju-mrt-2018','rieju-mrt-2022','sherco-sm-50']
C={};[C.setdefault(x[0],[]).append(x[1]) for x in json.load(open('combos.json'))]
def one(d):
    i=MA.index(d);S=np.array(Image.open(f'chk/s{i//3+1}.webp').convert('RGB'))[...,i%3];res=[]
    for b in C[d]:
        im=Image.open(f'chk/b_{d}__{b}.webp').convert('RGB');W,H=im.size
        k=Image.open(f"chk/k_{b.replace('gilera','derbi')}.webp").convert('RGBA');KH=k.height;k=k.resize((W,H),Image.BILINEAR)
        n=B.index(b);t=S[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060]
        hell=t>127;g=np.minimum(255,np.where(hell,255-t.astype(int),t)*2.125).astype(np.uint8)
        M=np.zeros((KH,1600,4),np.uint8);M[...,3]=0;M[102:708,274:1334]=np.stack([g,g,np.where(hell,0,g).astype(np.uint8),np.full_like(g,255)],-1)
        if (W,H)!=(1600,KH):M=np.array(Image.fromarray(M).resize((W,H)))
        pre=f'/dev/shm/c_{d}_{b}_'
        np.array(im.convert('RGBA')).tofile(pre+'b');np.array(k).tofile(pre+'k');M.tofile(pre+'g')
        subprocess.check_call(['node','w.js',str(W),str(H),pre,'gold' if d=='sklair' else 'dunkel','1' if d in('buddy-v2','cenfox') else '0'])
        o=Image.fromarray(np.fromfile(pre+'o',np.uint8).reshape(H,W,4)[...,:3]);o.save(f'chk/h_{d}__{b}.png',compress_level=1)
        np.save(f'chk/m_{d}__{b}.npy',M[...,0])
        for x in 'bkgo':os.remove(pre+x)
        ys,xs=np.where(M[...,0]>120)
        bb=(xs.min()-15,ys.min()-15,xs.max()+15,ys.max()+15) if len(xs) else (274,102,1334,708)
        res.append((b,len(xs),bb))
    return d,res
if __name__=='__main__':
    with Pool(4) as p:r=p.map(one,MA,chunksize=1)
    json.dump([(d,[(b,int(n),[int(v) for v in bb]) for b,n,bb in q]) for d,q in r],open('chk/r.json','w'))
    for d,q in r:print(d,' '.join(f'{b[:4]}{b[-2:]}:{n}' for b,n,_ in q))
