"""trace_dye_bleach.py 0.3 (record) - traces the charts of Ilford's data sheet "Technical Information ILFOCHROME MICROGRAPHIC"
(Type P curves in Status A, sensitivity and dyes) from its embedded 300 dpi images (pdfimages -png: c-001 curves, c-002 sensitivity,
c-003 dyes), put in the folder IMG. Same tracing code as the test builds; every line was checked on an overlay. Ilford's sheet is not included."""
import numpy as np, json
from PIL import Image
import os; P=os.environ.get("IMG",".")+"/"
def load(f):
    a=np.asarray(Image.open(P+f).convert("L")).astype(int); b=a<128
    return ~b if b.mean()>.5 else b
def frame(b):
    """frame lines: left/right as columns, top/bottom as rows, each measured near both ends (small rotation)"""
    H,W=b.shape; r=np.flatnonzero(b.mean(1)>.35) ; c=np.flatnonzero(b.mean(0)>.35); return r,c
def runs(col):
    d=np.diff(np.r_[0,col.astype(int),0]); s=np.flatnonzero(d==1); e=np.flatnonzero(d==-1); return [(x+y-1)/2 for x,y in zip(s,e)],[y-x for x,y in zip(s,e)]
def follow(b,x0,y0,x1,th=9,mask=None):
    """follow one line column by column from (x0,y0); at crossings or merged runs go on with the last slope"""
    X=[];Y=[];y=float(y0);sl=0.;step=1 if x1>x0 else -1; hist=[]
    for x in range(x0,x1,step):
        c,h=runs(b[:,x]); pred=y+sl; best=None
        if c:
            k=int(np.argmin([max(0,abs(q-pred)-w/2) + .15*abs(q-pred) for q,w in zip(c,h)])); q,w=c[k],h[k]
            lim=th+abs(sl)*2.2
            if abs(q-pred)<=max(6,w/2+3): 
                if w<=lim+3: best=q
                else: best=float(np.clip(pred,q-w/2+th/2,q+w/2-th/2))
        y=best if best is not None else pred; X.append(x);Y.append(y); hist.append(y); n=min(len(hist),14); sl=(hist[-1]-hist[-n])/max(n-1,1)
    return np.array(X),np.array(Y)

def cal_dye(x,y): v=(y-(108-7*(x-142)/1120))/696.5; return 400+(x-141-(y-105)*.006)/3.487, v
def cal_sen(x,y): v=(y-(108-6*(x-150)/1119))/201.; return 400+(x-147.5-(y-105)*.005)/3.482, v
def cal_chr(x,y): return (x-155)/313., (y-118)/316.
JOBS={"dyes":("c-003.png",cal_dye,{"yellow":(148,678,775),"magenta":(149,304,1056),"cyan":(148,185,1262)}),
      "sensitivity":("c-002.png",cal_sen,{"blue":(151,342,541),"green":(368,110,777),"red":(781,110,1122)}),
      "typeP_statusA":("c-001.png",cal_chr,{"R":(158,724,1092),"G":(158,822,1092),"B":(158,837,1092)})}
BACK={("dyes","magenta"):(1055,102,757),("sensitivity","red"):(1121,106,1058)}
def trace():
    out={}
    for k,(f,cal,L) in JOBS.items():
        b=load(f); out[k]={}
        for n,(x0,y0,x1) in L.items():
            X,Y=follow(b,x0,y0,x1)
            if (k,n) in BACK:      # 0.2: a steep fall after a sharp peak, followed from its far end instead
                xe,ye,xm=BACK[(k,n)]; Xb,Yb=follow(b,xe,ye,xm); i=X<xm; X=np.r_[X[i],Xb[::-1]]; Y=np.r_[Y[i],Yb[::-1]]
            out[k][n]=(X,Y,*cal(X.astype(float),Y))
    return out
if __name__=="__main__":
    T=trace(); COL={"yellow":(255,190,0),"magenta":(255,0,200),"cyan":(0,170,255),"blue":(40,90,255),"green":(0,170,0),"red":(255,30,0),"R":(255,30,0),"G":(0,170,0),"B":(40,90,255)}; ims=[]
    for k,(f,cal,L) in JOBS.items():
        b=load(f); a=np.where(b[...,None],170,255).repeat(3,2).astype(np.uint8)
        for n in L:
            X,Y,u,v=T[k][n]
            for x,y in zip(X,Y):
                yy=int(round(y)); a[max(yy-1,0):yy+2,x]=COL[n]
        im=Image.fromarray(a[::-1]); im.thumbnail((900,900)); ims.append(im)
        with open(P+k+".csv","w") as g:
            for n in L:
                X,Y,u,v=T[k][n]
                for p,q in zip(u,v): g.write("%s,%.3f,%.4f\n"%(n,p,q))
        for n in L: X,Y,u,v=T[k][n]; i=int(np.argmax(v)); print(k,n,"range %.1f-%.1f peak at %.1f value %.3f, start %.3f end %.3f, largest jump %.1f px"%(u[0],u[-1],u[i],v[i],v[0],v[-1],np.abs(np.diff(Y)).max()))
    s=Image.new("RGB",(sum(i.width for i in ims)+20,max(i.height for i in ims)),"white"); x=0
    for i in ims: s.paste(i,(x,0)); x+=i.width+10
    s.save(P+"overlay.png")
