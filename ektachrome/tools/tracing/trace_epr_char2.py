"""trace_epr_char2.py 0.2 - E-77 DS-14 (Ektachrome 64 Professional, EPR) characteristic curves from the raster scan.
Shallow ends traced by columns, steep middle by rows; each line followed by local maxima with prediction."""
import numpy as np
from PIL import Image, ImageDraw
src='/home/claude/ekta_src/e77/x/E-77_38.jpg'
a=255-np.asarray(Image.open(src).convert('L')).astype(float)
K=-0.0122
tk_y=np.array([242.95,310.,332.21,377.,399.,421.15,443.67,465.79,488.,510.08,532.12]); tk_d=np.array([3.2,2.6,2.4,2.0,1.8,1.6,1.4,1.2,1.0,0.8,0.6])
pD=np.polyfit(tk_y,tk_d,1)
def hslope(y): return 0.0055+(0.0003-0.0055)*(y-218)/(598-218)
def to_data(x,y):
    yc=y-hslope(y)*(x-512.); xc=x-K*(y-592.)
    return -2.0+(xc-248.)/111.25, np.polyval(pD,yc)
mask=np.ones_like(a,bool)
for (x0,y0,x1,y1) in [(315,240,505,300),(500,225,516,240),(205,228,220,272),(205,570,240,590),(339,438,347,448),(368,440,377,449)]:
    mask[y0:y1,x0:x1]=False
A=a*mask
def peaks(prof,off,thr=90):
    p=np.convolve(prof,[0.25,0.5,0.25],'same'); out=[]
    for i in range(1,len(p)-1):
        if p[i]>thr and p[i]>=p[i-1] and p[i]>p[i+1]:
            w=prof[i-1:i+2]; out.append(off+i-1+(w*np.arange(3)).sum()/w.sum())
    return out
def track(order, cands_fn, start_pos, seeds):
    tr={k:[(order[0],s)] for k,s in seeds.items()}; miss={k:0 for k in seeds}
    for t in order[1:]:
        c=cands_fn(t)
        for k in tr:
            if miss[k]>3: continue
            pts=tr[k][-5:]
            pred=np.polyval(np.polyfit([q[0] for q in pts],[q[1] for q in pts],1),t) if len(pts)>=3 else pts[-1][1]
            if c:
                v=min(c,key=lambda z:abs(z-pred))
                if abs(v-pred)<2.5: tr[k].append((t,v)); miss[k]=0; continue
            miss[k]+=1
            if miss[k]>3: tr[k].append((t,None))   # lost: stop following this line
    return {k:[p for p in v[:next((i for i,p in enumerate(v) if p[1] is None),len(v))]] for k,v in tr.items()}
# 1) columns, left end (x 226..282), seeds sorted by y: B top
cl=lambda x: peaks(A[225:310,x],225)
s=sorted(cl(226)); colL=track(list(range(226,283)),cl,None,{'B':s[0],'G':s[1],'R':s[2]})
# 2) rows, middle: seed at y=450 left->right B,G,R ; track up to 292 and down to 578
rw=lambda y: peaks(A[y,240:505],240)
s=sorted(rw(450)); print('row450 peaks',np.round(s,2))
up=track(list(range(450,291,-1)),rw,None,{'B':s[0],'G':s[1],'R':s[2]})
dn=track(list(range(450,579)),rw,None,{'B':s[0],'G':s[1],'R':s[2]})
# 3) columns, right end (x 455..508): seed where three separate peaks; R top (smallest y)
cr=lambda x: peaks(A[540:597,x],540)
for x0 in range(455,470):
    if len(cr(x0))>=3: break
s=sorted(cr(x0)); print('right seed x',x0,np.round(s,2))
colR=track(list(range(x0,509)),cr,None,{'R':s[0],'G':s[1],'B':s[2]})
pts={k:[] for k in 'BGR'}
for k in 'BGR':
    for x,y in colL[k]: pts[k].append((x,y,'cL'))
    for y,x in up[k]+dn[k]: pts[k].append((x,y,'row'))
    for x,y in colR[k]: pts[k].append((x,y,'cR'))
out={}
im=Image.open(src).convert('RGB'); dr=ImageDraw.Draw(im); colr={'B':(0,0,255),'G':(0,170,0),'R':(255,0,0)}
for k in 'BGR':
    P=np.array([(p[0],p[1]) for p in pts[k]]); X,D=to_data(P[:,0],P[:,1]); o=np.argsort(X); out[k]=(X[o],D[o],P[o])
    for x,y in P: dr.point((x,y),fill=colr[k])
    print(k,'pts',len(P),'logH',X.min().round(3),X.max().round(3),'D',D.min().round(3),D.max().round(3))
np.save('epr_char_trace2.npy',out,allow_pickle=True)
im.crop((195,205,560,620)).resize((1095,1245),Image.NEAREST).save('/tmp/epr_char_overlay2.png')
im.crop((270,280,480,600)).resize((840,1280),Image.NEAREST).save('/tmp/epr_char_overlay2z.png')
