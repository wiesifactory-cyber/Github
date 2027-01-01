import numpy as np,cv2
K=3
def load(d,b,bx,src=None):
    x,y,w,h=bx;im=cv2.imread(f'chk/b_{src or d}__{b}.webp')[y:y+h,x:x+w]
    return cv2.resize((255*(im/255.)**.5).astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
def outline(im,mode,t):
    B,G,R=im[...,0],im[...,1],im[...,2];red=R-np.maximum(G,B)*1.0;mx=im.max(2);mn=im.min(2);sat=mx-mn
    if mode=='rot':return red/t          # rote Linie
    if mode=='hell':return np.maximum(mx/t,sat/45)   # weisse oder farbige Linie
    if mode=='sat':return sat/t
    if mode=='auf':                       # heller als Umgebung (Linien auf ungleichmaessigem Glanz)
        g=mx;bg=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(41,41)));return np.maximum((g-bg)/t,sat/45)
def labels(o,cuts=(),bx=None):
    f=(o<1).astype(np.uint8)
    for c in cuts:cv2.polylines(f,[((np.array(c,float)-bx[:2])*K).astype(np.int32)],False,0,2)
    n,l,s,ce=cv2.connectedComponentsWithStats(f,connectivity=4);return n,l,s,ce
def view(d,b,bx,mode,t,cuts=(),out=None,src=None):
    im=load(d,b,bx,src);o=outline(im,mode,t);n,l,s,ce=labels(o,cuts,bx)
    rng=np.random.RandomState(3);col=rng.randint(60,255,(n,3));col[0]=0
    for i in range(1,n):
        if s[i,4]<90:col[i]=40
    v=col[l].astype(np.uint8);v=(v*.75+im*.25).astype(np.uint8)
    for i in range(1,n):
        if s[i,4]<90:continue
        dt=cv2.distanceTransform((l==i).astype(np.uint8),2,3);_,_,_,p=cv2.minMaxLoc(dt)
        for c,w in((0,0,0),3),((255,255,255),1):cv2.putText(v,str(i),(p[0]-8,p[1]+5),0,.45,c,w,16)
    cv2.putText(v,f'{d} {b} {mode}{t}',(4,bx[3]*K-6),0,.5,(0,255,255),1,16);return v
