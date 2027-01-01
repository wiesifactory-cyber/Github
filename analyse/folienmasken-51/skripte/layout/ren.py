import json,sys,os,subprocess,numpy as np
from PIL import Image
from multiprocessing import Pool
from chk import MA,B
Image.MAX_IMAGE_PIXELS=None
L=[r for r in json.load(open('ly/l.json')) if r['f']=='rot' and r['i']==1]
U=Image.open('ly/wf-folie-umriss.webp').convert('RGBA')
def mask(d,b,src=None):
    i=MA.index(d);n=B.index(b);x,y=n%4*1200,n//4*600
    return np.array(Image.open(src or f'ly/wf-folie-layout-{i//3+1}-v3.webp').convert('RGB').crop((x,y,x+1200,y+600)))[...,i%3]
def bild(r):
    f=f"ly/o/b_{r['d']}__{r['b']}.png"
    if not os.path.exists(f):
        im=Image.open('ly/f/'+os.path.basename(r['u'])).convert('RGB');w,h=im.width/r['c'],im.height/r['r'];x,y=r['n']%r['c']*w,r['n']//r['c']*h
        im.crop((round(x),round(y),round(x+w),round(y+h))).resize((1200,600),Image.BILINEAR).save(f,compress_level=1)
    return np.array(Image.open(f).convert('RGBA'))
def ren(r,t=None,out='h',druck='Full Holo'):
    d,b=r['d'],r['b'];t=mask(d,b) if t is None else t;hell=t>127;g=np.minimum(255,np.where(hell,255-t.astype(int),t)*2.125).astype(np.uint8)
    pre=f'/dev/shm/l_{d}_{b}_';n=B.index(b);bild(r).tofile(pre+'b');np.stack([g,g,np.where(hell,0,g).astype(np.uint8),np.full_like(g,255)],-1).tofile(pre+'g')
    np.array(U.crop((n%4*1200,n//4*600,n%4*1200+1200,n//4*600+600))).tofile(pre+'u')
    subprocess.check_call(['node','ly/fl.js',pre,'gold' if d=='sklair' else 'dunkel','1' if d in('buddy-v2','cenfox') else '0',druck])
    Image.fromarray(np.fromfile(pre+'o',np.uint8).reshape(600,1200,4)[...,:3]).save(f'ly/o/{out}_{d}__{b}.png',compress_level=1)
    for x in 'bguo':os.remove(pre+x)
if __name__=='__main__':
    q=[r for r in L if r['d'] in sys.argv[1:]] if len(sys.argv)>1 else L
    q=[r for r in q if not os.path.exists(f"ly/o/h_{r['d']}__{r['b']}.png")]
    with Pool(4) as p:p.map(ren,q,chunksize=2)
    print(len(q))
