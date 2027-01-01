import json,numpy as np
from collections import Counter
from PIL import Image,ImageDraw,ImageFont
P='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';F=ImageFont.truetype(P,19);G=ImageFont.truetype(P,34);R=ImageFont.truetype(P.replace('-Bold',''),17)
co=json.load(open('combos.json'));ws=[c[1] for c in co if c[0]=='white-starchaser'];print(len(co),len(ws),ws)
BN={'aprilia-125sx':'Aprilia 125 SX','aprilia-2007':'Aprilia 2007','aprilia-2018':'Aprilia 2018','beta-rr-2021':'Beta RR 2021','derbi-2012':'Derbi 2012','derbi-2018':'Derbi 2018','gilera-2012':'Gilera 2012','gilera-2018':'Gilera 2018','ktm-exc-2022':'KTM EXC 2022','rieju-mrt-2018':'Rieju MRT 2018','rieju-mrt-2022':'Rieju MRT 2022','sherco-sm-50':'Sherco SM 50'}
A='''buddy|aprilia-125sx|v|S zugelaufen, I zerrissen, Flecken am W
buddy|aprilia-2018|v|erstes A halb, Mitte löchrig
buddy|beta-rr-2021|v|B, E und T zerstückelt
buddy|derbi-2012|v|D nur halb gefüllt
buddy|derbi-2018|v|D, E und R unvollständig
buddy|gilera-2018|v|G, I und L unvollständig
buddy|rieju-mrt-2018|v|J und U am Ende kaputt
castles|aprilia-125sx|v|S und I zerrissen, Flecken am W
castles|ktm-exc-2022|v|C am Ende zerrissen
castles|rieju-mrt-2022|v|Folie läuft über das W hinaus
dark-blum|aprilia-125sx|v|S ausgefranst, I zerrissen
dark-blum|ktm-exc-2022|v|S und I von einer Linie zerrissen
dark-blum|aprilia-2018|h|50 zugelaufen
dark-blum|rieju-mrt-2018|h|50 zugelaufen, Rand wolkig
influ-black|aprilia-125sx|v|S und I zerrissen, Flecken am W
influ-black|beta-rr-2021|v|BETA verschmiert
influ-black|derbi-2012|v|D und E unvollständig
festus|ktm-exc-2022|v|Folie bricht gerade ab, Rest bleibt rot
festus|rieju-mrt-2022|v|Schlange bekommt teilweise Folie
festus|aprilia-125sx|v|Schlange bekommt teilweise Folie
rose-blum|ktm-exc-2022|v|Buchstaben gefüllt statt Rand, löchrig
rose-blum|beta-rr-2021|v|Rand zerstückelt
rose-blum|rieju-mrt-2018|v|Rand zerstückelt
lava-stripe|rieju-mrt-2022|h|BRIDGESTONE doppelt
blaze|ktm-exc-2022|v|Logo nur zum Teil mit Folie
skandi|aprilia-125sx|v|Hintergrund mit Folie, Schrift unlesbar
skandi|aprilia-2007|v|Hintergrund mit Folie, Ende unlesbar
skandi|aprilia-2018|v|Ende der Schrift zugelaufen
skandi|derbi-2012|v|Ende der Schrift zugelaufen'''.splitlines()
A=[l.split('|') for l in A]+[['white-starchaser',b,'v','Hintergrund mit Folie, Schrift kaum lesbar'] for b in ws]
B=[l.split('|') for l in '''buddy|gilera-2012|v|G nicht ganz gefüllt
castles|beta-rr-2021|v|I am Ende ausgefranst
dark-blum|aprilia-2007|v|etwas über den Rand
dark-blum|rieju-mrt-2022|h|50 ausgefranst
dark-blum|sherco-sm-50|h|50 ausgefranst
influ-black|gilera-2012|v|G nicht ganz gefüllt
lucy-black|aprilia-125sx|v|I am Ende ausgefranst
loud-pipes|rieju-mrt-2022|v|Folie links vom W zu viel
rose-blum|aprilia-125sx|v|Rand ungleichmäßig
skandi|ktm-exc-2022|v|Hintergrund teils mit Folie
skandi|beta-rr-2021|v|Hintergrund teils mit Folie
scraper|derbi-2012|v|rote Reste an den Buchstaben'''.splitlines()]
print(len(A),len(B),Counter(a[1] for a in A))
def pages(L,t,n0):
    out=[]
    for k in range(0,len(L),10):
        o=Image.new('RGB',(2000,80+5*385),'white');D=ImageDraw.Draw(o);D.text((20,20),t,fill='black',font=G)
        for i,(d,b,z,txt) in enumerate(L[k:k+10]):
            m=np.load(f'chk/m_{d}__{b}.npy').astype(float);w,h=390,238
            if z=='v':m[:,:640]=0;m[:,1230:]=0
            else:m[:,660:]=0
            m[:280]=0;m[560:]=0
            s=np.pad(m.cumsum(0).cumsum(1),((1,0),(1,0)));T=s[h:,w:]-s[:-h,w:]-s[h:,:-w]+s[:-h,:-w]
            y,x=np.unravel_index(T.argmax(),T.shape);ys,xs=np.where(m[y:y+h,x:x+w]>120)
            x=int(np.clip(x+(xs.min()+xs.max())//2-w//2,0,1600-w));y=int(np.clip(y+(ys.min()+ys.max())//2-h//2,0,m.shape[0]-h))
            X,Y=i%2*1000+10,80+i//2*385
            D.text((X,Y),f'{n0+k+i}. {d.replace("-"," ").title()} – {BN[b]}',fill='#b00000',font=F);D.text((X,Y+25),txt,fill='black',font=R)
            for j,p in enumerate((f'chk/b_{d}__{b}.webp',f'chk/h_{d}__{b}.png')):o.paste(Image.open(p).convert('RGB').crop((x,y,x+w,y+h)).resize((488,298),3),(X+j*492,Y+52))
        out.append(o)
    return out
a=pages(A,'Deutliche Fehler (links normal, rechts Full Holo)',1);b=pages(B,'Kleine Fehler (links normal, rechts Full Holo)',len(A)+1);p=a+b
p[0].save('out/Folienvorschau-Fehlerliste.pdf',save_all=True,append_images=p[1:],resolution=170,quality=88)
for i,q in enumerate(p):q.save(f'chk/L{i+1}.jpg',quality=85)
print(len(p))
