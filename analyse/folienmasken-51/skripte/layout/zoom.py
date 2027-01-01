import cv2,sys,numpy as np
from grid import tile
# d:b:x,y,w,h in 1200x600
P=[]
for a in sys.argv[2:]:
    d,b,c=a.split(':');x,y,w,h=map(int,c.split(','));s=min(620/w,400/h)
    for k in 'bh':
        q=cv2.resize(cv2.imread(f'ly/o/{k}_{d}__{b}.png')[y:y+h,x:x+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);z=np.full((416,640,3),240,np.uint8);z[16:16+q.shape[0],:q.shape[1]]=q
        if k=='b':cv2.putText(z,f'{d} {b}',(3,12),0,.42,(200,0,0),1,16)
        P.append(z)
cv2.imwrite(sys.argv[1],tile(P,4),[1,88])
