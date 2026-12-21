import numpy as np, sys
from PIL import Image, ImageDraw
sys.argv=['x']; exec(open('trace_epr_dye.py').read().split("col=lambda")[0].replace("MASKS=eval(sys.argv[1]) if len(sys.argv)>1 else []","MASKS=[(784,885,822,899),(901,814,937,837),(884,903,926,916),(993,880,1022,894)]"))
base=np.load('epr_dye_trace.npy',allow_pickle=True).item()
rowf=lambda y: peaks(A[y,768:1052],768)
colf=lambda x: peaks(A[800:1110,x],800)
P={}
# steep flanks by rows, seeded at row 950 (M 941, C 956)
up=track(list(range(950,869,-1)),rowf,{'M':941,'C':956}); dn=track(list(range(950,1100)),rowf,{'M':941,'C':956})
for k in 'MC': P[k+'_rows']=[(x,y) for y,x in up[k]+dn[k]]
# cyan top + right side by columns, seed col 1000
s=colf(1000); print('col1000',np.round(s,1))
cR=track(list(range(1000,1050)),colf,{'C':min(s,key=lambda v:abs(v-866))}); cL=track(list(range(1000,960,-1)),colf,{'C':min(s,key=lambda v:abs(v-866))})
P['C_cols']=cR['C']+cL['C']
# bottom-right tails by columns from x=990
s=colf(990); print('col990',np.round(s,1)); t=[v for v in s if v>1080]
tr=track(list(range(990,1050)),colf,{'T1':t[0],'T2':t[1]} if len(t)>1 else {'T1':t[0]})
for k in tr: P['BR_'+k]=tr[k]
# left tails, columns from x=812 leftwards
s=colf(812); print('col812',np.round(s,1)); t=[v for v in s if v>1050]
tl=track(list(range(812,765,-1)),colf,{'M':t[0],'C':t[1]})
P['L_M']=tl['M']; P['L_C']=tl['C']
np.save('epr_dye_pieces.npy',P,allow_pickle=True)
im=Image.open(src).convert('RGB').point(lambda v:150+v*105//255); d=ImageDraw.Draw(im)
cols=[(255,0,0),(0,150,0),(0,0,255),(200,0,200),(0,160,160),(200,120,0),(0,0,0),(120,60,0)]
for i,(k,v) in enumerate(P.items()):
    print(k,len(v))
    for x,y in v: d.ellipse((x-0.8,y-0.8,x+0.8,y+0.8),fill=cols[i%8])
im.crop((755,765,1060,1120)).resize((915,1065),Image.LANCZOS).save('/tmp/epr_dye_pieces.png')
