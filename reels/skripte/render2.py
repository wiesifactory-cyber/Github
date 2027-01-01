import cv2,numpy as np,pickle,subprocess,sys,random
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
Z=np.load('layers2.npz'); bg,naked,art0,art1,AL,m=[Z[k] for k in('bg','naked','art0','art1','al','m')]; X0,Y0,X1,Y1=Z['box']
W,H,OFF,CH=1600,1193,850,2844; FW,FH,FPS=1080,1920,30
ACC=(224,122,52); ZS=AL[...,None]
shapes=pickle.load(open('shapes.pkl','rb')); rnd=random.Random(2)
win={'rear':(3.0,5.1),'tank':(5.4,7.1),'mask':(7.3,8.1),'fender':(7.7,8.6),'fork':(8.4,9.2),'swing':(9.3,10.0),'name':(12.75,13.75)}
ext={'rear':(235,690),'tank':(700,1095),'mask':(1000,1110),'fender':(1065,1350),'fork':(450,650),'swing':(385,660),'name':(930,1075)}
BH,BW=art0.shape[:2]; md=cv2.dilate(m.astype(np.uint8),np.ones((5,5)))>0
xx=np.arange(BW)[None].astype(np.float32); yy=np.arange(BH)[:,None].astype(np.float32); ix=X0+xx/2; iy=Y0+yy/2
ft=np.full((BH,BW),9.5,np.float32); ftn=np.full((BH,BW),99.,np.float32); paths=[]
for s in shapes:
    p=s['part']; a,b=win[p]; e0,e1=ext[p]
    mk=np.zeros((BH,BW),np.uint8); Q=[np.round((q-[X0,Y0])*2*16).astype(np.int32) for q in s['polys']]
    cv2.fillPoly(mk,Q,1,cv2.LINE_8,4)
    if s['stroke']: cv2.polylines(mk,Q,True,1,int(s['stroke'][1]*2),cv2.LINE_8,4)
    tgt=ftn if p=='name' else ft
    if not s['draw']:
        c=np.clip(((iy if p=='fork' else ix)-e0)/(e1-e0),0,1)*np.ones_like(ft); tgt[mk>0]=(a+(b-a)*(.45+.38*c))[mk>0]; continue
    for q in s['polys'] if p!='name' else s['polys']:
        q=np.vstack([q,q[:1]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        if L[-1]<14: continue
        n=max(int(L[-1]/2.5),6); u=np.linspace(0,L[-1],n); q=np.c_[np.interp(u,L,q[:,0]),np.interp(u,L,q[:,1])]
        ins=md[np.clip(q[:,1].astype(int),0,H-1),np.clip(q[:,0].astype(int),0,W-1)]
        k=0
        while k<n:
            if not ins[k]: k+=1; continue
            j=k
            while j<n and ins[j]: j+=1
            if j-k>4:
                g=q[k:j]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))]; cen=g.mean(0)[1 if p=='fork' else 0]
                c=np.clip((cen-e0)/(e1-e0),0,1); t0=a+c*(b-a)*.5+rnd.random()*.15; paths.append((t0,a+(b-a)*(.55+.4*c)+rnd.random()*.06,g,l,p))
            k=j
    c=np.clip(((iy if p=='fork' else ix)-e0)/(e1-e0),0,1)*np.ones_like(ft); tgt[mk>0]=(a+(b-a)*(.55+.4*c))[mk>0]
ft=np.minimum(ft,10.0)
def ss(a,b,t): u=np.clip((t-a)/(b-a),0,1); return u*u*(3-2*u)
def eo(a,b,t): u=np.clip((t-a)/(b-a),0,1); return 1-(1-u)**4
def back(a,b,t): u=np.clip((t-a)/(b-a),0,1)-1; return 1+2.4*u**3+1.4*u**2
# camera: t, cx, cy(img), view width
K=[(0,790,500,1400),(2.35,790,500,1370),(3.0,490,300,760),(5.05,560,300,720),(5.7,900,310,700),(7.0,960,300,690),(7.5,1150,250,660),(8.3,1180,275,690),(8.8,1160,300,740),(9.15,1110,310,780),(9.6,560,330,790),(10.0,580,335,820),(10.7,790,500,1390),(12.25,790,500,1380),(12.8,1000,300,640),(14.2,1005,300,615),(14.75,790,500,1390),(21,790,500,1350)]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=u*u*u*(u*(u*6-15)+10) if b[0]-a[0]<1 else u
            return [a[i]*(1-u)+b[i]*u for i in(1,2,3)]
    return list(K[-1][1:])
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
 b1=bubble(['Sunset. Palmen. Die 27.','Kriegt ihr das hin?']),
 b2=bubble(['Klar. Vorschau in 5 Tagen.'],True),
 draw=text(['VON GRUND AUF','GEZEICHNET.'],116),
 b3=bubble(['Mega! Geht noch','mein Name drauf?']),b4=bubble(['Klar, machen wir.'],True),
 fein=text(['BIS INS','KLEINSTE DETAIL.'],116),
 free=text(['ÄNDERUNGEN?',('GRATIS.',BL)],150),
 real=text(['JEDES EIN',('EINZELSTÜCK.',BL)],140,ls=1.1),rsub=text(['Echte Full-Custom-Kundenbikes'],58,700),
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
def tm(o):
    return float(np.interp(o,[0,.3,.9,1.9,3.2,3.9,9.9,12.0,12.35,20.1],[0,.28,.32,1.3,2.4,2.62,10.1,12.1,12.2,19.95]))
