import cv2,numpy as np,glob,pickle
from scipy import ndimage as nd
M='../mock/'; W,H=1600,1193; OFF=850; CH=2844
def L(f):
    i=cv2.imread(f); return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA) if i.shape[:2]!=(H,W) else i
fs=sorted(glob.glob(M+'sc-*ktm-exc-2022*.webp')); S=np.stack([L(f) for f in fs]).astype(np.float32)
d=L(M+'sc-voltage-ktm-exc-2022.webp').astype(np.float32); film=L(M+'wf-folie-ktm-exc-2022.webp').max(2)>40
lum=S.mean(3); var=lum.std(0)
yy,xx=np.mgrid[:H,:W]
wheels=(np.hypot(xx-362,yy-609)<205)|(np.hypot((xx-1240),(yy-650))<190)
m=(var>30)
m=nd.binary_opening(m,iterations=1)
m=(m&~wheels)|(nd.binary_dilation(film,iterations=2)&(var>22))|(film&wheels&(var>18))
m=nd.binary_closing(m,iterations=3)
lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>350])
m[700:]=False
box=(xx>1230)&(xx<1372)&(yy>270)&(yy<395)
m|=nd.binary_opening(box&(lum.min(0)<225),iterations=1)&(nd.binary_dilation(m,iterations=45))
m=nd.binary_fill_holes(m&box)|m
soft=np.clip(cv2.GaussianBlur(cv2.dilate(m.astype(np.float32),np.ones((3,3))),(0,0),.9),0,1)
def nb(x,s): w=m.astype(np.float32); return cv2.GaussianBlur((x*w).astype(np.float32),(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-3)
p90=np.percentile(lum,88,axis=0).astype(np.float32)
g=nb(p90,30)/255
sm=cv2.medianBlur(np.clip(p90,0,255).astype(np.uint8),3)
vb=cv2.GaussianBlur(var.astype(np.float32),(0,0),1); gap=np.clip(1-vb/38,0,1)
dist=nd.distance_transform_edt(m)
up=np.clip(1-dist/5,0,1)*np.clip(-cv2.Sobel(cv2.GaussianBlur(m.astype(np.float32),(0,0),3),cv2.CV_32F,0,1)*-3,0,1)
nak=(24+50*g**1.8)*(1-.6*gap)+34*up
nak=np.dstack([nak*1.04,nak,nak*.98])
# dark neutral rims
def rims(im):
    h=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
    sat=((h[...,0]<12)|(h[...,0]>165))&(h[...,1]>45)&wheels&~m
    a=cv2.GaussianBlur(cv2.dilate(sat.astype(np.float32),np.ones((3,3))),(0,0),1)[...,None]*wheels[...,None]
    v=im.max(2)*.34+8; return im*(1-a)+np.dstack([v*1.05,v,v*.97])*a
base=rims(d)
# remove caption text
a,b=1008,1108
t=((np.arange(a,b)-a)/(b-a))[:,None,None]
ra=cv2.GaussianBlur(base[a-6:a].mean(0)[None],(0,0),12)[0]; rb=cv2.GaussianBlur(base[b:b+6].mean(0)[None],(0,0),12)[0]
base[a:b]=ra*(1-t)+rb*t
s3=soft[...,None]; design=base.copy()
naked=base*(1-s3)+nak*s3
hs=cv2.cvtColor((d/255).astype(np.float32),cv2.COLOR_BGR2HSV)
hue=hs[...,0]; isred=np.clip((hs[...,1]-.12)/.12,0,1)*((hue<28)|(hue>325))
hb=hs.copy(); hb[...,0]=np.where(isred>0,213,hue); hb[...,2]=np.where(isred>0,np.clip(hs[...,2]*1.18,0,1),hs[...,2])
bl=cv2.cvtColor(hb,cv2.COLOR_HSV2BGR)*255
blue=base*(1-isred[...,None]*s3)+bl*isred[...,None]*s3
# canvas
def canvas(im):
    c=np.zeros((CH,W,3),np.float32); c[OFF:OFF+H]=im
    tp=cv2.GaussianBlur(im[:8].mean(0)[None],(0,0),40)[0]; bt=cv2.GaussianBlur(im[-8:].mean(0)[None],(0,0),40)[0]
    c[:OFF]=tp; c[OFF+H:]=bt
    f=np.linspace(0,1,60)[:,None,None]; c[OFF:OFF+60]=tp*(1-f)+c[OFF:OFF+60]*f if True else 0
    for y0,y1 in((0,OFF),(OFF+H-90,CH)):
        b=cv2.GaussianBlur(cv2.copyMakeBorder(c[y0:y1],0,0,400,400,cv2.BORDER_REFLECT),(0,0),70)[:,400:-400]
        w=np.ones((y1-y0,1,1),np.float32)
        if y0: w[:90,0,0]=np.linspace(0,1,90)
        c[y0:y1]=c[y0:y1]*(1-w)+b*w
    c+=rng0.normal(0,.9,c.shape[:2])[...,None]
    return np.clip(c,0,255).astype(np.uint8)
rng0=np.random.default_rng(5)
bg=canvas(base)
# vectors
q=cv2.bilateralFilter(np.clip(d,0,255).astype(np.uint8),9,45,7)
lb=cv2.cvtColor(q,cv2.COLOR_BGR2LAB).astype(np.float32); lb[...,0]*=.8
pts=lb[m]; rng=np.random.default_rng(1); cv2.setRNGSeed(3)
_,_,C=cv2.kmeans(pts[rng.choice(len(pts),20000)],5,None,(3,40,.5),4,cv2.KMEANS_PP_CENTERS)
cl=np.full((H,W),-1); cl[m]=((pts[:,None]-C[None])**2).sum(2).argmin(1)
def part(x,y):
    if y>430 and x<700: return 'swing'
    if y>425 and x>1060: return 'fork'
    if x>975 and y<252 and x<1125: return 'mask'
    if x>1048 and (x>1105 or y<300): return 'fender'
    return 'rear' if x<690 else 'tank'
win={'rear':(3.0,5.1),'tank':(5.5,7.1),'mask':(7.3,8.1),'fender':(7.7,8.6),'fork':(8.4,9.2),'swing':(9.3,10.0)}
ft=np.full((H,W),99.,np.float32); paths=[]
comps=[]
for k in range(5):
    l,n=nd.label(nd.binary_opening(cl==k)) ; 
    for i,sl in enumerate(nd.find_objects(l)):
        r=(l[sl]==i+1); A=r.sum()
        if A<22: continue
        cy,cx=nd.center_of_mass(r); cx+=sl[1].start; cy+=sl[0].start
        comps.append((cx,cy,A,sl,r))
ext={}
for c in comps: ext.setdefault(part(c[0],c[1]),[]).append(c[0])
for cx,cy,A,sl,r in comps:
    p=part(cx,cy); a,b=win[p]; x0,x1=min(ext[p]),max(ext[p]); u=(cx-x0)/max(x1-x0,1)
    if p=='fork': u=(cy-430)/220
    t0=a+u*(b-a)*.5+rng.random()*.12
    tf=a+(b-a)*(.52+.42*u)+rng.random()*.08
    ft[sl][r]=tf
    cs,_=cv2.findContours(np.pad(r,1).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if len(c)<16: continue
        c=cv2.approxPolyDP(c,.9,True)[:,0].astype(np.float32)+[sl[1].start-1,sl[0].start-1]
        c=np.vstack([c,c[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if s[-1]>24: paths.append((t0,tf,c,s,p))
bad=ft>50; idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); ft=ft[tuple(idx)]
print('paths',len(paths),'points',sum(len(p[2]) for p in paths))
np.savez('layers.npz',bg=bg,naked=naked.clip(0,255).astype(np.uint8),red=design.clip(0,255).astype(np.uint8),blue=blue.clip(0,255).astype(np.uint8),ft=ft,soft=soft); pickle.dump((paths,win),open('paths.pkl','wb'))
cv2.imwrite('dbg.png',np.vstack([np.hstack([naked,design]),np.hstack([blue,np.dstack([(ft-3)/7*255]*3)*s3])]).clip(0,255).astype(np.uint8)[::1])
