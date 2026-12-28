#!/usr/bin/env python3
"""fit_camera_map.py 1.2 (2026-12-28; 1.0 2026-12-27) - fits data/camera_map.csv: Lightroom's color -> exposure of Gold 200's three layers;
1.1 also measures negative_model.LEAN, Adobe Standard's average hue lean in greens; 1.2 measures it in daylight of 5000-7500 K together
(1.1: 5000 K only), because the lean grows in cloudy light. Needs colour-science for the daylight spectra. The map itself is unchanged.

  python3 fit_camera_map.py PROFILES.zip RAWTOACES_DATA FILM_SCAN_CALIBRATION      (compares the result with data/camera_map.csv)
PROFILES.zip: Adobe Standard .dcp files, named "<camera> Adobe Standard.dcp" (Adobe's, not included). RAWTOACES_DATA: a clone of
github.com/AcademySoftwareFoundation/rawtoaces-data (camera sensitivities). FILM_SCAN_CALIBRATION: a clone of
github.com/OwlMightyCh/film-scan-calibration (Munsell reflectances, CC BY 4.0).

Method: gold200/model.py's local fit, with each camera's Adobe Standard color as input, pooled over 46 cameras and three exposures. A second
fit adds 649 warm Munsell chips (weight 20; idealized reds 7 -> 2) and is used for reds only: full up to hue 25, gone by hue 50.
The scan model uses this map at half strength (geometric mean with gold200's own map), which was better than none for 45 of 46 cameras."""
import sys,json,glob,os,zipfile,re,tempfile
import numpy as np
from scipy.spatial import ConvexHull
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(HERE)]
if len(sys.argv)<4: sys.exit(__doc__)
import negative_model as SM; from real_negatives import lab,H
M=SM.MD; dcp_read=SM.load("dcp_read",os.path.join(SM.GOLD,"tools","dcp_read.py")); ZIP,RD,FSC=sys.argv[1:4]
R=os.path.join(RD,"data",""); WL=M.WL; D=tempfile.mkdtemp(); z=zipfile.ZipFile(ZIP)
for i in z.infolist():
    n=os.path.basename(i.filename)
    if n.lower().endswith(".dcp") and not n.startswith("._"): open(os.path.join(D,n),"wb").write(z.read(i))
def spec(p):
    d=json.load(open(p))["spectral_data"]; k=list(d["data"]["main"]); return np.array([float(x) for x in k]),np.array([d["data"]["main"][x] for x in k],float)
def norm(s):
    s=s.lower(); s=s.replace("mark ii","m2") if "r5" in s or "r6" in s else s; return re.sub(r"[^a-z0-9]","",s)
ssf={norm(os.path.basename(p)[:-15].replace("_"," ")):p for p in glob.glob(R+"camera/*.json")}; prof={}
for f in sorted(os.listdir(D)):
    b,v=re.match(r"(.*) Adobe Standard(.*)\.dcp",f).groups(); k=norm(b)
    if k in prof and not v: continue
    prof[k]=f
key=lambda k:k if k in ssf else ("canondigitalrebelxti" if "rebelxti" in k else None)
cams={key(k):f for k,f in prof.items() if key(k)}; print(len(os.listdir(D)),"profiles,",len(cams),"cameras")
def tab(x,dims,data):
    Hd,Sd,Vd=[int(q) for q in dims]; T=np.asarray(data).reshape(Vd,Hd,Sd,3); mx=x.max(1); mn=x.min(1); c=mx-mn
    s=np.where(mx>0,c/np.maximum(mx,1e-12),0); i=x.argmax(1); r,g,b=x.T; cc=np.maximum(c,1e-12)
    h=np.where(i==0,((g-b)/cc)%6,np.where(i==1,(b-r)/cc+2,(r-g)/cc+4)); h=np.where(c<=0,0,h)
    hp=h*Hd/6; h0=np.floor(hp).astype(int)%Hd; fh=hp-np.floor(hp); q=np.clip(s,0,1)*(Sd-1); s0=np.minimum(q.astype(int),Sd-2); fs=q-s0
    vp=np.clip(mx,0,1)*(Vd-1); v0=np.minimum(vp.astype(int),max(Vd-2,0)); fv=vp-v0; o=0
    for a in ((0,1) if Vd>1 else (0,)):
        wv=(fv if a else 1-fv) if Vd>1 else 1.0
        for bb in (0,1):
            for d in (0,1): o=o+(wv*(fh if bb else 1-fh)*(fs if d else 1-fs))[:,None]*T[(v0+a) if Vd>1 else 0,(h0+bb)%Hd,s0+d]
    h=(h+o[:,0]/60)%6; s=np.clip(s*o[:,1],0,1); v=mx*o[:,2]; k=np.floor(h).astype(int)%6; f=h-np.floor(h)
    p=v*(1-s); q=v*(1-s*f); t=v*(1-s*(1-f))
    return np.stack([np.choose(k,[v,q,p,p,t,v]),np.choose(k,[t,v,v,q,p,p]),np.choose(k,[p,p,t,v,v,q])],1)
