"""trace_epr_dye.py 0.1 - E-77 DS-14 Ektachrome 64 Professional spectral dye density (normalized, visual neutral 1.0, D5000)."""
import numpy as np, sys
from PIL import Image, ImageDraw
src='/home/claude/ekta_src/e77/x/E-77_38.jpg'
a=255-np.asarray(Image.open(src).convert('L')).astype(float)
K=-0.0114
def to_data(x,y):
    xc=x-K*(y-1105.); return 400+(xc-764.)*20/19.07, 1-(y-832.97)/278.06
mask=np.ones_like(a,bool)
MASKS=eval(sys.argv[1]) if len(sys.argv)>1 else []
for (x0,y0,x1,y1) in [(766,776,1050,794)]+MASKS: mask[y0:y1,x0:x1]=False
A=a*mask
def peaks(prof,off,thr=85):
    p=np.convolve(prof,[0.25,0.5,0.25],'same'); out=[]
    for i in range(1,len(p)-1):
        if p[i]>thr and p[i]>=p[i-1] and p[i]>p[i+1]:
            w=prof[i-1:i+2]; out.append(off+i-1+(w*np.arange(3)).sum()/w.sum())
    return out
def track(order,fn,seeds,win=10,tol=2.0):
    tr={k:[(order[0],s,False)] for k,s in seeds.items()}; miss={k:0 for k in seeds}
    for t in order[1:]:
        c=fn(t); pred={}
        for k in tr:
            if miss[k]>8: continue
            pts=[p for p in tr[k] if not p[2]][-win:] or tr[k][-1:]
            if len(pts)>=4:
                q=np.polyfit([p[0] for p in pts],[p[1] for p in pts],2 if len(pts)>=6 else 1); slope=abs(np.polyval(np.polyder(q),t))
                pred[k]=(np.polyval(q,t),tol+0.6*slope)
            else: pred[k]=(pts[-1][1],tol+2)
        pick={k:(min(c,key=lambda z:abs(z-pred[k][0])) if c else None) for k in pred}
        for k in pred:
            v=pick[k]
            if v is not None and abs(v-pred[k][0])<pred[k][1]:
                shared=sum(1 for j in pick if pick[j]==v)>1
                tr[k].append((t,v,shared)); miss[k]=0
            else: miss[k]+=1
    return {k:[(p[0],p[1]) for p in v] for k,v in tr.items()}
col=lambda x: peaks(A[795:1110,x],795)
X0=int(sys.argv[2]) if len(sys.argv)>2 else 800
s=sorted(col(X0)); print('seed col',X0,np.round(s,1))
names=sys.argv[3].split(',') if len(sys.argv)>3 else ['N','Y','M','C']
seeds=dict(zip(names,s))
L=track(list(range(X0,765,-1)),col,seeds); R=track(list(range(X0,1050)),col,seeds)
out={}
im=Image.open(src).convert('RGB'); dr=ImageDraw.Draw(im); cc={'N':(0,0,0),'Y':(230,170,0),'M':(220,0,180),'C':(0,170,230)}
for k in names:
    P=np.array(sorted(set(L[k]+R[k]))); w,d=to_data(P[:,0],P[:,1]); out[k]=(w,d,P)
    for x,y in P: dr.point((x,y),fill=cc[k])
    print(k,len(P),'nm %.1f-%.1f'%(w.min(),w.max()),'peak %.1f @ %.1f'%(d.max(),w[np.argmax(d)]))
np.save('epr_dye_trace.npy',out,allow_pickle=True)
im.crop((755,765,1060,1120)).resize((915,1065),Image.NEAREST).save('/tmp/epr_dye_overlay.png')
