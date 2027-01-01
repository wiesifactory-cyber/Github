import sys;from teil2 import *
WB='aprilia-125sx aprilia-2007 aprilia-2018 beta-rr-2021 derbi-2012 derbi-2018 ktm-exc-2022 rieju-mrt-2018 rieju-mrt-2022 sherco-sm-50'.split()
def stern(b,t=128,cut=()):
    bx=(300,200,920,300);x,y,w,h=bx;im=load('starchaser',b,bx);mx=im.max(2);sa=mx-im.min(2)
    kl=cv2.resize(cv2.medianBlur(mx.clip(0,255).astype(np.uint8),9),(w,h),interpolation=cv2.INTER_AREA);e=cv2.getStructuringElement(2,(31,31))
    hi=cv2.GaussianBlur(cv2.dilate(kl,e).astype(np.float32),(0,0),9);lo=cv2.GaussianBlur(cv2.erode(kl,e).astype(np.float32),(0,0),9)
    thr=np.maximum(t,np.where(hi-lo>45,np.minimum(.58*hi+.42*lo,205),t));thr[:,720-x:]=t;thr=cv2.resize(thr,(w*K,h*K))
    M=((mx>thr)&(sa<40)).astype(np.uint8)
    A=[np.load(f'chk/m_{d}__{b}.npy')[y:y+h,x:x+w] for d in('starchaser','white-starchaser')]
    # grosse Schrift: nur Teile, die auch eine der alten Masken im Umfeld hatte
    big=np.zeros((h,w),np.uint8)
    for a in A:
        n,l,s,_=cv2.connectedComponentsWithStats((a>100).astype(np.uint8))
        for i in range(1,n):
            if s[i,4]>250 and s[i,3]>16:big[l==i]=1
    Z=cv2.morphologyEx(big,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));Z=cv2.resize(Z,None,fx=K,fy=K,interpolation=cv2.INTER_NEAREST)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(3,3)));M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(10,10)));
    Po=lambda q:np.round((np.array(q,float)-(x,y))*K).astype(np.int32)
    for q in DAZU.get(b,[]):cv2.fillPoly(Z,[Po(q)],1)
    M&=Z
    for q in WEG.get(b,[]):cv2.fillPoly(M,[Po(q)],0)
    n,l,s,_=cv2.connectedComponentsWithStats(M,connectivity=4)
    for i in range(1,n):
        if s[i,4]<350:M[l==i]=0
    f=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.3);f=cv2.resize(np.clip((f-.5)*1.7+.5,0,1),(w,h),interpolation=cv2.INTER_AREA);f=(f*255).round()
    alt=np.load(f'chk/m_white-starchaser__{b}.npy').copy();o=alt[y:y+h,x:x+w]
    n,l,s,_=cv2.connectedComponentsWithStats((o>40).astype(np.uint8));bz=cv2.resize(Z,(w,h),interpolation=cv2.INTER_NEAREST)>0
    for i in range(1,n):
        g=l==i
        if s[i,4]<=250 or s[i,3]<=16:
            if (g&bz).mean()<.5*g.mean():f=np.where(g,o,f)
    if b in TXT:tz=np.zeros((h,w),np.uint8);cv2.fillPoly(tz,[np.array(TXT[b])-(x,y)],1);f=np.where(tz>0,np.maximum(f,o),f)
    for X,Y,a,e in ALT.get(b,[]):f[Y-y:Y-y+e,X-x:X-x+a]=o[Y-y:Y-y+e,X-x:X-x+a]
    alt[y:y+h,x:x+w]=f;np.save(f'neu/m_white-starchaser__{b}.npy',alt)
WEG={'derbi-2018':[[(963,396),(977,396),(977,407),(963,407)],[(1022,418),(1036,399),(1050,399),(1050,418)]],'aprilia-125sx':[[(470,341),(512,344),(512,360),(470,360)]],'aprilia-2007':[[(953,360),(963,360),(966,371),(1020,372),(1000,400),(962,411),(953,395)],[(966,332),(986,332),(986,340),(966,340)]],
 'aprilia-2018':[[(950,418),(966,416.5),(1010,421),(1012,460),(950,460)],[(930,412),(964,412),(964,426),(930,426)],[(1050,393),(1070,392),(1070,408),(1048,412)]],
 'derbi-2012':[[(980,417),(992,419),(1025,417),(1025,450),(975,450)],[(938,420),(965,417),(980,413),(986,413),(986,430),(938,430)]],
 'ktm-exc-2022':[[(890,278),(960,278),(960,297.5),(930,297.5),(890,300)],[(1025,360),(1055,358),(1055,372),(1025,372)]],
 'rieju-mrt-2018':[[(972,384),(1026,388),(1026,396),(972,396)]]}
DAZU={'ktm-exc-2022':[[(555,290),(602,290),(602,322),(555,316)]],'aprilia-2007':[[(960,300),(985,275),(1085,278),(1090,300)]],'aprilia-2018':[[(930,350),(1060,350),(1066,365),(930,365)]],'derbi-2012':[[(960,352),(1060,352),(1072,372),(960,372)]]}
TXT={'ktm-exc-2022':[(477,295),(592,317),(592,329),(540,322),(477,306)],'rieju-mrt-2018':[(495,381),(612,391),(612,402),(560,400),(495,391)],'derbi-2012':[(407,399),(515,420),(515,434),(470,428),(407,411)],'aprilia-2007':[(484,364),(625,375),(625,385),(560,385),(484,376)],'aprilia-2018':[(622,426),(732,426),(732,438),(622,436)],'derbi-2018':[(614,427),(712,427),(712,440),(614,437)],'beta-rr-2021':[(487,369),(585,385),(585,398),(487,382)],'rieju-mrt-2022':[(490,291),(562,310),(562,319),(490,302)],'sherco-sm-50':[(425,329),(534,350),(534,361),(425,342)]}
ALT={'derbi-2018':[(918,455,42,25)],'rieju-mrt-2018':[(975,412,50,30)]}
if __name__=='__main__':
    for b in WB:stern(b)
    from grid import panel,tile
    zeig([('white-starchaser',b,(330,230,820,200)) for b in WB],'neu/w1.jpg',2,1.2)
    L=[('rose-blum','aprilia-125sx',(760,300,400,110),'hell',110),('rose-blum','beta-rr-2021',(690,330,330,90),'hell',110),('rose-blum','rieju-mrt-2018',(740,295,330,90),'hell',110),('rose-blum','ktm-exc-2022',(560,250,300,100),'hell',110),('rose-blum','ktm-exc-2022',(780,270,310,100),'hell',110)]
    cv2.imwrite('neu/r1.jpg',tile([view(*a) for a in L]+[panel('blaze','ktm-exc-2022',(640,255,330,100),3)],2),[1,90])
