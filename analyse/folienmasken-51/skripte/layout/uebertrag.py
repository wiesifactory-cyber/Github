import cv2,numpy as np
from ly.ren import L,ren
from ly.v2 import dec
from chk import B
from multiprocessing import Pool
def misch(n,o):
    "n = saubere Flaechen, o = alte; von o bleiben nur Kleinteile abseits von n"
    nah=cv2.dilate((n>40).astype(np.uint8),np.ones((9,9),np.uint8));k,l,s,_=cv2.connectedComponentsWithStats((o>40).astype(np.uint8),connectivity=8);r=n.copy()
    for i in range(1,k):
        q=l==i
        if s[i,4]<260 and not (nah[q]>0).any():r[q]=o[q]
    return r
def t_dunkel(m):return np.round(m/2.125).astype(np.uint8)
def buddy(r):
    m=misch(dec('buddy-v2',r['b']),dec('buddy',r['b']));t=t_dunkel(m);np.save(f"ly/n/buddy__{r['b']}.npy",t);ren(r,t)
if __name__=='__main__':
    with Pool(4) as p:p.map(buddy,[r for r in L if r['d']=='buddy' and r['b']!='ktm-exc-2022'])
