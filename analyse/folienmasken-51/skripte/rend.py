
import sys,glob
from chk import *
def r1(a):
    d,b=a;i=MA.index(d);S=np.array(Image.open(f'chk/s{i//3+1}.webp').convert('RGB'))[...,i%3]
    im=Image.open(f'chk/b_{d}__{b}.webp').convert('RGB');W,H=im.size
    k=Image.open(f"chk/k_{b.replace('gilera','derbi')}.webp").convert('RGBA');k=k.resize((W,H),Image.BILINEAR)
    n=B.index(b);t=S[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060]
    from scipy.ndimage import gaussian_filter as gf
    q=np.zeros((H,W),np.float32);z=q.copy();q[102:708,274:1334]=(t>127);z[102:708,274:1334]=(t>40)&(t<=127)
    hell=gf(q,14)>gf(z,14)   # heller Untergrund: wie die alte Vorlage an dieser Stelle
    if d in('white-starchaser','skandi'):hell[:]=True
    g=np.load(f'neu/m_{d}__{b}.npy').astype(np.uint8);assert g.shape==(H,W),(g.shape,W,H)
    v=np.minimum(127,np.round(g/2.125)).astype(int);T=np.where(hell&(v>0),255-v,v).astype(np.uint8)[102:708,274:1334];np.save(f'neu/t_{d}__{b}.npy',T)
    hl=T>127;g2=np.minimum(255,np.where(hl,255-T.astype(int),T)*2.125).astype(np.uint8)   # genau wie im Shop entschlüsselt
    M=np.zeros((H,W,4),np.uint8);M[102:708,274:1334]=np.stack([g2,g2,np.where(hl,0,g2).astype(np.uint8),np.full_like(g2,255)],-1);hell=(hl&(g2>100)).sum()/max(1,(g2>100).sum())
    pre=f'/dev/shm/n_{d}_{b}_'
    np.array(im.convert('RGBA')).tofile(pre+'b');np.array(k).tofile(pre+'k');M.tofile(pre+'g')
    subprocess.check_call(['node','w.js',str(W),str(H),pre,'gold' if d=='sklair' else 'dunkel','1' if d in('buddy-v2','cenfox') else '0'])
    Image.fromarray(np.fromfile(pre+'o',np.uint8).reshape(H,W,4)[...,:3]).save(f'neu/h_{d}__{b}.png',compress_level=1)
    for x in 'bkgo':os.remove(pre+x)
    return d,b,round(float(hell),2)
if __name__=='__main__':
    L=[tuple(os.path.basename(f)[2:-4].split('__')) for f in sorted(glob.glob('neu/m_*.npy'))]
    if len(sys.argv)>1:L=[l for l in L if any(a in '__'.join(l) for a in sys.argv[1:])]
    with Pool(4) as p:r=p.map(r1,L,chunksize=1)
    print(len(r),'hell:',[x for x in r if x[2]>.02])
