import cv2,numpy as np
from ly.ren import *
Z=dict(buddy__sherco='',);J=[('buddy','derbi-2018',90,10,900,520),('buddy','beta-rr-2021',60,30,1080,300),('voltage','sherco-sm-50',40,70,1120,330),('survivor','aprilia-2007',60,50,640,420),('survivor','derbi-2012',40,60,560,300),('survivor','sherco-sm-50',60,60,1080,300),('influ','aprilia-2018',60,30,900,190),('pornstar','aprilia-2018',60,30,900,190),('lava-stripe','aprilia-2007',60,40,640,420)]
RR={(r['d'],r['b']):r for r in L}
if __name__=='__main__':
    with Pool(4) as p:p.starmap(ren,[(RR[j[:2]],None,'alt') for j in J])
    P=[]
    for d,b,x,y,w,h in J:
        o=[cv2.resize(cv2.imread(f'ly/o/{k}_{d}__{b}.png')[y:y+h,x:x+w],None,fx=900/w,fy=900/w,interpolation=2) for k in ('alt','h')];q=np.hstack(o);t=np.full((44,1800,3),255,np.uint8);n=lambda s:s.replace('-',' ').title()
        cv2.putText(t,f'{n(d)} / {n(b)}: VORHER',(10,31),0,.85,(0,0,190),2,16);cv2.putText(t,'NACHHER',(910,31),0,.85,(0,130,0),2,16);P.append(np.vstack([t,q]))
    cv2.imwrite('v12/Layout-Vorher-Nachher-1.jpg',np.vstack(P[:4]),[1,88]);cv2.imwrite('v12/Layout-Vorher-Nachher-2.jpg',np.vstack(P[4:]),[1,88])
