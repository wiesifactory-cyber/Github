import sys
from ly.bau import *
import ly.fuell as F
for b in ('gilera-2012','derbi-2012'):
    k,l,s,_=F.zellen('influ',b);Z=box(122,372,250,455);Q=np.zeros(l.shape,np.uint8);a=cv2.imread(f'ly/o/b_influ__{b}.png').astype(int);rot=a[...,2]-a[...,:2].max(2)>70
    for i in range(1,k):
        m=l==i;n=m.sum()//9
        if 150<n<4000:
            kl=cv2.resize(m.astype(np.uint8),(1200,600),interpolation=0)>0;ins=(kl&Z).sum()/max(1,kl.sum());
            if ins>.5:
                y,x=np.argwhere(kl).mean(0);print(b,i,n,'Mitte',int(x),int(y),'rot',round(float(rot[kl].mean()),2),round(ins,2))
