import numpy as np
exec(open('trace_epr_sens.py').read().split("mask=np.ones_like")[0])
P=np.load('epr_sens_pieces.npy',allow_pickle=True).item()
groups={'blue (yellow-forming)':['Y','Y_left'],'green (magenta-forming)':['M','M_right','M_right_low','M_left_low'],'red (cyan-forming)':['C','C_right','C_left_rows']}
EPR={}
for g,ks in groups.items():
    pts=np.array(sum([list(P[k]) for k in ks],[]),float); w,s=to_data(pts[:,0],pts[:,1])
    # one value per 1-nm bin: steep edges have several rows per nm; take the median of each bin's points
    b=np.round(w).astype(int); ub=np.unique(b); v=np.array([np.median(s[b==u]) for u in ub])
    EPR[g]=(ub.astype(float),v)
o=np.load('e4000_raw.npy',allow_pickle=True).item()
E100={'blue (yellow-forming)':o['sens_40'],'green (magenta-forming)':o['sens_39'],'red (cyan-forming)':o['sens_41']}
print('%-24s %-34s %-34s'%('layer','Ektachrome 64 (1977)','E100 (2018)'))
for g in EPR:
    w,s=EPR[g]; w2,s2=E100[g]; o2=np.argsort(w2); w2,s2=w2[o2],s2[o2]
    half=lambda w,s: (w[s>=s.max()-0.3].min(), w[s>=s.max()-0.3].max())   # width at half sensitivity (0.3 log)
    a1=half(w,s); a2=half(w2,s2)
    print('%-24s peak %5.1f nm logS %5.2f span %3d-%3d | half-width %3.0f-%3.0f   peak %5.1f nm logS %5.2f span %3d-%3d | half-width %3.0f-%3.0f'%(g,w[np.argmax(s)],s.max(),w.min(),w.max(),*a1,w2[np.argmax(s2)],s2.max(),w2.min(),w2.max(),*a2))
np.save('epr_sens_grid.npy',EPR,allow_pickle=True)
