import numpy as np, colour, sys
sys.path.insert(0,'/home/claude/film-emulations/gold200/tools')
from digitize_datasheets import resample
o=np.load('e4000_raw.npy',allow_pickle=True).item()
wl=np.arange(400,701,5.)
def rs(k,lo=None,hi=None):
    x,y=o[k]; g,v=resample(x,y,5.,lo,hi); return np.interp(wl,g,v,left=np.nan,right=np.nan)
cy77=rs('dye_77'); mg76=rs('dye_76'); x73,y73=o['dye_73']; x74,y74=o['dye_74']
ye=np.interp(wl,*resample(np.r_[x73,x74],np.r_[y73,y74],5.))
neu=rs('dye_78')
s=ye+mg76+cy77; print('sum - drawn neutral: max abs',np.nanmax(abs(s-neu)).round(3),'mean',np.nanmean(s-neu).round(4))
# visual density of the neutral under 5000K (CIE D50 ~ 5003K; use blackbody 5000 too)
cmf=colour.MSDS_CMFS['CIE 1931 2 Degree Standard Observer']
for name,ill in [('D50',colour.SDS_ILLUMINANTS['D50']),('BB5000',colour.sd_blackbody(5000))]:
    Y=np.array([cmf[w][1] for w in wl]); E=np.array([ill[w] for w in wl])
    for lab,dd in [('drawn',neu),('sum',s)]:
        T=10**-dd; print(name,lab,'visual density',(-np.log10((Y*E*T).sum()/(Y*E).sum())).round(3))
# ISO 2240-style speed: Hm = sqrt(H at Dmin+0.2 ... ) use visual ~ green curve
for k,lab in (('char_64','R'),('char_65','G'),('char_66','B')):
    x,y=o[k]; srt=np.argsort(x); x,y=x[srt],y[srt]; print(lab,'Dmin',y.min().round(3),'Dmax',y.max().round(3))
x,y=o['char_65']; srt=np.argsort(x); x,y=x[srt],y[srt]
dmin=y.min()
def hat(D): return np.interp(-D,-y,x)   # y decreasing in x
x1=hat(dmin+0.2); 
# ISO 2240: Hs: point on curve at density Dmax... use the standard's: Hx at D=Dmin+0.2, Hs at D=2.0+Dmin? report both variants
for Dhi in (2.0, ):
    x2=hat(dmin+Dhi); Hm=10**((x1+x2)/2); print('logH(Dmin+0.2)',x1.round(3),'logH(Dmin+2.0)',x2.round(3),'S=10/Hm',(10/Hm).round(1))
np.save('e4000_wl.npy',dict(wl=wl,yellow=ye,magenta=mg76,cyan=cy77,neutral=neu),allow_pickle=True)
