import numpy as np,cv2
BX={('aprilia-125sx',0):(515,225,605,285),('aprilia-125sx',1):(685,225,775,290),('aprilia-2007',0):(490,90,645,225),('aprilia-2007',1):(110,328,262,465),('aprilia-2018',0):(300,212,460,370),('aprilia-2018',1):(600,212,745,335),
('beta-rr-2021',0):(298,145,525,250),('beta-rr-2021',1):(662,145,890,250),('derbi-2012',0):(200,138,345,270),('derbi-2012',1):(355,138,490,270),('derbi-2018',0):(570,105,775,228),('derbi-2018',1):(545,240,765,362),
('ktm-exc-2022',0):(140,135,300,240),('ktm-exc-2022',1):(885,130,1025,240),('ktm-exc-2022',2):(330,110,575,215),('ktm-exc-2022',3):(620,110,870,215),('rieju-mrt-2018',0):(325,150,525,228),('rieju-mrt-2018',1):(662,150,860,228),('rieju-mrt-2022',0):(300,172,550,258),('rieju-mrt-2022',1):(648,172,890,260),('sherco-sm-50',0):(298,98,530,170),('sherco-sm-50',1):(662,98,893,170)}
for i in(0,1):BX['gilera-2012',i]=BX['derbi-2012',i];BX['gilera-2018',i]=BX['derbi-2018',i]
if __name__=='__main__':
    P=[]
    for (b,i),(x0,y0,x1,y1) in BX.items():
        S=900/(x1-x0);m=np.load(f'ly/ink_{b}.npy').astype(np.float32)[y0:y1,x0:x1];q=cv2.cvtColor(np.uint8(np.clip(cv2.resize(m,None,fx=S,fy=S,interpolation=2),0,1)**.6*255),8)
        for g in range(-(-x0//10)*10,x1,10):X=int((g-x0)*S);cv2.line(q,(X,0),(X,len(q)),(0,170,170) if g%50==0 else (90,90,0),1);g%20==0 and cv2.putText(q,str(g),(X+1,10),0,.33,(0,0,255),1)
        for g in range(-(-y0//10)*10,y1,10):Y=int((g-y0)*S);cv2.line(q,(0,Y),(900,Y),(0,170,170) if g%50==0 else (90,90,0),1);cv2.putText(q,str(g),(1,Y-2),0,.33,(0,0,255),1)
        cv2.putText(q,f'{b} {i}',(560,len(q)-8),0,.6,(0,0,255),2);P.append((b,q))
    W=[('aprilia',),('beta','sherco'),('derbi',),('gilera',),('ktm',),('rieju',)]
    for n,w in enumerate(W):
        I=[q for b,q in P if b.startswith(w)];h=max(map(len,I));I=[np.pad(z,((0,h-len(z)),(0,0),(0,0)),constant_values=255) for z in I];cv2.imwrite(f'ly/Z{n}.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),[1,88])
