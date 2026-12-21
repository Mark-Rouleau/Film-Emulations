"""dig_e4000.py 0.1 - read E-4000 (EKTACHROME E100, Aug 2018) curves from the PDF's vector paths. Working script."""
import sys, numpy as np, pymupdf
sys.path.insert(0,'/home/claude/film-emulations/gold200/tools')
from digitize_datasheets import polylines, axis, resample
d=pymupdf.open(sys.argv[1]); P3=polylines(d[2]); P4=polylines(d[3])
out={}
# characteristic: logH -3 @368.7 .. 1 @553.9 ; density 0 @543.0, 4 @358.6
lx=axis(368.7,-3.0,553.9,1.0); dy=axis(543.0,0.0,358.6,4.0)
for i in (64,65,66):
    x,y=lx(P3[i][:,0]),dy(P3[i][:,1]); out[f'char_{i}']=(x,y)
    print('char',i,'logH',x.min().round(3),x.max().round(3),'D',y.min().round(3),y.max().round(3))
# MTF: log10 f: x 357.6=0, decade 72.9 ; log10 resp: y 279.7=0, 146.9=2
for i in (47,48,49):
    fx=10**((P3[i][:,0]-357.6)/72.9); ry=10**((279.7-P3[i][:,1])/((279.7-146.9)/2))
    out[f'mtf_{i}']=(fx,ry); print('mtf',i,'f',fx.min().round(2),fx.max().round(1),'resp at 1st/last',ry[0].round(1),ry[-1].round(1))
# sensitivity: 250nm@74.3, 750@274.9 ; log S: 0@182.7, 2@107.0
wx=axis(74.3,250,274.9,750); sy=axis(182.7,0.0,107.0,2.0)
for i in (39,40,41):
    w,s=wx(P4[i][:,0]),sy(P4[i][:,1]); out[f'sens_{i}']=(w,s)
    print('sens',i,'nm',w.min().round(1),w.max().round(1),'peak',w[np.argmax(s)].round(1),s.max().round(3))
# dye: 400@70.6, 700@271.1 ; D 0@501.1, 1.4@349.7
dx=axis(70.6,400,271.1,700); ddy=axis(501.1,0.0,349.7,1.4)
for i in (73,74,76,77,78):
    w,v=dx(P4[i][:,0]),ddy(P4[i][:,1]); out[f'dye_{i}']=(w,v)
    print('dye',i,'nm',w.min().round(1),w.max().round(1),'peak',w[np.argmax(v)].round(1),v.max().round(3),'v@400/700',v[np.argmin(w)].round(3),v[np.argmax(w)].round(3))
np.save('e4000_raw.npy',out,allow_pickle=True)
