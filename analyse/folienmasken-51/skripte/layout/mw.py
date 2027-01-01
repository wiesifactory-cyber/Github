import json,os,numpy as np,cv2
from PIL import Image
L=json.load(open('ly/l.json'))
def kach(d,b):
    r=next(r for r in L if r['d']==d and r['b']==b and r['i']==1 and r['f']=='rot');im=np.array(Image.open('ly/f/'+os.path.basename(r['u'])).convert('RGB')).astype(np.float32)
    w,h=im.shape[1]//r['c'],im.shape[0]//r['r'];return [im[y*h:y*h+h,x*w:x*w+w] for y in range(r['r']) for x in range(r['c'])]
def ink(d,b):
    "Farbanteil 0..1, gemittelt ueber alle Farben"
    O=[]
    for t in kach(d,b):
        if t.std()<3 or t.max()<20:continue
        bg=np.abs(t-t[4,4]).max(2)>25;v=t.max(2)
        q=np.percentile(v[bg],97);O.append(np.clip(v/max(q,60),0,1))
    M=np.median(O,0)*.5+np.mean(O,0)*.5;return len(O),M
if __name__=='__main__':
    P=[]
    K=kach('blaze','sherco-sm-50');cv2.imwrite('ly/MW0.jpg',np.vstack([np.hstack([t[60:160,180:480,::-1] for t in K[i:i+4]]) for i in range(0,20,4)]),[1,92])
    for b,x,y in(('sherco-sm-50',250,70),('aprilia-2018',290,190),('beta-rr-2021',300,120),('derbi-2012',190,140)):
        n,M=ink('blaze',b);print(b,n);c=cv2.resize(M[y:y+130,x:x+260],None,fx=4,fy=4,interpolation=2);P.append(np.uint8(np.clip(c,0,1)**.7*255))
    cv2.imwrite('ly/MW1.jpg',np.vstack([np.hstack(P[:2]),np.hstack(P[2:])]),[1,92])
