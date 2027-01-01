import cv2,os
from ly.rest import *
if __name__=='__main__':
    J={}
    os.path.exists('ly/n3/influ-black__gilera-2012.npy') and os.remove('ly/n3/influ-black__gilera-2012.npy')
    S=4;V=np.zeros((600*S,1200*S),np.uint8);p=lambda *q:np.round(np.array(q)*S).astype(np.int32)
    cv2.polylines(V,[p((157,401),(176,408.5),(189.5,413),(171,427.5))],False,255,7,16);cv2.polylines(V,[p((189.5,413),(192,409),(195,405))],False,255,7,16)
    V=cv2.resize(V,(1200,600),interpolation=cv2.INTER_AREA)/255.
    for b in('gilera-2012','derbi-2012'):
        t=kopie('influ',b,'influ','derbi-2012',[(122,372,250,455)]).astype(float);z=bx(122,372,250,455);r=t[z];hell=np.median(r[(r>2)&(r<253)])>127
        t[z]=np.where(r>127,255-(255-r)*(1-V[z]),r*(1-V[z]));J['influ',b]=np.round(t).astype(np.uint8)
    a=cv2.imread('ly/o/b_pornstar__aprilia-2018.png');g=cv2.resize(a,None,fx=S,fy=S,interpolation=2).astype(int)
    red=((g[...,2]>150)&(g[...,1]<90)).astype(np.uint8);k,l,s,c=cv2.connectedComponentsWithStats(red,connectivity=4);Q=np.zeros(l.shape,np.uint8);n=0
    for i in range(1,k):
        x,y=c[i]/S
        if 700*16<s[i,4]<820*16 and 95<y<165 and(165<x<310 or 680<x<820):Q[l==i]=255;n+=1
    assert n==4,n
    N=cv2.resize(cv2.morphologyEx(Q,cv2.MORPH_CLOSE,np.ones((5,5))),(1200,600),interpolation=cv2.INTER_AREA);t=hole('pornstar','aprilia-2018').copy();m=N>8
    t[m]=np.round(N[m]/2.125);J['pornstar','aprilia-2018']=t.astype(np.uint8)
    for k,t in J.items():np.save(f'ly/n3/{k[0]}__{k[1]}.npy',t)
    with Pool(3) as p:p.starmap(ren,[(RR[k],t) for k,t in J.items()]);p.starmap(ren,[(RR[k],t,'neon','Full Neon Grün') for k,t in J.items()])
    C=[('influ','gilera-2012',110,365),('influ','derbi-2012',110,365),('pornstar','aprilia-2018',165,85),('pornstar','aprilia-2018',675,85)]
    P=[np.hstack([cv2.resize(cv2.imread(f'ly/o/{q}_{d}__{b}.png')[y:y+95,x:x+150],None,fx=4,fy=4,interpolation=2) for q in('b','h','neon')]) for d,b,x,y in C];cv2.imwrite('ly/Q5.jpg',np.vstack(P),[1,88])
