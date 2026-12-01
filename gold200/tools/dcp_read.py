"""dcp_read.py 1.0 - minimal DCP (DNG camera profile) reader for tools/make_ramp_dng.py.

A DCP is a TIFF-like file with an "IIRC" / "MMCR" header (Adobe DNG specification 1.6). Own implementation from the
specification; reads the color tags make_ramp_dng.py needs. No Adobe file is included in the repository.
Revisions: 1.0 2026-11-30 moved into the repository from the session workspace (unchanged code).
"""
import struct, numpy as np
TAGS = {50721:"ColorMatrix1",50722:"ColorMatrix2",50778:"CalibrationIlluminant1",50779:"CalibrationIlluminant2",
        50964:"ForwardMatrix1",50965:"ForwardMatrix2",50936:"ProfileName",50937:"ProfileHueSatMapDims",
        50938:"ProfileHueSatMapData1",50939:"ProfileHueSatMapData2",50940:"ProfileToneCurve",50941:"ProfileEmbedPolicy",
        50942:"ProfileCopyright",50981:"ProfileLookTableDims",50982:"ProfileLookTableData",51107:"ProfileHueSatMapEncoding",
        51108:"ProfileLookTableEncoding",51109:"BaselineExposureOffset",51110:"DefaultBlackRender",50932:"ProfileCalibrationSignature",
        50708:"UniqueCameraModel",52529:"CalibrationIlluminant3",52531:"ColorMatrix3",52532:"ForwardMatrix3",52537:"ProfileHueSatMapData3",
        52533:"IlluminantData1",52534:"IlluminantData2",52535:"IlluminantData3"}
SZ={1:1,2:1,3:2,4:4,5:8,6:1,7:1,8:2,9:4,10:8,11:4,12:8}
def read(path):
    b=open(path,"rb").read()
    e="<" if b[:2]==b"II" else ">"
    off=struct.unpack(e+"I",b[4:8])[0]; n=struct.unpack(e+"H",b[off:off+2])[0]; out={}
    for i in range(n):
        t,ty,cnt,vo=struct.unpack(e+"HHII",b[off+2+12*i:off+14+12*i])
        size=SZ[ty]*cnt; p=off+2+12*i+8 if size<=4 else vo; raw=b[p:p+size]
        if ty==2: v=raw.rstrip(b"\0").decode("latin1")
        elif ty==3: v=np.array(struct.unpack(e+"%dH"%cnt,raw))
        elif ty==4: v=np.array(struct.unpack(e+"%dI"%cnt,raw))
        elif ty==5: x=struct.unpack(e+"%dI"%(2*cnt),raw); v=np.array(x[0::2],float)/np.array(x[1::2])
        elif ty==10: x=struct.unpack(e+"%di"%(2*cnt),raw); v=np.array(x[0::2],float)/np.array(x[1::2])
        elif ty==11: v=np.array(struct.unpack(e+"%df"%cnt,raw))
        elif ty==12: v=np.array(struct.unpack(e+"%dd"%cnt,raw))
        else: v=raw
        out[TAGS.get(t,t)]=v
    return out
