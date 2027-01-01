import cv2,glob,sys
from grid import tile
def pair(d,f,w=640):
    o=[]
    for k in 'bh':
        im=cv2.imread(f'ly/o/{k}_{f}.png');im=cv2.resize(im,(w,w//2),interpolation=3);cv2.putText(im,f.replace('__',' ') if k=='b' else 'Holo',(6,16),0,.5,(200,0,0),1,16);o.append(im)
    return o
for d in sys.argv[1:]:
    P=[]
    for f in sorted(glob.glob(f'ly/o/h_{d}__*.png')):P+=pair(d,f.split('/h_')[1][:-4])
    cv2.imwrite(f'ly/S_{d}.jpg',tile(P,4),[1,86])
