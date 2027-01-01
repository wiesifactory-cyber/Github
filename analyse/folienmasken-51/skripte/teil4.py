from teil2 import *
import numpy as np
def ring(d,b,bx,seeds,r,t=110,rt=22,hel=True,cut=(),keep=None,hl=0):
    x,y,w,h=bx;im=load(d,b,bx);R=(im[...,2]-np.maximum(im[...,0],im[...,1]))>rt
    alt=np.load(f'chk/m_{d}__{b}.npy').copy();a=alt[y:y+h,x:x+w]
    if seeds is None:f=(cv2.resize(a,(w*K,h*K),interpolation=cv2.INTER_CUBIC)>127).astype(np.uint8)
    else:
        n,l,s,_=cv2.connectedComponentsWithStats((outline(im,'hell',t)<1).astype(np.uint8),connectivity=4);print(b,[(int(p),int(q),int(s[l[int((q-y)*K),int((p-x)*K)],4])) for p,q in seeds if l[int((q-y)*K),int((p-x)*K)]],'daneben',[(int(p),int(q)) for p,q in seeds if not l[int((q-y)*K),int((p-x)*K)]]);
        su=[]
        for p,q in seeds:
            X,Y=int((p-x)*K),int((q-y)*K);u=np.unique(l[max(0,Y-9):Y+10,max(0,X-9):X+10]);u=[i for i in u if i];su.append(max(u,key=lambda i:s[i,4]))
        f=np.isin(l,su).astype(np.uint8)
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    M=cv2.dilate(f,cv2.getStructuringElement(2,(2*r+1,)*2))&(1-f)
    L=R|(im.min(2)>150) if hel else R
    if hl:L=R|(im.max(2)>hl)
    M&=cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    for q in cut:cv2.fillPoly(M,[np.round((np.array(q,float)-(x,y))*K).astype(np.int32)],0)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(M)
    for i in range(1,n):
        if s[i,4]<220:M[l==i]=0
    g=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.1);g=cv2.resize(np.clip((g-.5)*1.7+.55,0,1),(w,h),interpolation=cv2.INTER_AREA);g=(g*255).round()
    if keep:
        for kx,ky,kw,kh in keep:g[ky-y:ky-y+kh,kx-x:kx-x+kw]=a[ky-y:ky-y+kh,kx-x:kx-x+kw]
    alt[y:y+h,x:x+w]=g;np.save(f'neu/m_{d}__{b}.npy',alt)
c=lambda ox,oy,pts,s=3:[(ox+(px)/s,oy+(py)/s) for px,py in pts]
ring('rose-blum','aprilia-125sx',(805,300,345,85),c(760,300,[(348,125),(498,150),(726,120),(920,190),(200,110)]),19,hl=135,rt=16,keep=[(920,367,70,18)],cut=[[(790,300),(790,342),(812,330),(838,314),(900,319),(1000,315),(1000,300)],[(1030,295),(1150,295),(1150,338),(1122,338),(1035,322)],[(838,328),(858,328),(858,348),(838,348)]])
ring('rose-blum','beta-rr-2021',(685,325,335,95),[(733,356),(770,368),(797,368),(737,375),(762,377),(793,381),(831,385),(879,387),(920,392),(962,398)],12)
ring('rose-blum','rieju-mrt-2018',(740,290,330,90),c(740,295-110,[(437,413),(530,420),(692,424),(272,447),(322,450),(428,457),(492,460),(566,466),(714,460),(862,510)]),12,keep=[(770,300,52,55),(1008,335,60,45)],cut=[[(800,346),(1005,352),(1040,380),(740,380),(740,340)]])
ring('rose-blum','ktm-exc-2022',(440,230,650,240),None,13,hel=False,keep=[(955,385,135,85)])
# Blaze: Linienzug aus der Farbe, im Bereich des Logos
def blaze():
    x,y,w,h=745,280,160,65;f='m_blaze__ktm-exc-2022.npy';m=np.load('chk/'+f).copy();z=np.zeros((h*8,w*8),np.uint8)
    for di,L in [(2.4,[(355,180),(520,180),(680,178),(722,118)]),(1.7,[(722,118),(690,132),(600,132),(515,113),(440,98),(340,75),(375,65),(440,65),(515,92),(430,102),(335,122)]),(1.7,[(150,88),(190,82),(225,85),(335,122),(250,110),(150,88)]),(1.7,[(250,110),(330,130),(505,162),(355,180),(130,124),(25,94)]),(1.7,[(355,182),(480,238),(560,240),(650,235),(628,266)])]:
        P=np.array([[(740+p/4.8-x)*8,(280+q/4.8-y)*8] for p,q in L]).round().astype(np.int32);cv2.polylines(z,[P],False,255,int(di*8),cv2.LINE_AA)
    m[y:y+h,x:x+w]=cv2.resize(z,(w,h),interpolation=cv2.INTER_AREA);np.save('neu/'+f,m)
blaze()
far('loud-pipes','rieju-mrt-2022',(740,305,330,95),sat(0),[],holes=[[(740,398),(740,346),(762,347.5),(799,353.5),(835,348),(823,360),(823,398)],[(740,344),(762,345),(800,328),(821,327),(821,306),(740,306)]],modus='alt')
fbuild('loud-pipes','rieju-mrt-2022',F['loud-pipes','rieju-mrt-2022'])
for d,b,q in [('castles','rieju-mrt-2022',(640,300,775,420))]:
    m=np.load(f'neu/m_{d}__{b}.npy');m[q[1]:q[3],q[0]:q[2]]=0;np.save(f'neu/m_{d}__{b}.npy',m)
for (d,b),c in J.items():      # Splitter ausserhalb der Buchstaben
    import os
    f=f'neu/m_{d}__{b}.npy'
    if not os.path.exists(f):continue
    x,y,w,h=c['bx'];m=np.load(f);z=m[y:y+h,x:x+w];n,l,st,ce=cv2.connectedComponentsWithStats((z>25).astype(np.uint8))
    for i in range(1,n):
        if st[i,4]<110 or (st[i,2]<7):print(d,b,st[i].tolist(),(ce[i]+(x,y)).round().tolist());z[l==i]=0
    np.save(f,m)
zeig([('rose-blum','aprilia-125sx',(760,290,390,120)),('rose-blum','beta-rr-2021',(685,325,330,95)),('rose-blum','rieju-mrt-2018',(740,290,330,100)),('rose-blum','ktm-exc-2022',(440,240,330,140)),('rose-blum','ktm-exc-2022',(750,260,340,110)),('blaze','ktm-exc-2022',(640,255,330,100)),('loud-pipes','rieju-mrt-2022',(740,300,330,100))],'neu/s2.jpg',2,2.6)
