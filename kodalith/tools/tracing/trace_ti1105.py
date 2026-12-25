#!/usr/bin/env python3
"""trace_ti1105.py - record of how Kodak TI1105's characteristic curves were traced. Kodak's PDF is not included.
Run in a folder holding the sheet's images (pdfimages -png TI1105.pdf im). Writes kodalith_ti1105_trace_0.1.csv one folder up;
data/kodalith_characteristic.csv is that file with curve names and a source note."""
import numpy as np, csv
from PIL import Image
from scipy.interpolate import PchipInterpolator, UnivariateSpline
cols={'blue':(0,0,255),'olive':(128,128,0),'red':(255,0,0)}
sp={0:(351.5,135.65,{'blue':'blender_1:33'}),1:(353.4,135.65,{'red':'lith_2.25','blue':'lith_2.75','olive':'lith_3.25'}),2:(353.4,135.65,{'red':'D11_2.0','blue':'D11_2.5','olive':'D11_3.0'})}
Y0=602;KY=(602-193)/6.5
res={}
for i,(x0,kx,m) in sp.items():
    a=np.array(Image.open(f'im-00{i}.png').convert('RGB')).astype(int)
    for c,n in m.items():
        ys,xs=np.where((a==cols[c]).all(2))
        k=~((xs>690)&(ys<340)); xs,ys=xs[k],ys[k]
        H=(xs-x0)/kx; D=(Y0-ys)/KY
        # per density bin where steep, per column in toe
        P=[]
        for x in np.unique(xs):
            s=ys[xs==x]
            if (Y0-s.mean())/KY<0.4: P.append(((x-x0)/kx,(Y0-s.mean())/KY))
        for y in np.unique(ys):
            d=(Y0-y)/KY
            if d>=0.4: P.append(((xs[ys==y].mean()-x0)/kx,d))
        P=np.array(sorted(P)); 
        # monotone
        h=np.array(P[:,0]); d=np.maximum.accumulate(P[:,1])
        u=np.unique(h); d=np.array([d[h==v].mean() for v in u]); res[n]=(u,d)
        at=lambda q: np.interp(q,d+np.arange(len(d))*1e-9,u)
        g=lambda p,q:(q-p)/(at(q)-at(p))
        print(f"{n:13s} n={len(u):3d} Dmin {d[0]:.2f} top D {d[-1]:.2f} @logH {u[-1]:.2f} | slope .1-.5 {g(.1,.5):5.1f}  .5-2 {g(.5,2):5.1f}  2-4 {g(2,4):5.1f} | D.1->3.0 = {at(3)-at(.1):.2f} logH = {(at(3)-at(.1))/.30103:.1f} stops; D.1->4 = {(at(4)-at(.1))/.30103:.1f} stops; paper 1.05 above D.1 = {(at(1.15)-at(.1))/.30103:.1f}, from D.3 = {(at(1.35)-at(.3))/.30103:.1f}")
        # shift
with open('../kodalith_ti1105_trace_0.1.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['curve','rel_logH','density'])
    for n,(u,d) in res.items(): [w.writerow([n,round(x,4),round(y,3)]) for x,y in zip(u,d)]
print('pixel = %.4f logH, %.4f D'%(1/135.65,1/KY))
