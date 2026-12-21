import numpy as np
e=np.load('epr_char_trace2.npy',allow_pickle=True).item()
o=np.load('e4000_raw.npy',allow_pickle=True).item()
def clean(x,y):
    o_=np.argsort(x); x,y=x[o_],y[o_]
    g=np.round(np.arange(np.ceil(x[0]*100)/100, np.floor(x[-1]*100)/100+1e-9, 0.01),2)
    # bin-average then interp, then enforce non-increasing (reversal)
    yi=np.interp(g,x,y); yi=np.minimum.accumulate(yi); return g,yi
EPR={k:clean(e[k][0],e[k][1]) for k in 'BGR'}
# G past its end -> follow B
gB,yB=EPR['B']; gG,yG=EPR['G']; ext=gB>gG[-1]; EPR['G']=(np.r_[gG,gB[ext]],np.r_[yG,yB[ext]+(yG[-1]-np.interp(gG[-1],gB,yB))])
E100={k:clean(*o[f'char_{i}']) for k,i in (('R',64),('G',65),('B',66))}
def speed(c):
    g,y=c; dmin=y.min()
    h=lambda D: np.interp(-D,-y,g)
    x1,x2=h(dmin+0.2),h(dmin+2.0); return 10/10**((x1+x2)/2), x1,x2
for name,F in (('EPR 1977',EPR),('E100 2018',E100)):
    print('==',name)
    for k in 'RGB':
        g,y=F[k]; print(k,'Dmin %.3f Dmax %.3f'%(y.min(),y.max()), 'logH span %.2f..%.2f'%(g[0],g[-1]))
    s,x1,x2=speed(F['G']); print('ISO 2240-style speed (green) %.1f  logH(Dmin+.2) %.3f logH(Dmin+2) %.3f'%(s,x1,x2))
    # average gradient between those points, and mid-scale slope D 0.8-2.0 per channel
    for k in 'RGB':
        g,y=F[k]; a=np.interp(-2.0,-y,g); b=np.interp(-0.8,-y,g); print(' ',k,'slope D0.8-2.0 %.2f'%(1.2/(b-a)))
np.save('char_grids.npy',dict(EPR=EPR,E100=E100),allow_pickle=True)
