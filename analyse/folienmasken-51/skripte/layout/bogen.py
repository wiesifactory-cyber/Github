import os,sys,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from chk import MA,B
Image.MAX_IMAGE_PIXELS=None;J={};VV={1:'v5',5:'v4',7:'v4',9:'v4',10:'v5'}
for f in sorted(os.listdir('ly/n')):
    d,b=f[:-4].split('__');i=MA.index(d);J.setdefault(i//3+1,[]).append((i%3,B.index(b),np.load('ly/n/'+f)))
def bau(s):
    a=np.array(Image.open(f'ly/wf-folie-layout-{s}-v3.webp').convert('RGB'));o=a.copy();T=lambda z,c,n:z[n//4*600:n//4*600+600,n%4*1200:n%4*1200+1200,c]
    for c,n,t in J[s]:T(a,c,n)[:]=t
    p=f'v12/wf-folie-layout-{s}-{VV[s]}.webp';Image.fromarray(a).save(p,lossless=True,quality=90,method=4);r=np.array(Image.open(p).convert('RGB'));assert (r==a).all()
    ch={(c,n) for c in range(3) for n in range(12) if (T(r,c,n)!=T(o,c,n)).any()};assert ch=={(c,n) for c,n,_ in J[s]},(s,ch);return s,len(ch),os.path.getsize(p)//1024,os.path.getsize(f'ly/wf-folie-layout-{s}-v3.webp')//1024
with ThreadPoolExecutor(3) as p:print(*p.map(bau,sorted(J)),sep='\n')
