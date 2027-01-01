import cv2,numpy as np,pickle,subprocess,sys
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
Z=np.load('layers.npz'); bg,naked,red,blue,ft=[Z[k] for k in('bg','naked','red','blue','ft')]
paths,win=pickle.load(open('paths.pkl','rb'))
W,H,OFF,CH=1600,1193,850,2844; FW,FH,FPS=1080,1920,30; DUR=17.4
ACC=(224,122,52) # BGR WF blue
xx=np.arange(W)[None].astype(np.float32); yy=np.arange(H)[:,None].astype(np.float32)
def ss(a,b,t): u=np.clip((t-a)/(b-a),0,1); return u*u*(3-2*u)
def eo(a,b,t): u=np.clip((t-a)/(b-a),0,1); return 1-(1-u)**4
def back(a,b,t): u=np.clip((t-a)/(b-a),0,1)-1; return 1+2.4*u**3+1.4*u**2
# camera: t, cx, cy(img), view width
K=[(0,790,500,1400),(2.35,790,500,1370),(3.0,490,300,760),(5.05,560,300,720),(5.7,900,310,700),(7.0,960,300,690),(7.5,1150,250,660),(8.3,1180,275,690),(8.8,1160,300,740),(9.15,1110,310,780),(9.6,560,330,790),(10.0,580,335,820),(10.7,790,500,1390),(16,790,500,1350)]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=u*u*u*(u*(u*6-15)+10) if b[0]-a[0]<1 else u
            return [a[i]*(1-u)+b[i]*u for i in(1,2,3)]
    return K[-1][1:]
