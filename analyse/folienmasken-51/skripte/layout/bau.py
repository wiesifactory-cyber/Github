import cv2,os,numpy as np
import ly.fuell as F
from ly.zell import barr2
from ly.v2 import dec
from ly.ren import L,ren,mask
from multiprocessing import Pool
R={(r['d'],r['b']):r for r in L};S=3
def ers(d,b,N,zone):
    "N = neue Folie 0..255 in zone (bool); ausserhalb bleibt alles wie es ist"
    f=f'ly/n/{d}__{b}.npy';t=(np.load(f) if os.path.exists(f) else mask(d,b)).copy();t[zone]=np.round(N[zone]/2.125).astype(np.uint8);np.save(f,t)
def vol(b):
    o,N,log=F.ergaenze('voltage',b);G=np.zeros((600,1200),np.uint8);k,l,s,_=cv2.connectedComponentsWithStats((N>100).astype(np.uint8))
    K=cv2.dilate((N>100).astype(np.uint8),np.ones((9,9),np.uint8));k,l,s,_=cv2.connectedComponentsWithStats(K)
    Z=np.zeros((600,1200),bool)
    for i in range(1,k):
        A=((N>100)&(l==i)).sum()
        if A<350:continue
        Z|=l==i
    return 'voltage',b,N,Z
def poly(px,org,f,oy,lo=()):
    M=np.zeros((600*8,1200*8),np.uint8);w=lambda q:np.round((np.array([[x/f+org[0],(y-oy)/f+org[1]] for x,y in q]))*8).astype(np.int32)
    for q in px:cv2.fillPoly(M,[w(q)],255)
    for q in lo:cv2.fillPoly(M,[w(q)],0)
    return cv2.resize(M,(1200,600),interpolation=cv2.INTER_AREA)
def box(x0,y0,x1,y1):z=np.zeros((600,1200),bool);z[y0:y1,x0:x1]=True;return z
def ers(d,b,N,zone):
    f=f'ly/n/{d}__{b}.npy';t=(np.load(f) if os.path.exists(f) else mask(d,b)).copy();v=np.round(N[zone]/2.125).astype(np.uint8)
    hell=(t[zone]>127).mean()>.5;t[zone]=255-v if hell else v;np.save(f,t);return hell
