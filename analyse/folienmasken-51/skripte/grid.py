# python3 grid.py out.jpg scale cols d:b:x,y,w,h[:n] ...  (Helligkeit angehoben, Raster 20/100; :n = neue Maske als Kontur)
import sys,numpy as np,cv2
ST=10
def panel(d,b,bx,sc,over=None,gamma=.5,grid=True):
    x,y,w,h=bx;im=cv2.imread(f'chk/b_{d}__{b}.webp')[y:y+h,x:x+w]
    im=(255*(im/255.)**gamma).astype(np.uint8);im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    if grid:
        for gx in range(-(-x//ST)*ST,x+w,ST):
            X=int((gx-x)*sc);big=gx%50==0;cv2.line(im,(X,0),(X,im.shape[0] if big else 5),(0,255,255) if big else (255,255,0),1)
            if 1:cv2.putText(im,str(gx),(X+1,14),0,.38,(0,255,0),1,16)
        for gy in range(-(-y//ST)*ST,y+h,ST):
            Y=int((gy-y)*sc);big=gy%50==0;cv2.line(im,(0,Y),(im.shape[1] if big else 5,Y),(0,255,255) if big else (255,255,0),1);cv2.putText(im,str(gy),(6,Y+4),0,.38,(0,255,0),1,16)
    if over is not None:
        m=cv2.resize(over[y:y+h,x:x+w],None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR);c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,c,-1,(0,255,0),1)
    cv2.putText(im,f'{d} {b}',(60,im.shape[0]-8),0,.5,(255,120,0),2,16);return im
def tile(P,cols):
    w=max(p.shape[1] for p in P);h=max(p.shape[0] for p in P);o=np.full((h*-(-len(P)//cols),w*cols,3),255,np.uint8)
    for i,p in enumerate(P):o[i//cols*h:i//cols*h+p.shape[0],i%cols*w:i%cols*w+p.shape[1]]=p
    return o
if __name__=='__main__':
    P=[]
    for a in sys.argv[4:]:
        q=a.split(':');ov=None
        if len(q)>3:ov=np.load(f'neu/m_{q[0]}__{q[1]}.npy' if q[3]=='n' else f'chk/m_{q[0]}__{q[1]}.npy')
        P.append(panel(q[0],q[1],[int(v) for v in q[2].split(',')],float(sys.argv[2]),ov))
    cv2.imwrite(sys.argv[1],tile(P,int(sys.argv[3])),[1,90])
