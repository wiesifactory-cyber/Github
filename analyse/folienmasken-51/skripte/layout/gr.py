import cv2,sys,numpy as np
from grid import tile
P=[]
W=900
for a in sys.argv[2:]:
    d,b,c=a.split(':');x,y,w,h=map(int,c.split(','));s=W/w
    im=cv2.imread(f'ly/o/b_{d}__{b}.png')[y:y+h,x:x+w];im=(255*(im/255.)**.65).astype(np.uint8)
    q=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for g in range(-(-x//10)*10,x+w,10):
        X=int((g-x)*s);f=g%50==0;cv2.line(q,(X,0),(X,q.shape[0]),(255,255,0) if f else (150,150,90),1)
        if f or w<130:cv2.putText(q,str(g),(X+2,10),0,.38,(0,255,255),1,16)
    for g in range(-(-y//10)*10,y+h,10):
        Y=int((g-y)*s);f=g%50==0;cv2.line(q,(0,Y),(q.shape[1],Y),(255,255,0) if f else (150,150,90),1);cv2.putText(q,str(g),(2,Y-2),0,.38,(0,255,255),1,16)
    cv2.putText(q,f'{d} {b}',(200,24),0,.5,(0,255,0),1,16);P.append(q)
H=max(p.shape[0] for p in P);P=[np.vstack([p,np.zeros((H-len(p),W,3),np.uint8)]) for p in P]
cv2.imwrite(sys.argv[1],tile(P,2),[1,88])
