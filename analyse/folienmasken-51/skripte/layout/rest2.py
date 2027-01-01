import cv2,os
from ly.rest import *
import ly.fuell as F
if __name__=='__main__':
    J={}
    for b in('gilera-2012','derbi-2012'):J['influ',b]=kopie('influ',b,'influ-black','derbi-2012',[(122,372,250,455)])
    for k,t in J.items():np.save(f'ly/n3/{k[0]}__{k[1]}.npy',t)
    with Pool(2) as p:p.starmap(ren,[(RR[k],t) for k,t in J.items()])
    a=cv2.imread('ly/o/b_pornstar__aprilia-2018.png');S=4;g=cv2.resize(a,None,fx=S,fy=S,interpolation=2).astype(int)
    red=((g[...,2]>150)&(g[...,1]<90)).astype(np.uint8);k,l,s,c=cv2.connectedComponentsWithStats(red,connectivity=4)
    v=np.zeros(g.shape,np.uint8);rng=np.random.RandomState(3)
    for i in range(1,k):
        if s[i,4]>300 and c[i][1]<190*S:
            v[l==i]=rng.randint(60,255,3);x,y=c[i]/S
            if 90<y<170:cv2.putText(v,f'{i}:{s[i,4]//16}',(int(c[i][0])-20,int(c[i][1])),0,.5,(255,255,255),1)
    f=lambda x:np.vstack([g[80*S:175*S,x*S:(x+140)*S].astype(np.uint8),v[80*S:175*S,x*S:(x+140)*S]]);cv2.imwrite('ly/Q3.jpg',np.hstack([f(165),f(680)]),[1,92])
    P=[np.hstack([cv2.resize(cv2.imread(f'ly/o/{q}_influ__{b}.png')[365:460,110:260],None,fx=4,fy=4,interpolation=2) for q in 'bh']) for b in('gilera-2012','derbi-2012')];cv2.imwrite('ly/Q4.jpg',np.hstack(P),[1,88])
