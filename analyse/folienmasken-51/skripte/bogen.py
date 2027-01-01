# baut aus neu/t_*.npy die korrigierten Maskenbögen (verlustfrei) und prüft, dass nur die gemeinten Felder anders sind
import sys,glob,os,numpy as np;from PIL import Image;from chk import MA,B
Z=sys.argv[1];J={}
for f in sorted(glob.glob('neu/t_*.npy')):
    d,b=os.path.basename(f)[2:-4].split('__');i=MA.index(d);J.setdefault(i//3+1,[]).append((i%3,B.index(b),np.load(f)))
for s,L in sorted(J.items()):
    a=np.array(Image.open(f'chk/s{s}.webp').convert('RGB'));o=a.copy()
    for c,n,t in L:a[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060,c]=t
    p=f'{Z}/wf-folie-schrift-{s}-v3.webp';Image.fromarray(a).save(p,lossless=True,quality=100,method=4)
    r=np.array(Image.open(p).convert('RGB'));assert (r==a).all()
    ch={(c,n) for c in range(3) for n in range(12) if (r[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060,c]!=o[n//4*606:n//4*606+606,n%4*1060:n%4*1060+1060,c]).any()}
    assert ch=={(c,n) for c,n,_ in L};print(s,len(L),'Felder',os.path.getsize(p)//1024,'KB')
print(sum(map(len,J.values())))
