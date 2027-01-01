from rb import *
P={'ktm-exc-2022':[(478,288),(492,304),(512,320),(550,325),(580,332),(594,333),(657,345),(659,331),(668,325),(680,326),(760,326.5),(800,328),(830,332.5),(900,344),(940,350),(1000,360.5),(1030,365),(1062,362),(1080,345),(1078,333),(1060,320),(1000,316),(955,311),(900,309),(820,304),(738,298),(712,296),(650,285),(620,283),(612,279),(600,276),(533,270),(500,276)],
'rieju-mrt-2018':[(780,332),(808,314),(835,309),(862,312),(905,312),(960,318),(1010,327),(1030,329),(1072,338),(1070,352),(1058,366),(1014,355),(1022,348),(1036,346),(1038,343.5),(1008,344.5),(890,344),(850,340),(805,335)],
'aprilia-125sx':[(800,333),(845,311.5),(905,321.5),(960,318),(1000,312),(1040,308),(1090,309),(1125,318),(1131,327),(1122,342),(1066,377),(1010,376),(965,370),(955,352),(940,359),(900,358),(850,358),(818,351),(800,343)],
'beta-rr-2021':[(690,365),(712,352),(740,346),(770,350),(770,358),(757,361.5),(800,366),(860,374),(900,380),(925,378.5),(948,373),(1000,377),(1016,383),(1012,392),(985,416),(940,411),(900,405),(850,398),(800,391),(760,384),(715,374)]}
DROP={'ktm-exc-2022':[(590,300),(626,313),(678,320),(537,271),(1049,349)],'rieju-mrt-2018':[],'aprilia-125sx':[],'beta-rr-2021':[]}
R={'ktm-exc-2022':5.5,'rieju-mrt-2018':4,'aprilia-125sx':7.5,'beta-rr-2021':4.5}
MIN={'ktm-exc-2022':500,'rieju-mrt-2018':260,'aprilia-125sx':900,'beta-rr-2021':350}
KEEP={'ktm-exc-2022':[(510,334,90,45),(950,380,140,90)],'aprilia-125sx':[(915,365,80,25)],'rieju-mrt-2018':[],'beta-rr-2021':[]}
BOLT={'aprilia-125sx':(848.5,338.5,9.5)}
def mach(b):
    x,y,w,h=BX[b];_,L=lin(b,BX[b],**KW[b]);po=lambda q:np.round((np.array(q,float)-(x,y))*Q).astype(np.int32)
    Z=np.zeros(L.shape,np.uint8);cv2.fillPoly(Z,[po(P[b])],1);I=((~L)&(Z>0)).astype(np.uint8);I=cv2.morphologyEx(I,cv2.MORPH_OPEN,np.ones((4,4),np.uint8));I=cv2.morphologyEx(I,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))&Z
    n,l,s,_=cv2.connectedComponentsWithStats(I,connectivity=4)
    dr=set()
    for p,q in DROP[b]:
        X,Y=int((p-x)*Q),int((q-y)*Q);dr|=set(np.unique(l[max(0,Y-6):Y+7,max(0,X-6):X+7]))
    F=np.zeros_like(I)
    for i in range(1,n):
        if s[i,4]<MIN[b] or i in dr:continue
        g=(l==i).astype(np.uint8);C,H=cv2.findContours(g,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
        for c,hh in zip(C,H[0]):
            if hh[3]<0:cv2.fillPoly(F,[cv2.approxPolyDP(c,4,True)],1)
        for c,hh in zip(C,H[0]):
            if hh[3]>=0 and cv2.contourArea(c)>120:cv2.fillPoly(F,[cv2.approxPolyDP(c,4,True)],0)
    r=int(R[b]*Q);D=cv2.dilate(F,cv2.getStructuringElement(2,(2*r+1,)*2))
    Ln=cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31)))
    M=D&(1-F)&cv2.dilate(Ln,np.ones((5,5),np.uint8))
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)))
    if b in BOLT:bx,by,br=BOLT[b];cv2.circle(M,(int((bx-x)*Q),int((by-y)*Q)),int(br*Q),0,-1)
    n,l,s,_=cv2.connectedComponentsWithStats(M)
    for i in range(1,n):
        if s[i,4]<500:M[l==i]=0
    g=cv2.GaussianBlur(M.astype(np.float32),(0,0),3);g=cv2.resize(np.clip((g-.5)*2.2+.5,0,1),(w,h),interpolation=cv2.INTER_AREA);g=(g*255).round()
    alt=np.load(f'chk/m_rose-blum__{b}.npy').copy();a=alt[y:y+h,x:x+w]
    zo=cv2.resize(cv2.dilate(Z,np.ones((9*Q*2+1,)*2,np.uint8)),(w,h),interpolation=cv2.INTER_NEAREST)>0
    f=np.where(zo,g,a)
    for kx,ky,kw,kh in KEEP[b]:
        Y0,X0=max(0,ky-y),max(0,kx-x);Y1,X1=min(h,ky-y+kh),min(w,kx-x+kw)
        if Y1>Y0:f[Y0:Y1,X0:X1]=np.maximum(f[Y0:Y1,X0:X1],a[Y0:Y1,X0:X1])
    alt[y:y+h,x:x+w]=f;np.save(f'neu/m_rose-blum__{b}.npy',alt)
if __name__=='__main__':
    for b in BX:mach(b)
