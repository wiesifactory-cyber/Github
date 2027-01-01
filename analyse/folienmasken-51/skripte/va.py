# Vorher/Nachher: normal | vorher | nachher
import re,sys,json,numpy as np
src=open('liste.py').read().split("def pages")[0];exec(src)
def bild(L,t,n0,per=6,w=390,h=238,sc=1.62):
    out=[];cw=int(w*sc);chh=int(h*sc);f2=ImageFont.truetype(P,30)
    for k in range(0,len(L),per):
        q=L[k:k+per];o=Image.new('RGB',(3*cw+40,110+len(q)*(chh+58)),'white');D=ImageDraw.Draw(o);D.text((10,12),t,fill='black',font=G)
        for j,x in enumerate(('normal','Full Holo vorher','Full Holo nachher')):D.text((10+j*(cw+10),62),x,fill='#555' if j<2 else '#087a1c',font=f2)
        for i,(d,b,z,txt) in enumerate(q):
            m=np.load(f'chk/m_{d}__{b}.npy').astype(float)
            mm=m.copy();W_,H_=w,h
            if z=='v':mm[:,:640]=0;mm[:,1230:]=0
            else:mm[:,660:]=0
            mm[:280]=0;mm[560:]=0
            s=np.pad(mm.cumsum(0).cumsum(1),((1,0),(1,0)));T=s[h:,w:]-s[:-h,w:]-s[h:,:-w]+s[:-h,:-w]
            y,x=np.unravel_index(T.argmax(),T.shape);ys,xs=np.where(mm[y:y+h,x:x+w]>120)
            x=int(np.clip(x+(xs.min()+xs.max())//2-w//2,0,1600-w));y=int(np.clip(y+(ys.min()+ys.max())//2-h//2,0,m.shape[0]-h))
            Y=110+i*(chh+58);D.text((10,Y),f'{n0+k+i}. {d.replace("-"," ").title()} – {BN[b]}',fill='black',font=f2)
            for j,p in enumerate((f'chk/b_{d}__{b}.webp',f'chk/h_{d}__{b}.png',f'neu/h_{d}__{b}.png')):o.paste(Image.open(p).convert('RGB').crop((x,y,x+w,y+h)).resize((cw,chh),3),(10+j*(cw+10),Y+40))
        out.append(o)
    return out
O=A+B;O=sorted(range(len(O)),key=lambda i:i);AB=A+B
p=bild(AB,'Folienvorschau: Vorher und nachher',1)
for i,x in enumerate(p):x.save(f'neu/VN{i+1}.jpg',quality=88)
print(len(p),p[0].size)
