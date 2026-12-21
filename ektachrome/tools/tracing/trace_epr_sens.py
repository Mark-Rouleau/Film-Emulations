"""trace_epr_sens.py 0.1 - E-77 DS-14 Ektachrome 64 Professional spectral sensitivity (log S, E.N.D. 1.0)."""
import numpy as np
from PIL import Image, ImageDraw
src='/home/claude/ekta_src/e77/x/E-77_38.jpg'
a=255-np.asarray(Image.open(src).convert('L')).astype(float)
K=-0.0150
tk=np.array([254.0,321.36,389.0,456.32]); tv=np.array([1.0,0.0,-1.0,-2.0]); pS=np.polyfit(tk,tv,1); print('logS cal resid',np.abs(tv-np.polyval(pS,tk)).max().round(4))
bx=np.array([757.83,841.0,923.6,1007.0,1090.0]); bv=np.array([300,400,500,600,700.]); pW=np.polyfit(bx,bv,1); print('nm cal resid',np.abs(bv-np.polyval(pW,bx)).max().round(2))
def to_data(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); xc=x-K*(y-490.); return np.polyval(pW,xc), np.polyval(pS,y)
mask=np.ones_like(a,bool)
for (x0,y0,x1,y1) in [(745,227,947,284),(835,284,858,300),(828,295,836,306),(853,316,895,348),(946,326,991,358),(1023,348,1062,380),(725,465,760,485),(1100,225,1135,250)]: mask[y0:y1,x0:x1]=False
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

colf=lambda x: peaks(A[230:494,x],230)
rowf=lambda y: peaks(A[y,722:1130],722)
for x in (870,900,940,980,1010,1040): print('col',x,np.round(colf(x),1))
for y in (300,340,380,420,460): print('row',y,np.round(rowf(y),1))
seeds={'M':335.0,'Y':411.0,'C':458.9}
L=track(list(range(940,838,-1)),colf,seeds); R=track(list(range(940,1095)),colf,seeds)
pieces={k:sorted(set(L[k]+R[k])) for k in seeds}
# vertical edges by rows: yellow left edge (rows 300..400 near x 842-860), magenta right flank (rows 300..494 near x 990-1015), cyan right flank (rows 300..494 near 1065-1090)
up=lambda y0,y1,seed,k: track(list(range(y0,y1,-1 if y1<y0 else 1)),rowf,{k:seed})[k]
pieces['Y_left']=[(x,y) for y,x in up(380,295,842.4,'Y')]
pieces['M_right']=[(x,y) for y,x in up(380,295,1001.0,'M')+up(380,494,1001.0,'M')]
pieces['C_right']=[(x,y) for y,x in up(380,300,1070.7,'C')+up(380,494,1070.7,'C')]
np.save('epr_sens_pieces.npy',pieces,allow_pickle=True)
im=Image.open(src).convert('RGB').point(lambda v:150+v*105//255); d=ImageDraw.Draw(im)
cc={'Y':(220,150,0),'M':(220,0,180),'C':(0,140,230),'Y_left':(120,60,0),'M_right':(255,0,0),'C_right':(0,0,255)}
for k,v in pieces.items():
    print(k,len(v))
    for x,y in v: d.ellipse((x-0.8,y-0.8,x+0.8,y+0.8),fill=cc[k])
im.crop((720,220,1140,500)).resize((1260,840),Image.LANCZOS).save('/tmp/epr_sens_overlay.png')
# --- 0.2 fixes
P=pieces
cross_y=None
mr=np.array(P['M_right']); 
# relabel: M_right points below the M/C crossing (y>382, x<1001) are cyan's left side
isC=(mr[:,1]>383)&(mr[:,0]<1003)
P['C_left_rows']=[tuple(p) for p in mr[isC]]; P['M_right']=[tuple(p) for p in mr[~isC]]
P['M_right_low']=[(x,y) for y,x in up(420,494,1007.6,'M')+up(420,383,1007.6,'M')]
P['M_left_low']=[(x,y) for y,x in up(420,470,901.8,'M')+up(420,360,901.8,'M')]
P['Y_left']=[(x,y) for y,x in up(380,295,842.4,'Y')+up(380,400,842.4,'Y')]
np.save('epr_sens_pieces.npy',P,allow_pickle=True)
im=Image.open(src).convert('RGB').point(lambda v:150+v*105//255); d=ImageDraw.Draw(im)
cc={'Y':(220,150,0),'Y_left':(220,150,0),'M':(220,0,180),'M_right':(220,0,180),'M_right_low':(220,0,180),'M_left_low':(220,0,180),'C':(0,140,230),'C_right':(0,140,230),'C_left_rows':(0,140,230)}
for k,v in P.items():
    print(k,len(v))
    for x,y in v: d.ellipse((x-0.8,y-0.8,x+0.8,y+0.8),fill=cc[k])
im.crop((720,220,1140,500)).resize((1260,840),Image.LANCZOS).save('/tmp/epr_sens_overlay2.png')
