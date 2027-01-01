from ly.ren import *
from ly.bau import ers
import numpy as np
from ly.ren import mask
RR={(r['d'],r['b']):r for r in L}
def hole(d,b):
    f=f'ly/n/{d}__{b}.npy';return np.load(f) if os.path.exists(f) else mask(d,b)
def bx(*c):z=np.zeros((600,1200),bool);z[c[1]:c[3],c[0]:c[2]]=True;return z
def kopie(d,b,d2,b2,zonen):
    t=hole(d,b).copy();q=hole(d2,b2)
    for z in zonen:m=bx(*z);t[m]=q[m]
    return t
if __name__=='__main__':
    os.makedirs('ly/n3',exist_ok=True)
    J={('influ','gilera-2012'):kopie('influ','gilera-2012','influ','derbi-2012',[(122,372,250,455)]),
       ('influ','aprilia-2018'):kopie('influ','aprilia-2018','influ-black','aprilia-2018',[(215,90,320,178),(700,90,805,178)]),
       ('influ-black','gilera-2012'):kopie('influ-black','gilera-2012','influ-black','derbi-2012',[(122,372,250,455)])}
    for k,t in J.items():np.save(f'ly/n3/{k[0]}__{k[1]}.npy',t)
    with Pool(3) as p:p.starmap(ren,[(RR[k],t) for k,t in J.items()])
