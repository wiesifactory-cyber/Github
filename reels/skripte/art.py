import numpy as np,math,pickle,subprocess,random
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
rnd=random.Random(4); shapes=[]  # dict(part,layer,polys,fill,opacity,draw)
def add(part,polys,fill,op=1,draw=True,layer='base',stroke=None): shapes.append(dict(part=part,polys=[np.asarray(p,float) for p in polys],fill=fill,op=op,draw=draw,layer=layer,stroke=stroke))
def spline(P,n=60):
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    from scipy.interpolate import PchipInterpolator as I
    u=np.linspace(0,t[-1],n); return np.c_[I(t,P[:,0])(u),I(t,P[:,1])(u)]
def normals(C): d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]; return np.c_[-d[:,1],d[:,0]]
def ribbon(C,a,b,o0,o1,w,tip=.18):
    n=len(C); i0,i1=int(a*(n-1)),int(b*(n-1)); c=C[i0:i1+1]; N=normals(C)[i0:i1+1]; u=np.linspace(0,1,len(c))
    off=o0+(o1-o0)*u; ww=w*np.clip(np.minimum(u/tip,(1-u)/tip),0,1)**.8
    return np.vstack([c+N*(off-ww/2)[:,None],(c+N*(off+ww/2)[:,None])[::-1]])
def palm(x,y,h,lean=.15,s=1,flip=1):
    """foot x,y ; height h"""
    top=np.array([x+lean*h*flip,y-h]); mid=np.array([x+lean*h*.15*flip,y-h*.5])
    c=spline([(x,y),mid,top],16); N=normals(c); w=np.linspace(h*.042,h*.018,16)[:,None]
    P=[np.vstack([c+N*w,(c-N*w)[::-1]])]
    L=h*.46*s
    for ang,l,droop in((-172,1,.55),(-148,1.02,.42),(-118,.85,.3),(-88,.72,.25),(-60,.86,.3),(-32,1.02,.42),(-8,1,.55),(18,.72,.5),(162,.72,.5)):
        a=math.radians(ang); e=top+L*l*np.array([math.cos(a),math.sin(a)])+[0,L*droop]
        m=top+L*l*.55*np.array([math.cos(a),math.sin(a)])+[0,-L*.06]
        q=spline([top,m,e],15) if np.hypot(*(m-top))>1 else None; n=normals(q); k=np.linspace(0,1,15)
        ww=L*.115*np.sin(np.pi*np.clip(k*.9+.08,0,1))
        up=q-n*(ww*.35)[:,None]; dn=q+n*(ww*np.where(np.arange(15)%2,1.25,.35))[:,None]
        if n[7,1]<0: up,dn=q+n*(ww*.35)[:,None],q-n*(ww*np.where(np.arange(15)%2,1.25,.35))[:,None]
        P.append(np.vstack([up,dn[::-1]]))
    return P
