import cv2,sys,numpy as np
for z in sys.argv[2:]:
    d,b,c,n=z.split(':');x,y,w,h=map(int,c.split(','));a=cv2.imread(f'ly/o/b_{d}__{b}.png');s=1700//w;q=cv2.resize(a[y:y+h,x:x+w],None,fx=s,fy=s,interpolation=2);q=(255*(q/255.)**.7).astype(np.uint8)
    for g in range(-(-x//5)*5,x+w,5):X=(g-x)*s;cv2.line(q,(X,0),(X,q.shape[0]),(0,255,255) if g%10==0 else (90,140,90),1);g%10==0 and cv2.putText(q,str(g),(X+2,12),0,.45,(0,255,255),1,16)
    for g in range(-(-y//5)*5,y+h,5):Y=(g-y)*s;cv2.line(q,(0,Y),(q.shape[1],Y),(0,255,255) if g%10==0 else (90,140,90),1);g%10==0 and cv2.putText(q,str(g),(2,Y-3),0,.45,(0,255,255),1,16)
    cv2.imwrite(f'{sys.argv[1]}{n}.jpg',q,[1,90])
