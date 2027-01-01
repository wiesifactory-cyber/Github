import numpy as np,cv2
from ly.ren import mask,ren,L
from ly.mw import kach
b='aprilia-125sx';r=next(x for x in L if x['d']=='voltage' and x['b']==b);a=np.array(kach('voltage',b)).astype(float)
W=np.median(a.min(3),0);Q=np.percentile(a.max(3),75,axis=0);t=mask('voltage',b).copy();alt=t.copy()
def zone(p):z=np.zeros((600,1200),np.uint8);cv2.fillPoly(z,[np.array(p,np.int32)],1);return z>0
li=zone([(212,237),(225,238),(300,244.5),(318,248),(345,252),(400,251),(432,251),(432,266),(395,287),(300,280),(262,278),(212,262)]);re=zone([(868,250),(892,238),(985,234),(1040,227),(1098,218),(1098,258),(1032,269),(988,272),(890,272),(868,262)])
z=zone([(604,173),(657,144),(657,161),(607,185)])
weiss=np.clip((W-120)/90,0,1);G=np.median(a.mean(3),0);S=a.max(3)-a.min(3);hg=((G>170)&(G<247)&(np.median(S,0)<8)).astype(np.uint8)
k,l=cv2.connectedComponents(hg,connectivity=4);aus=l==l[5,5];weiss=weiss*(1-cv2.GaussianBlur(cv2.dilate(aus.astype(np.float32),np.ones((2,2))),(0,0),.5))
for q in(li,re):t[q]=np.round(weiss[q]*255/2.125)
f=np.clip((Q-45)/110,0,1)*(1-np.clip((W-70)/60,0,1));t[z]=np.round(f[z]*255/2.125)
al=zone([(195,225),(435,225),(435,300),(195,300)])&~li|zone([(860,215),(1110,215),(1110,290),(860,290)])&~re
t[al]=0
np.save(f'ly/n/voltage__{b}.npy',t);ren(r,alt,'vt');ren(r,t)
def zz(g,x,y,w,h):return cv2.resize(np.uint8(g[y:y+h,x:x+w]),(900,900*h//w),interpolation=2)
A=cv2.imread(f'ly/o/vt_voltage__{b}.png');H=cv2.imread(f'ly/o/h_voltage__{b}.png')
cv2.imwrite('ly/V3.jpg',np.vstack([np.hstack([zz(A,*c),zz(H,*c)]) for c in((585,130,100,70),(190,220,260,90),(850,210,260,90),(190,130,920,200))]),[1,90])