F=lambda w,s: ImageFont.truetype(f'bc{w}.ttf',s)
def text(lines,size,w=900,col=(14,15,18),ls=.92,track=0):
    f=F(w,size); wd=int(max(f.getlength(l if isinstance(l,str) else l[0]) for l in lines))+8
    im=Image.new('RGBA',(wd,int(size*ls*len(lines)+size*.35)),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        c=col
        if not isinstance(l,str): l,c=l
        d.text((2,i*size*ls),l,font=f,fill=c)
    return np.array(im)
BL=(52,122,224)
def bubble(lines,me=False,size=52):
    S=2;f=F(700,size*S); wd=max(f.getlength(l) for l in lines); px,py=34*S,24*S; lh=size*S*1.08
    w=int(wd+2*px); h=int(lh*len(lines)+2*py); im=Image.new('RGBA',(w+20*S,h+10*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    c=BL if me else (30,32,37); x0=0 if me else 20*S
    d.rounded_rectangle((x0,0,x0+w-1,h-1),34*S,fill=c)
    if me: d.polygon([(w-34*S,h-40*S),(w+16*S,h+2*S),(w-50*S,h-1)],fill=c)
    else: d.polygon([(x0+34*S,h-40*S),(x0-16*S,h+2*S),(x0+50*S,h-1)],fill=c)
    for i,l in enumerate(lines): d.text((x0+px,py+i*lh-4*S),l,font=f,fill='white')
    return np.array(im.resize((im.width//S,im.height//S),Image.LANCZOS))
lg=Image.open('logo.jpg').convert('RGB'); a=np.asarray(lg).astype(np.float32); al=np.clip((255-a.min(2))/200,0,1); al[a.max(2)<60]=1
logo=np.dstack([np.where(al[...,None]>0.02,np.clip((a-255*(1-al[...,None]))/np.maximum(al[...,None],.02),0,255),0),al*255]).astype(np.uint8)
logo=np.array(Image.fromarray(logo).resize((400,175),Image.LANCZOS))
T=dict(hook=text(['DEIN BIKE.','DEIN DEKOR.',('GIBT’S NUR EINMAL.',BL)],132),
 b1=bubble(['Rot, Weiß, Schwarz.','Startnummer 450. Geht das?']),
 b2=bubble(['Klar. Wir legen los.'],True),
 draw=text(['VON GRUND AUF','GEZEICHNET.'],116),
 b3=bubble(['Mega! Und in Blau?']),b4=bubble(['Kein Problem.'],True),
 fein=text(['BIS INS','KLEINSTE DETAIL.'],116),
 free=text(['ÄNDERUNGEN?',('GRATIS.',BL)],150),
 end=text(['FULL CUSTOM.',('DEIN DESIGN.',BL)],158), sub=text(['Für jede Marke. Jedes Modell.'],62,700),
 cta=text(['Schick uns deine Idee per DM'],58,800),hd=text(['@wiesi_factory_customs'],50,700,(90,94,102)))
def put(f,s,x,y,a=1,sc=1,anchor=(0,0)):
    if a<=.003 or sc<=.02: return
    h,w=s.shape[:2]
    if abs(sc-1)>.002:
        s=cv2.resize(s,(max(1,int(w*sc)),max(1,int(h*sc))),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
        x+=(w-s.shape[1])*anchor[0]; y+=(h-s.shape[0])*anchor[1]; h,w=s.shape[:2]
    x,y=int(round(x)),int(round(y)); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,FW),min(y+h,FH)
    if x1<=x0 or y1<=y0: return
    p=s[y0-y:y1-y,x0-x:x1-x]; al=p[...,3:]/255.*a
    f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al)+p[...,2::-1]*al).astype(np.uint8)
def rise(f,k,x,y,a,b,t):  # fade+slide text
    i=eo(a,a+.35,t); o=ss(b-.2,b,t); put(f,T[k],x,y+(1-i)*50-o*30,i*(1-o))
def pop(f,k,x,y,a,b,t,anc):
    i=back(a,a+.3,t) if t>=a else 0; o=ss(b-.18,b,t); put(f,T[k],x,y-o*30,(1-o)*min(1,i*1.5),max(i,0),anc)
CUR=np.array([(0,0),(0,62),(14,49),(24,72),(35,67),(25,45),(44,45)],np.float32)*1.05
# cursor target track
cen=sorted([(0.5*(p[0]+p[1]),p[2].mean(0)) for p in paths],key=lambda c:c[0])
ct=np.array([c[0] for c in cen]); cp=np.array([c[1] for c in cen])
def cursor(t):
    w=np.exp(-((ct-t)/.13)**2)+1e-9*np.exp(-np.abs(ct-t)); return (cp*w[:,None]).sum(0)/w.sum()
def tm(o):  # holds for reading time
    return float(np.interp(o,[0,.3,.9,3.1,3.8,12.95,13.35,17.4],[0,.28,.32,2.5,2.62,11.75,11.8,15.85]))
def frame(n):
    t=tm(n/FPS)
    if t<1.2:  # peel decal off, right to left
        e=ss(.55,1.1,t)*1750-60; a=np.clip((xx+yy*.35-(1750-e))/24+.5,0,1)[...,None]; im=red*(1-a)+naked*a
        g=np.exp(-((xx+yy*.35-(1750-e))/14)**2)[...,None]*Z_soft*(.0 if e<0 else 1)
        im=im*(1-g)+np.array([255,225,190.])*g
    elif t<11.6:
        a=np.clip((t-ft)/.22,0,1); a=(a*a*(3-2*a))[...,None]; fl=(4*a*(1-a))*.35*Z_soft
        im=naked*(1-a)+red*a; im=im*(1-fl)+np.array([255,200,120.])*fl
    else:
        e=ss(12.15,12.85,t)*2050-60; pos=xx+yy*.35; a=np.clip((e-pos)/24+.5,0,1)[...,None]; im=red*(1-a)+blue*a
        g=np.exp(-((pos-e)/16)**2)[...,None]*Z_soft*(1 if t<12.85 else 0); im=im*(1-g)+255*g
    c=bg.copy(); r=c[OFF:OFF+H]; r[60:-90]=np.clip(im,0,255).astype(np.uint8)[60:-90]
    hb=np.clip(im[:60],0,255); f0=np.linspace(0,1,60)[:,None,None]; r[:60]=(bg[OFF-1]*(1-f0)+hb*f0).astype(np.uint8)
    cx,cy,vw=cam(t); s=FW/vw; yc=.51
    M=np.array([[s,0,FW/2-cx*s],[0,s,FH*yc-(cy+OFF)*s]],np.float32)
    f=cv2.warpAffine(c,M,(FW,FH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s>1: f=cv2.addWeighted(f,1.45,cv2.GaussianBlur(f,(0,0),2.0),-.45,0)
    # vectors
    if 2.9<t<10.6:
        ov=f.copy(); any_=False
        for t0,tf,p,L,_ in paths:
            if t<t0 or t>tf+.28: continue
            any_=True
            u=eo(t0,min(t0+.75,tf+.1),t)*L[-1]; k=int(np.searchsorted(L,u)); q=p[:max(k,1)]
            if k<len(p): v=(u-L[k-1])/max(L[k]-L[k-1],1e-3) if k>0 else 0; q=np.vstack([q,p[max(k-1,0)]*(1-v)+p[k]*v])
            q=q*s+[M[0,2],M[1,2]+OFF*s]; Q=np.round(q*16).astype(np.int32)
            cv2.polylines(ov,[Q],False,(255,206,80),2 if L[-1]>110 else 1,cv2.LINE_AA,4)
            if L[-1]>110:
                for a_ in q[::max(1,len(p)//8)]:
                    x,y=int(a_[0]),int(a_[1]); cv2.rectangle(ov,(x-3,y-3),(x+3,y+3),(255,255,255),-1); cv2.rectangle(ov,(x-3,y-3),(x+3,y+3),ACC,1)
        if any_: f=cv2.addWeighted(ov,.95,f,.05,0)
        ca=ss(2.9,3.1,t)*(1-ss(10.1,10.4,t))
        if ca>0:
            pt=cursor(np.clip(t,3.2,9.9))*s+[M[0,2],M[1,2]+OFF*s]; P=np.round((CUR+pt)*16).astype(np.int32); o=f.copy()
            cv2.fillPoly(o,[P+48],(120,120,120),cv2.LINE_AA,4); cv2.fillPoly(o,[P],(20,20,20),cv2.LINE_AA,4); cv2.polylines(o,[P],True,(255,255,255),3,cv2.LINE_AA,4); f=cv2.addWeighted(o,ca,f,1-ca,0)
    if t<1.15:
        o=ss(.95,1.15,t); put(f,T['hook'],70,215-o*30,1-o)
    pop(f,'b1',60,290,1.2,2.95,t,(0,1)); pop(f,'b2',FW-60-T['b2'].shape[1],485,1.95,2.95,t,(1,1))
    rise(f,'draw',70,270,3.2,6.9,t); rise(f,'fein',70,270,7.3,10.3,t)
    pop(f,'b3',60,290,10.75,12.05,t,(0,1)); pop(f,'b4',FW-60-T['b4'].shape[1],425,11.45,12.05,t,(1,1))
    rise(f,'free',70,270,12.15,13.45,t)
    rise(f,'end',70,195,13.5,99,t); rise(f,'sub',74,505,13.7,99,t)
    i=eo(13.95,14.3,t); put(f,logo,(FW-400)//2,1412+(1-i)*40,i)
    rise(f,'cta',(FW-T['cta'].shape[1])//2,1318,13.85,99,t)
    return f
Z_soft=Z['soft'][...,None]
def enc(n): return frame(n).tobytes()
if __name__=='__main__':
    if sys.argv[1]=='s':
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(4) as p: fr=p.map(frame,[int(t*FPS) for t in ts])
        for t_,g_ in zip(ts,fr): cv2.imwrite(f'f_{t_}.png',g_)
        fr=[cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA) for f in fr]; c=4
        while len(fr)%c: fr.append(fr[-1]*0)
        cv2.imwrite('prev.png',np.vstack([np.hstack(fr[i:i+c]) for i in range(0,len(fr),c)]))
    else:
        N=int(DUR*FPS); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-color_range','pc','-s','1080x1920','-r','30','-i','-','-vf','scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4) as po:
            for b in po.imap(enc,range(N),chunksize=4): p.stdin.write(b)
        p.stdin.close(); print(p.wait())
