import numpy as np, colour
from PIL import Image
a=255-np.asarray(Image.open('/home/claude/ekta_src/e77/x/E-77_38.jpg').convert('L')).astype(float)
K=-0.0114
def to_data(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); xc=x-K*(y-1105.); return 400+(xc-764.)*20/19.07, 1-(y-832.97)/278.06
base=np.load('epr_dye_trace.npy',allow_pickle=True).item(); P=np.load('epr_dye_pieces.npy',allow_pickle=True).item()
# yellow upper tail 655-700 nm: x 1013..1049, local max in rows 1088-1100 nearest the upper line
yt=[]
for x in range(1013,1050):
    p=a[1086:1101,x]; i=int(np.argmax(p)); 
    if p[i]>85 and 0<i<len(p)-1:
        w=p[i-1:i+2]; yt.append((x,1086+i-1+(w*np.arange(3)).sum()/w.sum()))
yt=np.array(yt); print('yellow tail px rows',yt[:,1].min().round(1),yt[:,1].max().round(1))
def pts(arr): arr=np.array(arr,float); return to_data(arr[:,0],arr[:,1])
cur={}
w,d=base['N'][0],base['N'][1]; cur['neutral']=(w,d)
# yellow: base Y up to 652 nm, then the upper tail
w,d=base['Y'][0],base['Y'][1]; m=w<=652; wt,dt=pts(yt); cur['yellow']=(np.r_[w[m],wt[wt>652]],np.r_[d[m],dt[wt>652]])
# magenta: left tail (L_M) <430, base M 430..575, row-traced right flank, BR_T1 tail
wl_,dl_=pts(P['L_M']); wb,db=base['M'][0],base['M'][1]; wr,dr_=pts(P['M_rows']); wt1,dt1=pts(P['BR_T1'])
cur['magenta']=(np.r_[wl_[wl_<430],wb[(wb>=430)&(wb<575)],wr[wr>=575],wt1[wt1>wr.max()]], np.r_[dl_[wl_<430],db[(wb>=430)&(wb<575)],dr_[wr>=575],dt1[wt1>wr.max()]])
# cyan: left tail L_C <437, base C 437..500, row flank 500..635, columns >635
wl_,dl_=pts(P['L_C']); wb,db=base['C'][0],base['C'][1]; wr,dr_=pts(P['C_rows']); wc,dc=pts(P['C_cols'])
cur['cyan']=(np.r_[wl_[wl_<437],wb[(wb>=437)&(wb<500)],wr[(wr>=500)&(wr<635)],wc[wc>=635]], np.r_[dl_[wl_<437],db[(wb>=437)&(wb<500)],dr_[(wr>=500)&(wr<635)],dc[wc>=635]])
wl=np.arange(400,701,1.)
grid={}
for k,(w,d) in cur.items():
    o=np.argsort(w); w,d=w[o],d[o]
    # bin to 1 nm, then interpolate gaps (report largest gap)
    gaps=np.diff(w); print(k,'n',len(w),'range %.1f-%.1f'%(w.min(),w.max()),'max gap %.1f nm at %.0f'%(gaps.max(),w[np.argmax(gaps)]))
    from scipy.ndimage import uniform_filter1d
    v=np.interp(wl,w,d); grid[k]=np.clip(v,0,None)
s=grid['yellow']+grid['magenta']+grid['cyan']
print('sum - neutral: max abs %.3f mean %.4f  (at peaks 440/550/650: %s)'%(abs(s-grid['neutral']).max(),(s-grid['neutral']).mean(),[round(float(s[i]-grid['neutral'][i]),3) for i in (40,150,250)]))
cmf=colour.MSDS_CMFS['CIE 1931 2 Degree Standard Observer']; Y=np.array([cmf[w][1] for w in wl]); E=np.array([colour.SDS_ILLUMINANTS['D50'][w] for w in wl])
for lab,dd in (('drawn neutral',grid['neutral']),('dye sum',s)):
    print(lab,'visual density D50 %.3f'%(-np.log10((Y*E*10**-dd).sum()/(Y*E).sum())))
for k in ('yellow','magenta','cyan'): print(k,'peak %.3f at %d nm'%(grid[k].max(),wl[np.argmax(grid[k])]))
np.save('epr_dye_grid.npy',dict(wl=wl,**grid),allow_pickle=True)