P2=np.linalg.inv(M.PROPHOTO_TO_XYZ).T; CCT={17:2856,21:6504,23:5003,20:5503}
def daylight(T):
    if T==5003: return M.ILLUM
    import colour; s=colour.sd_CIE_illuminant_D_series(colour.temperature.CCT_to_xy_CIE_D(T*1.4388/1.438)); return np.interp(WL,s.wavelengths,s.values)
class Cam:
    def __init__(s,k,f,T=5003):
        P=s.P=dcp_read.read(os.path.join(D,f)); cw,cs=spec(ssf[k]); C=np.stack([np.interp(WL,cw,cs[:,i]) for i in range(3)])*daylight(T); s.C=C/C.sum(1,keepdims=True)
        t1,t2=(CCT[int(P[f"CalibrationIlluminant{i}"][0])] for i in (1,2)); a=np.clip((1/T-1/t2)/(1/t1-1/t2),0,1)
        s.FM=a*P["ForwardMatrix1"].reshape(3,3)+(1-a)*P["ForwardMatrix2"].reshape(3,3)
        s.HS=a*np.asarray(P["ProfileHueSatMapData1"])+(1-a)*np.asarray(P["ProfileHueSatMapData2"]) if "ProfileHueSatMapData1" in P else None
    def __call__(s,refl,ev=1.0):
        x=np.maximum(refl@s.C.T @ s.FM.T@P2/(np.ones(3)@s.FM.T@P2),0)*ev
        if s.HS is not None: x=tab(x,s.P["ProfileHueSatMapDims"],s.HS)
        if "ProfileLookTableData" in s.P: x=tab(x,s.P["ProfileLookTableDims"],s.P["ProfileLookTableData"])
        return x/ev
K={k:Cam(k,f) for k,f in cams.items()}
d=json.load(open(os.path.join(FSC,"data","standards","reflectance","munsell_glossy_all.json"))); o=[]
for k,v in d.items(): o.append(np.interp(WL,v["wl_start"]+v["wl_step"]*np.arange(len(v["values"])),np.array(v["values"],float)))
a=np.array(o); MG=np.clip(a/100 if a.max()>2 else a,.001,1.2); h=H(lab(np.clip(M.spectra_to_prophoto(MG)*.9,0,1))); WARM=MG[(h>340)|(h<100)]; print("warm chips",len(WARM))
m=M.GoldPrint("edge"); S=(M.ILLUM[None]*m.film_sens)/(M.ILLUM @ m.film_sens.T)[:,None]
NB=121; lo=-.1; hh=.01; ax=np.linspace(-.1,1.,M.LOCAL_GRID); G=np.stack(np.meshgrid(ax,ax,indexing="ij"),-1).reshape(-1,2)
g1=np.exp(-.5*((ax[:,None]-(lo+hh*np.arange(NB))[None])**2)/M.LOCAL_RADIUS**2)
def make(sp,w):
    Y=sp@S.T; mm=np.zeros((NB*NB,15)); pts=[]
    for cam in K.values():
        P=[]
        for ev in (.25,.5,.9):
            x=cam(sp,ev); s=x.sum(1,keepdims=True); c=(x/s)[:,:2]; y=Y/s; P.append(c); b=np.round((c-lo)/hh).astype(int); j=b[:,0]*NB+b[:,1]
            F=np.c_[np.ones(len(c)),c,c[:,0]**2,c[:,0]*c[:,1],c[:,1]**2,y,y*c[:,:1],y*c[:,1:]]*w[:,None]
            for q in range(15): mm[:,q]+=np.bincount(j,F[:,q],NB*NB)
        pts.append(np.vstack(P)[::7])
    s=np.einsum("ai,bj,ijq->abq",g1,g1,mm.reshape(NB,NB,15),optimize=True).reshape(-1,15); px,py=G.T
    s0,sx,sy,sxx,sxy,syy=s[:,:6].T; X,Yy=sx-px*s0,sy-py*s0; XX=sxx-2*px*sx+px**2*s0; XY=sxy-px*sy-py*sx+px*py*s0; YY=syy-2*py*sy+py**2*s0
    A=np.stack([s0,X,Yy,X,XX,XY,Yy,XY,YY],-1).reshape(-1,3,3); y0=s[:,6:9]; B=np.stack([y0,s[:,9:12]-px[:,None]*y0,s[:,12:15]-py[:,None]*y0],1)
    T=np.linalg.solve(A+1e-12*np.eye(3),B)[:,0].reshape(97,97,3); return dict(T=T,corr=(1/3)/M.bilinear(ax,T,np.full((1,2),1/3))[0],hull=ConvexHull(np.vstack(pts)).equations)
