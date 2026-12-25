#!/usr/bin/env python3
"""trace_sister_ortho.py - record of how the spectral sensitivities of Kodak TI1995 and TI2104 were traced. Kodak's PDFs are
not included. Run in a folder holding the sheets' images (pdfimages -png TI1995.pdf a; pdfimages -png TI2104.pdf b)."""
import numpy as np,csv
from PIL import Image,ImageDraw
C={'C2000_D0.6':('a-002.png',(0,0,255),135,162,(615-162)/4,740/500),'C2000_D1.0':('a-002.png',(0,255,0),135,162,(615-162)/4,740/500),
   'EL_D0.6':('b-002.png',(0,0,255),134,161,(615-161)/4,741/500),'EL_D4.0':('b-002.png',(255,0,0),134,161,(615-161)/4,741/500)}
R={};ov={}
for n,(f,c,x0,y0,ky,kx) in C.items():
    im=Image.open(f).convert('RGB');a=np.array(im);ys,xs=np.where((a==c).all(2));k=~((xs<275)&(ys<240));xs,ys=xs[k],ys[k]
    pk=xs[ys==ys.min()].max(); P=[]
    for x in np.unique(xs):
        if x<=pk+3:P.append(((x-x0)/kx+250,1-(ys[xs==x].mean()-y0)/ky))
    for y in np.unique(ys[xs>pk+3]): P.append(((xs[(ys==y)&(xs>pk+3)].mean()-x0)/kx+250,1-(y-y0)/ky))
    P=np.array(sorted(P));u=np.unique(P[:,0]);R[n]=(u,np.array([P[P[:,0]==v,1].mean() for v in u]))
    i=ov.setdefault(f,im.crop((330,180,680,520)).resize((1050,1020),0));d=ImageDraw.Draw(i)
    for w,s in zip(*R[n]):
        x=((w-250)*kx+x0-330+.5)*3;y=((1-s)*ky+y0-180+.5)*3;d.ellipse((x-2,y-2,x+2,y+2),fill='magenta')
a=Image.new('RGB',(2100,1020));[a.paste(v,(1050*j,0)) for j,v in enumerate(ov.values())];a.save('ov.png')
g=np.arange(400,601,10)
with open('sister_ortho_trace.csv','w') as f:
    f.write('nm,'+','.join(R)+'\n')
    for w in g:f.write(f'{w},'+','.join(f'{np.interp(w,*R[n]):.2f}' if R[n][0][0]-1.5<=w<=R[n][0][-1]+1.5 else '' for n in R)+'\n')
print(open('sister_ortho_trace.csv').read())
