import cv2,pickle,numpy as np
from grid import tile
R=[r for r in pickle.load(open('ly/wiesi.pkl','rb')) if r[0]!='rieju-mrt-2022'];I=[]
for b,n,s,P in R:
    a=cv2.imread(f'ly/o/b_survivor__{b}.png');q=np.vstack(P);x0,y0=np.maximum(q.min(0)-32,0).astype(int);x1,y1=(q.max(0)+32).astype(int);s=900/(x1-x0);c=cv2.resize(a[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=2);c=(255*(c/255.)**.85).astype(np.uint8)
    for g in range(-(-x0//10)*10,x1,10):
        X=int((g-x0)*s);cv2.line(c,(X,0),(X,c.shape[0]),(0,255,255) if g%50==0 else (110,170,110),1)
        if g%20==0:cv2.putText(c,str(g),(X+2,c.shape[0]-4),0,.38,(0,0,255),1,16)
    for g in range(-(-y0//10)*10,y1,10):
        Y=int((g-y0)*s);cv2.line(c,(0,Y),(900,Y),(0,255,255) if g%50==0 else (110,170,110),1);cv2.putText(c,str(g),(2,Y-2),0,.38,(0,0,255),1,16)
    cv2.putText(c,f'{b} {n}',(40,16),0,.55,(0,0,0),2);I.append(c)
for k in range(4):
    J=I[k*4:k*4+4];h=max(i.shape[0] for i in J);J=[np.pad(i,((0,h-i.shape[0]),(0,0),(0,0)),constant_values=255) for i in J];cv2.imwrite(f'ly/E{k}.jpg',tile(J,2),[1,88])
