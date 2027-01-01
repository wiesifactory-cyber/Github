import cv2,numpy as np
from ly.ren import mask
from chk import B
from grid import tile
def dec(d,b):
    t=mask(d,b).astype(int);h=t>127;return np.minimum(255,np.where(h,255-t,t)*2.125).astype(np.uint8)
if __name__!="__main__":B=[]
P=[]
for b in B:
    a=cv2.imread(f'ly/o/b_buddy__{b}.png');m=dec('buddy-v2',b);o=dec('buddy',b)
    k=o>120;n=m>120;print(b,'iou',round((k&n).sum()/max(1,(k|n).sum()),2),k.sum(),n.sum())
    hell=np.clip(255*(a/255.)**.6,0,255)
    z=m[...,None]/255.;P.append((hell*(1-z*.55)+np.array([60,255,60])*z*.55).astype(np.uint8))
if P:cv2.imwrite('ly/V2.jpg',tile([p[20:420,20:] for p in P],2),[1,88])
