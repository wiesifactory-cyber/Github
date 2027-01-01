# 2x layers inside the decal box, with the plastic's own light and seams
import cv2,numpy as np,glob
exec(open('prep.py').read().split('# vectors')[0])
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.8)>.5
soft=np.clip(cv2.GaussianBlur(cv2.dilate(m.astype(np.float32),np.ones((3,3))),(0,0),.9),0,1)
p90=np.percentile(lum,94,axis=0).astype(np.float32)
X0,Y0,X1,Y1=224,92,1376,668
up2=lambda a,i=cv2.INTER_CUBIC: cv2.resize(a[Y0:Y1,X0:X1].astype(np.float32),None,fx=2,fy=2,interpolation=i)
sh=np.clip(nb(p90,20)/238,.55,1.06)
gl=np.clip((nb(p90,16)/255-.86)/.14,0,1)*16+30*up
al=np.clip((cv2.GaussianBlur(up2(soft),(0,0),1.0)-.5)*1.9+.5,0,1)[...,None]
b2=up2(base); b2=cv2.addWeighted(b2,1.35,cv2.GaussianBlur(b2,(0,0),1.6),-.35,0)
out={}
for n in(0,1):
    a=cv2.imread(f'art{n}.png')[Y0*2:Y1*2,X0*2:X1*2].astype(np.float32)
    a=a*up2(sh)[...,None]+up2(gl)[...,None]
    out[f'art{n}']=np.clip(b2*(1-al)+a*al,0,255).astype(np.uint8)
nak=(24+50*(nb(p90,30)/255)**1.8)+30*up; nak=np.dstack([nak*1.04,nak,nak*.98]); nk=up2(nak); out['naked']=np.clip(b2*(1-al)+nk*al,0,255).astype(np.uint8)
c2=cv2.resize(bg,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
np.savez('layers2.npz',bg=c2,al=al[...,0],box=np.array([X0,Y0,X1,Y1]),m=m,**out)
t=c2.copy(); t[(OFF+Y0)*2:(OFF+Y1)*2,X0*2:X1*2]=out['art1']; cv2.imwrite('art_comp.png',t[(OFF+20)*2:(OFF+900)*2,300:2900])
