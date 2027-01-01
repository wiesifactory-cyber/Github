import cv2,sys,numpy as np
import ly.fuell as F
from ly.v2 import dec
def barr2(a,d):
    a=a.astype(float)
    if d=='buddy':return a[...,2]-a[...,:2].max(2)>28
    # survivor: duenne helle/graue Kontur = lokal heller als Umgebung
    g=a.min(2).astype(np.float32);th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));return (th>28)|(bh>45)
if __name__=='__main__':
    F.barr=barr2;P=[]
    for z in sys.argv[2:]:
        d,b,c=z.split(':');x,y,w,h=map(int,c.split(','));k,l,s,ce=F.zellen(d,b);S=F.S
        a=cv2.resize(cv2.imread(f'ly/o/b_{d}__{b}.png'),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);r=np.random.default_rng(3).integers(40,255,(k,3));r[0]=0
        o=np.where((l>0)[...,None],a*.45+r[l]*.55,a).astype(np.uint8)[y*S:(y+h)*S,x*S:(x+w)*S];f=1700/o.shape[1];o=cv2.resize(o,None,fx=f,fy=f,interpolation=0)
        for i in range(1,k):
            m=l[y*S:(y+h)*S,x*S:(x+w)*S]==i
            if m.sum()<60:continue
            D=cv2.distanceTransform(np.pad(m,1).astype(np.uint8),2,3);Y,X=np.unravel_index(D.argmax(),D.shape)
            cv2.putText(o,str(i),(int(X*f)-12,int(Y*f)+6),0,.55,(0,0,0),3,16);cv2.putText(o,str(i),(int(X*f)-12,int(Y*f)+6),0,.55,(255,255,255),1,16)
        P.append(o)
    cv2.imwrite(sys.argv[1],np.vstack(P),[1,90])
