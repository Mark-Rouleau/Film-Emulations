"""build_page.py EXPORT.tif OUT.html - build the Size 25 blind grain test page (Gold 200 1.5). 0.2, 2026-12-25 (0.1 used a half-size export and was never published).
Field: Mark's 24_S25 export (Amount 56, full size), Lanczos to 3100 px wide (his Fit view, as November's test), shown 1:1 in device pixels.
Yes/no, 56 grain trials (7 Amounts x 8) + 24 smooth catch patches, random order; the 50 % point is fitted by maximum likelihood."""
import os,sys,io,base64,numpy as np,tifffile
from PIL import Image
f=tifffile.imread(sys.argv[1]).astype(float)[...,1]/257-119; f=np.asarray(Image.fromarray(f.astype(np.float32)).resize((3100,2067),Image.LANCZOS)).astype(float); c=f[400:1300,800:1700]; print('field std',c.std(),'full',f.std(),'clip',(abs(c*4)>127).mean())
b=io.BytesIO(); Image.fromarray(np.clip(np.round(128+4*c),0,255).astype(np.uint8)).save(b,'PNG'); uri='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'template.html')).read().replace('@@IMG@@',uri).replace('page 0.1','page 0.2'); open(sys.argv[2],'w').write(H); print(len(H))
