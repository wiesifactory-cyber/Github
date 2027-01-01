import cv2,numpy as np
Q=4
def lin(b,bx,t=1.13,hell=170):
    x,y,w,h=bx;im=cv2.imread(f'chk/b_rose-blum__{b}.webp')[y:y+h,x:x+w]
    im=cv2.resize((255*(im/255.)**.6).astype(np.float32),None,fx=Q,fy=Q,interpolation=cv2.INTER_CUBIC);im=cv2.GaussianBlur(im,(0,0),1.2)
    gb=np.maximum(im[...,0],im[...,1]);return im,((im[...,2]+6)/(gb+6)>t)|((im.min(2)>hell) if hell else False)
def comp(b,bx,**k):
    im,L=lin(b,bx,**k);n,l,s,ce=cv2.connectedComponentsWithStats((~L).astype(np.uint8),connectivity=4);return im,n,l,s
BX={'ktm-exc-2022':(465,250,625,125),'rieju-mrt-2018':(765,300,315,75),'aprilia-125sx':(800,303,355,82),'beta-rr-2021':(683,333,340,90)}
KW={'ktm-exc-2022':dict(t=1.10,hell=205),'rieju-mrt-2018':dict(t=1.16,hell=165),'aprilia-125sx':dict(t=1.2,hell=165),'beta-rr-2021':dict(t=1.18,hell=165)}
def sicht(b):
    im,n,l,s=comp(b,BX[b],**KW[b]);rng=np.random.RandomState(4);c=rng.randint(70,255,(n,3));c[0]=0
    v=(c[l]*.6+im*.4).astype(np.uint8)
    for i in range(1,n):
        if s[i,4]<350:continue
        d=cv2.distanceTransform((l==i).astype(np.uint8),2,3);p=cv2.minMaxLoc(d)[3]
        for q,w in((0,0,0),3),((255,255,255),1):cv2.putText(v,str(i),(p[0]-10,p[1]+5),0,.5,q,w,16)
    return v
if __name__=='__main__':
    for b in BX:cv2.imwrite(f'neu/l_{b}.jpg',sicht(b),[1,90])