base=[M.training_spectra(),M.saturated_spectra(),M.natural_spectra()]
old=make(np.vstack(base),np.r_[np.ones(4000),np.full(2000,M.SATURATED_WEIGHT),np.full(1200,M.LOCAL_NATURAL_WEIGHT)])
new=make(np.vstack(base+[WARM]),np.r_[np.ones(4000),np.full(2000,M.SATURATED_WEIGHT),np.full(800,7.),np.full(400,2.),np.full(len(WARM),20.)])
x=np.c_[G,1-G.sum(1)]; up=(H(lab(np.maximum(x,0)))-20)%360; up=np.where(up>180,up-360,up)          # degrees of hue from 20
w=np.where(up>=0,SM.smooth((30-up)/25),SM.smooth((75+up)/40)).reshape(97,97,1)
T=old["T"]*old["corr"]*(1-w)+new["T"]*new["corr"]*w; corr=(1/3)/M.bilinear(ax,T,np.full((1,2),1/3))[0]
_,T0,c0,h0=SM.camera_map(); d=np.abs(T-T0).max(); print("largest difference from data/camera_map.csv: %.1e (corr %.1e)"%(d,np.abs(corr-c0).max())); bad=d>1e-4
# 1.2: the hue lean, white balance correct in each light. Glossy Munsell chips of hue 75-175 (weight 1) and 400 modeled leaves (0.7); true hue minus Adobe Standard's, weighted
# median over all cameras and lights in a 6-degree window around each hue
leaf=M.natural_spectra(1)[:400]; h=H(lab(M.spectra_to_prophoto(MG))); q=MG[(h>75)&(h<175)]; tr=np.vstack([q,leaf]); tw=np.r_[np.ones(len(q)),np.full(400,.7)]
t=lab(M.spectra_to_prophoto(tr)); ok=np.hypot(t[:,1],t[:,2])>4; a=[H(lab(np.maximum(Cam(k,f,T)(tr*.9)/.9,0)))[ok] for T in (5003,5500,6000,6500,7500) for k,f in cams.items()]
hs=np.concatenate(a); ds=np.concatenate([(H(t)[ok]-x+180)%360-180 for x in a]); ws=np.tile(tw[ok],len(a)); i=np.argsort(ds); out=[]
for h0 in SM.LEAN_HUES: c=np.cumsum((ws*np.exp(-.5*((hs-h0)/6)**2))[i]); out.append(ds[i][np.searchsorted(c,c[-1]/2)])
d=np.abs(np.array(out)-SM.LEAN).max(); print("lean:",np.round(out,1).tolist(),"largest difference from negative_model.LEAN %.2f degrees"%d); sys.exit(int(bad or d>.051))