DUR=20.2
def card(fn,S=960):
    im=Image.open('../fc/'+fn).convert('RGB'); k=min(im.size); im=im.crop(((im.width-k)//2,(im.height-k)//2,(im.width+k)//2,(im.height+k)//2)).resize((S+80,S+80),Image.LANCZOS)
    return np.array(im)[...,::-1]
CARDS=[card(f'full-custom-{n}.webp') for n in('ktm-holo-lila','ktm-blau-weiss','derbi-rot','ktm-lila-gold')]
mk=Image.new('L',(960*2,960*2),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,1919,1919),72,fill=255); MK=np.array(mk.resize((960,960),Image.LANCZOS))[...,None]/255.
P0,PD=14.55,.68
def frame(n):
    t=tm(n/FPS)
    if t<1.2:
        e=ss(.55,1.1,t)*3100-100; d=xx+yy*.35-(3100-e); a=np.clip(d/40+.5,0,1)[...,None]; im=art1*(1-a)+naked*a
        g=np.exp(-(d/26)**2)[...,None]*ZS*(e>0); im=im*(1-g)+np.array([255,235,215.])*g
    elif t<11.6:
        a=np.clip((t-ft)/.2,0,1); a=(a*a*(3-2*a))[...,None]; fl=(4*a*(1-a))*.35*ZS
        im=naked*(1-a)+art0*a; im=im*(1-fl)+np.array([255,225,190.])*fl
    else:
        a=np.clip((t-ftn)/.2,0,1)[...,None]; fl=(4*a*(1-a))*.4*ZS; im=art0*(1-a)+art1*a; im=im*(1-fl)+255*fl
    im=np.clip(im,0,255).astype(np.uint8)
    cx,cy,vw=cam(t); s=FW/vw; yc=.51; M=np.array([[s,0,FW/2-cx*s],[0,s,FH*yc-(cy+OFF)*s]],np.float32)
    bx,by=(X0,Y0+OFF)
    if s<1.1:
        c=BG1.copy(); c[by:by+BH//2,bx:bx+BW//2]=cv2.resize(im,(BW//2,BH//2),interpolation=cv2.INTER_AREA)
        f=cv2.warpAffine(c,M,(FW,FH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    else:
        c=bg.copy(); c[by*2:by*2+BH,bx*2:bx*2+BW]=im; M2=M.copy(); M2[:,:2]/=2
        f=cv2.warpAffine(c,M2,(FW,FH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # vectors
    if 2.9<t<10.6 or 12.6<t<14.2:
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
        ca=ss(2.9,3.1,t)*(1-ss(10.1,10.4,t))+ss(12.6,12.8,t)*(1-ss(13.8,14.1,t))
        if ca>0:
            pt=cursor(np.clip(t,3.2,9.9) if t<11 else np.clip(t,12.9,13.7))*s+[M[0,2],M[1,2]+OFF*s]; P=np.round((CUR+pt)*16).astype(np.int32); o=f.copy()
            cv2.fillPoly(o,[P+48],(120,120,120),cv2.LINE_AA,4); cv2.fillPoly(o,[P],(20,20,20),cv2.LINE_AA,4); cv2.polylines(o,[P],True,(255,255,255),3,cv2.LINE_AA,4); f=cv2.addWeighted(o,ca,f,1-ca,0)
    if t<1.15:
        o=ss(.95,1.15,t); put(f,T['hook'],70,215-o*30,1-o)
    pop(f,'b1',60,290,1.2,2.95,t,(0,1)); pop(f,'b2',FW-60-T['b2'].shape[1],485,1.95,2.95,t,(1,1))
    rise(f,'draw',70,270,3.2,6.9,t); rise(f,'fein',70,270,7.3,10.3,t)
    pop(f,'b3',60,290,10.75,12.3,t,(0,1)); pop(f,'b4',FW-60-T['b4'].shape[1],485,11.5,12.3,t,(1,1))
    rise(f,'free',70,215,12.55,14.4,t)
    PE=P0+PD*len(CARDS)
    if P0-.05<t<PE+.4:
        w=ss(P0-.05,P0+.2,t)*(1-ss(PE,PE+.3,t)); f=cv2.addWeighted(WASH,w,f,1-w,0)
        for i,cd in enumerate(CARDS):
            st=P0+i*PD
            if t<st or (i+1<len(CARDS) and t>st+PD+.25): continue
            e=eo(st,st+.28,t); z=int(40*ss(st,st+PD+.3,t)); o=1-ss(PE,PE+.22,t) if i==len(CARDS)-1 else 1
            q=cv2.resize(cd[z//2:cd.shape[0]-z//2,z//2:cd.shape[1]-z//2],(960,960),interpolation=cv2.INTER_AREA)
            x=int(60+(1-e)*1080); vis=min(960,FW-x)
            if vis<=0: continue
            al=MK[:,:vis]*o; y0=560; f[y0:y0+960,x:x+vis]=(f[y0:y0+960,x:x+vis]*(1-al)+q[:,:vis]*al).astype(np.uint8)
    rise(f,'real',70,150,P0+.05,PE+.15,t); rise(f,'rsub',74,468,P0+.2,PE+.15,t)
    E_=PE+.2
    rise(f,'end',70,195,E_,99,t); rise(f,'sub',74,505,E_+.15,99,t)
    i=eo(E_+.4,E_+.75,t); put(f,logo,(FW-400)//2,1412+(1-i)*40,i)
    rise(f,'cta',(FW-T['cta'].shape[1])//2,1318,E_+.3,99,t)
    return f
BG1=cv2.resize(bg,(W,CH),interpolation=cv2.INTER_AREA)
WASH=np.repeat(np.linspace(253,226,FH).astype(np.uint8)[:,None,None],FW,1).repeat(3,2)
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