if __name__=='__main__':
    for f in os.listdir('ly/n'):
        if not f.startswith('buddy__'):os.remove('ly/n/'+f)
    for b in ['aprilia-2007','aprilia-2018','beta-rr-2021','derbi-2012','derbi-2018','rieju-mrt-2018','rieju-mrt-2022','sherco-sm-50','ktm-exc-2022']:
        d,b,N,Z=vol(b);h=[]
        k,l=cv2.connectedComponents(Z.astype(np.uint8))
        for i in range(1,k):h.append(bool(ers(d,b,N,l==i)))
        print(d,b,'hell',h)
    k,l,_,_=F.zellen('influ-black','derbi-2012');Q=np.zeros(l.shape,np.uint8)
    for x,y in ((511,427),(529,425),(514,443),(548,421),(575,397)):
        c=l[y*S+1,x*S+1];n=(l==c).sum()//9;print('zelle',x,y,c,n)
        if c and n<2500:Q[l==c]=255
    Q=cv2.resize(cv2.morphologyEx(Q,cv2.MORPH_CLOSE,np.ones((3,3))),(1200,600),interpolation=cv2.INTER_AREA);Zb=box(450,380,606,455)
    for d,b in (('influ-black','derbi-2012'),('influ-black','gilera-2012')):print(d,b,ers(d,b,Q,Zb))
    for b in ('gilera-2012','derbi-2012'):
        k,l,_,_=F.zellen('influ',b);Q=np.zeros(l.shape,np.uint8)
        for x,y in ((511,427),(527,427),(513,440),(535,425),(555,418),(583,400)):
            c=l[y*S+1,x*S+1];n=(l==c).sum()//9;print('influ',b,x,y,c,n)
            if c and n<4000:Q[l==c]=255
        cv2.polylines(Q,[np.array([(548*3,404*3),(551*3,408*3),(551*3,434*3)])],False,0,4)
        ers('influ',b,cv2.resize(cv2.morphologyEx(Q,cv2.MORPH_CLOSE,np.ones((3,3))),(1200,600),interpolation=cv2.INTER_AREA),Zb)
    # Buddy Beta von Hand
    f1=1700/210
    N=poly([[(82,137),(505,127),(538,195),(462,333),(65,264),(105,200)],
      [(522,128),(735,120),(960,152),(958,160),(720,173),(692,238),(870,236),(846,290),(660,293),(640,338),(588,347),(910,335),(882,392),(785,394),(470,333),(548,210)],
      [(1015,148),(1195,104),(1412,97),(1432,150),(1240,157),(1288,166),(1196,382),(1016,387),(1118,160)],
      [(1490,97),(1638,92),(1697,222),(1515,372),(1250,380),(1515,160)]],(340,170),f1,0,
      [[(280,188),(405,186),(245,266)],[(415,245),(515,180),(493,247)],[(1430,315),(1548,255),(1575,312)]])
    ers('buddy','beta-rr-2021',N,box(305,148,578,248))
    f2=1700/105
    N2=poly([[(505,180),(1335,205),(1385,300),(1205,640),(1222,700),(1190,760),(725,735),(410,490),(510,300)]],(630,170),f2,0,
      [[(880,290),(1140,300),(800,445)],[(1140,430),(1360,290),(1300,440)],[(600,645),(945,505),(905,635)]])
    N3=poly([[(280,594),(470,638),(720,616),(735,651),(712,658),(478,648),(445,710),(627,714),(597,772),(412,763),(392,804),(332,812),(655,823),(628,879),(222,868),(205,811),(310,681)],
      [(735,614),(790,604),(1170,611),(1195,678),(1000,671),(1058,678),(968,834),(760,876),(875,661),(745,656)],
      [(1240,618),(1400,623),(1450,754),(1085,813),(1262,681)]],(680,170),f1,486)
    ers('buddy','beta-rr-2021',np.maximum(N2,N3),box(628,148,900,248))
    # Lava Stripe Aprilia 2007: weisse Schrift direkt aus dem Bild
    a=cv2.imread('ly/o/b_lava-stripe__aprilia-2007.png');g=a.min(2);k,l,s,_=cv2.connectedComponentsWithStats((g>241).astype(np.uint8),connectivity=8)
    for x0,y0,x1,y1,pg in ((505,100,632,212,None),(105,325,235,440,None),(185,115,292,178,[(196,126),(290,156.5),(285,171),(194,140)]),(455,352,565,408,[(465,387),(555,359),(558,371),(468,402)])):
        if pg:
            G=np.zeros((4800,9600),np.uint8);cv2.fillPoly(G,[np.round(np.array(pg)*8).astype(np.int32)],255);v=np.minimum(cv2.resize(G,(1200,600),interpolation=cv2.INTER_AREA),np.clip((g.astype(float)-110)*2.6,0,255)).astype(np.uint8)
        else:
            K=np.zeros_like(g)
            for i in range(1,k):
                x,y,w,h,A=s[i];q=l==i
                if x>=x0-3 and y>=y0-3 and x+w<=x1+3 and y+h<=y1+3 and A>6 and g[q].mean()>249 and (A>500):K[q]=1
            K=cv2.morphologyEx(K,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));v=np.where(cv2.dilate(K,np.ones((3,3),np.uint8))>0,np.clip((g.astype(float)-130)*2.3,0,255),0).astype(np.uint8)
        ers('lava-stripe','aprilia-2007',v,box(x0,y0,x1,y1))
    # Survivor Rieju 2022 rechts
    F.barr=barr2;k,l,s,_=F.zellen('survivor','rieju-mrt-2022');m=np.isin(l,[340,696,565,567,443,354,694,791,645,830,765]).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));ers('survivor','rieju-mrt-2022',cv2.resize(m,(1200,600),interpolation=cv2.INTER_AREA),box(645,160,935,262))
    J=[f[:-4].split('__') for f in os.listdir('ly/n')]
    with Pool(4) as p:p.starmap(ren,[(R[d,b],np.load(f'ly/n/{d}__{b}.npy')) for d,b in J])
    print(len(J))