def glyphs(txt,font,size,x,y,rot=0,skew=0,track=0):
    f=TTFont(font); gs=f.getGlyphSet(); cm=f.getBestCmap(); S=size/f['head'].unitsPerEm; cx=0; out=[]; r=math.radians(rot)
    for ch in txt:
        g=cm[ord(ch)]; pen=DecomposingRecordingPen(gs); gs[g].draw(pen); cur=None; c=[]
        for op,a in pen.value:
            if op=='moveTo': c=[a[0]]
            elif op=='lineTo': c.append(a[0])
            elif op=='qCurveTo':
                pts=list(a); p0=c[-1]
                for i in range(len(pts)-1):
                    q=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                    for t in np.linspace(.17,1,6): c.append(tuple((1-t)**2*np.array(p0)+2*t*(1-t)*np.array(q)+t*t*np.array(e)))
                    p0=e
            elif op=='curveTo':
                p0,p1,p2,p3=map(np.array,(c[-1],)+tuple(a))
                for t in np.linspace(.1,1,10): c.append(tuple((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3))
            elif op in('closePath','endPath') and len(c)>2:
                p=np.array(c,float)*S; p[:,0]+=cx; p[:,1]*=-1; p[:,0]-=p[:,1]*skew
                out.append(np.c_[x+p[:,0]*math.cos(r)-p[:,1]*math.sin(r),y+p[:,0]*math.sin(r)+p[:,1]*math.cos(r)])
        cx+=gs[g].width*S+track
    return out,cx
def width(t,f,s,tr=0): return glyphs(t,f,s,0,0,track=tr)[1]
DK='#150a2e'; CY='#21e6e0'; WH='#fff7ee'; PK='#ff2f86'
def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
add('rear',[rect(225,150,700,470)],'url(#gb)',draw=False); add('tank',[rect(700,150,1062,470)],'url(#gb)',draw=False)
add('tank',[[(1060,290),(1110,330),(1110,470),(1060,470)]],'url(#gb)',draw=False)
# ---- body
C=spline([(225,178),(330,203),(430,235),(540,283),(660,312),(780,309),(880,300),(980,312),(1110,368)],160)
# sun (rear panel)
def sun(part,cx,cy,r,fill='url(#sun)',n=6):
    th=np.linspace(0,2*np.pi,90); polys=[]
    top=cy-r; ys=[top]+[cy-r*.05+r*1.05*(i/n)**.85 for i in range(n)]
    for i in range(n):
        a=ys[i] if i==0 else ys[i]+r*.035*(i+.6); b=ys[i+1]
        b=min(b,cy+r)
        if a>=b: continue
        yy=np.linspace(a,b,16); dx=np.sqrt(np.maximum(r*r-(yy-cy)**2,0)); polys.append(np.vstack([np.c_[cx-dx,yy],np.c_[cx+dx,yy][::-1]]))
    add(part,polys,fill)
sun('rear',575,318,92)
# sea / base
add('rear',[[(470,372),(560,366),(640,374),(720,366),(720,470),(470,470)]],DK,.92)
for i,(y,a,b) in enumerate([(385,560,664),(396,588,660),(408,604,668),(420,628,676)]): add('rear',[[(a,y),(b-8,y-2),(b,y+1.5),(a+14,y+3.5)]],PK if i%2 else '#ffb13b',.9)
# ribbons tail->shroud
add('rear',[ribbon(C,0,.40,-9,-46,17,.3)],DK); add('rear',[ribbon(C,.02,.36,4,-27,6,.3)],CY)
add('rear',[ribbon(C,.0,.30,12,-6,5,.3)],WH); add('rear',[ribbon(C,.06,.33,20,6,9,.3)],DK)
add('tank',[ribbon(C,.50,1,14,22,20,.25)],DK); add('tank',[ribbon(C,.47,.97,2,4,5,.2)],CY)
add('tank',[ribbon(C,.53,.80,-9,-22,7,.3)],WH); add('tank',[ribbon(C,.60,.95,-24,-45,14,.3)],DK)
sun('tank',1010,300,62,'url(#sun2)',5)
# palms
add('rear',palm(508,352,112,.10,1.0,-1),DK); add('rear',palm(668,420,140,.07,.95,1),DK)
add('rear',palm(452,290,54,.1,1,-1),DK)
for x,h in((735,36),(760,48),(790,38)): add('tank',palm(x,334,h,.1,1,1 if x>750 else -1),DK)
add('tank',palm(968,452,118,.16,.8,1),DK)
# birds
for x,y,s in((520,262,9),(540,270,6),(890,318,7),(905,312,5)):
    add('rear' if x<700 else 'tank',[spline([(x-s,y-s*.3),(x-s*.45,y-s*.55),(x,y)],8).tolist()+spline([(x,y),(x+s*.45,y-s*.55),(x+s,y-s*.3)],8).tolist()+[(x+s*.45,y-s*.28),(x,y+s*.22),(x-s*.45,y-s*.28)]],DK)
# number 27 rear
BF='bc900.ttf'
def outlined(part,txt,font,size,x,y,rot,skew,sw,fill,track=0,layer='base',out=DK):
    g,_=glyphs(txt,font,size,x,y,rot,skew,track); add(part,g,fill,stroke=(out,sw),layer=layer)
outlined('rear','27',BF,122,536,366,7,.2,13,'url(#num)',2)
# wordmark radiator + tank
outlined('tank','WF',BF,32,951,412,4,.25,5,WH)
# ---- mask
add('mask',[[(975,90),(1120,90),(1120,250),(1060,300),(1000,250)]],'url(#gm)',draw=False)
sun('mask',1046,150,46,'url(#sun)',5)
add('mask',[[(1005,172),(1120,160),(1120,190),(1085,275),(1075,262),(1022,205)]],DK,.95); add('mask',[[(1012,178),(1050,174),(1082,262),(1077,266)]],CY)
add('mask',palm(1092,182,62,.12,1,-1),DK)
outlined('mask','27',BF,62,1008,168,-3,.12,8,'url(#num)',1)
# ---- fender
add('fender',[[(1092,240),(1380,240),(1380,410),(1118,385),(1079,323),(1054,298),(1072,274)]],'url(#gf)',draw=False)
F_=spline([(1062,285),(1130,290),(1200,300),(1265,330),(1365,385)],100)
add('fender',[ribbon(F_,.0,.85,24,30,20,.25)],DK); add('fender',[ribbon(F_,.02,.9,10,10,5,.2)],CY); add('fender',[ribbon(F_,.45,1,-3,-4,9,.3)],WH)
add('fender',[ribbon(F_,.0,.5,-14,-20,8,.3)],DK)
for x,y,h in((1216,338,36),(1243,350,46),(1274,366,38)): add('fender',palm(x,y,h,.12,1,1),DK)
outlined('fender','WIESI FACTORY',BF,21,1108,302,5,.25,4,WH,.8)
# ---- fork
add('fork',[[(1070,420),(1210,420),(1210,670),(1070,670)]],'url(#gk)',draw=False)
add('fork',[[(1092,455),(1106,452),(1172,655),(1150,655)]],DK); add('fork',[[(1110,452),(1115,452),(1182,655),(1176,655)]],CY)
add('fork',palm(1158,600,74,.05,.8,1),DK); add('fork',[[(1120,600),(1200,588),(1200,604),(1124,618)]],'#ffb13b'); add('fork',[[(1128,624),(1200,611),(1200,620),(1130,634)]],PK)
outlined('fork','27',BF,44,1108,540,10,.1,6,'url(#num)')
# ---- swingarm
add('swing',[[(370,500),(680,500),(680,620),(370,620)]],'url(#gs)',draw=False)
S_=spline([(385,606),(480,580),(580,552),(665,536)],60)
add('swing',[ribbon(S_,0,.95,14,19,10,.2)],DK); add('swing',[ribbon(S_,.05,1,-16,-16,4,.2)],CY)
outlined('swing','WIESI FACTORY',BF,31,438,596,-15,.25,5,WH,1.5)
# ---- name (customer change)
outlined('name','Luca','fonts/Yellowtail.ttf',72,928,354,7,0,10,WH,0,'name','#150a2e')
# ---- halftone
dots=[]
for i in range(70):
    for j in range(26):
        x=250+i*7+(j%2)*3.5; y=170+j*7; k=max(0,1-(x-250)/260)
        if k>.05: dots.append((x,y,2.9*k))
for i in range(24):
    for j in range(22): 
        x=1100-i*7-(j%2)*3.5; y=300+j*7; k=max(0,1-(1100-x)/120)
        if k>.05: dots.append((x,y,2.6*k))
def d(polys): return ''.join('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in p)+'Z' for p in polys)
G=lambda i,a,b,*s: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in s)+'</linearGradient>'
defs=(G('gb',(240,170),(1100,350),(0,'#2a0f63'),(.2,'#6a1aa8'),(.42,'#e0267f'),(.62,'#ff5d3a'),(.82,'#ff8a2e'),(1,'#d9226f'))+G('gf',(1070,280),(1350,390),(0,'#ff6a33'),(.45,'#e0267f'),(1,'#5b17a0'))
+G('gm',(1040,100),(1075,280),(0,'#5b17a0'),(.45,'#e0267f'),(1,'#ff7a2e'))+G('gk',(1120,450),(1160,650),(0,'#ff8a2e'),(.5,'#e0267f'),(1,'#4a1390'))+G('gs',(390,600),(660,530),(0,'#4a1390'),(.5,'#e0267f'),(1,'#ff7a2e'))
+G('sun',(0,90),(0,390),(0,'#fff07a'),(.5,'#ffd23f'),(1,'#ff7a2e')).replace('id="sun"','id="sunx"')
+'<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff38a"/><stop offset=".5" stop-color="#ffc13b"/><stop offset="1" stop-color="#ff5d5d"/></linearGradient>'
+'<linearGradient id="sun2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff38a"/><stop offset="1" stop-color="#ff9a3b"/></linearGradient>'
+'<linearGradient id="num" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#fff7ee"/><stop offset="1" stop-color="#ffe3c2"/></linearGradient>')
def svg(name):
    b=''; 
    for s in shapes:
        if s['layer']=='name' and not name: continue
        st=f' stroke="{s["stroke"][0]}" stroke-width="{s["stroke"][1]}" stroke-linejoin="round" paint-order="stroke"' if s['stroke'] else ''
        b+=f'<path d="{d(s["polys"])}" fill="{s["fill"]}" fill-rule="nonzero" opacity="{s["op"]}"{st}/>'
        if s is shapes[2]: b+='<g fill="#150a2e" opacity=".55">'+''.join(f'<circle cx="{x}" cy="{y}" r="{r:.2f}"/>' for x,y,r in dots)+'</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1193" viewBox="0 0 1600 1193"><defs>{defs}</defs>{b}</svg>'
for n in(0,1): open(f'art{n}.html','w').write('<body style="margin:0;background:#000">'+svg(n))
pickle.dump(shapes,open('shapes.pkl','wb')); print(len(shapes))
