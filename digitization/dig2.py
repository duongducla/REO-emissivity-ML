import numpy as np; from PIL import Image; from scipy import ndimage as ndi
def load(p):
    im=Image.open(p).convert('RGB'); hsv=np.asarray(im.convert('HSV')).astype(float)
    return np.asarray(im).astype(int), hsv[...,0]*360/255, hsv[...,1]/255, hsv[...,2]/255
def find(path, cal, box, series, r=4, excl=(), minarea=30):
    rgb,H,S,V=load(path); (p1,v1),(p2,v2)=cal; x0,x1,y0,y1=box; res={}
    yy,xx=np.mgrid[-r:r+1,-r:r+1]; disk=(xx**2+yy**2)<=r*r
    for name,f in series.items():
        m=f(H,S,V); mask=np.zeros_like(m); mask[y0:y1,x0:x1]=m[y0:y1,x0:x1]
        for a,b,c,d in excl: mask[c:d,a:b]=False
        lab,n=ndi.label(ndi.binary_opening(mask,structure=disk)); pts=[]
        for i in range(1,n+1):
            ys,xs=np.where(lab==i)
            if len(ys)>=minarea: pts.append((round(xs.mean()),round(v1+(ys.mean()-p1)*(v2-v1)/(p2-p1),3),len(ys)))
        res[name]=sorted(pts)
    return res
def hue(lo,hi,smin=0.35,vmin=0.3):
    if lo<hi: return lambda H,S,V:(H>=lo)&(H<=hi)&(S>=smin)&(V>=vmin)
    return lambda H,S,V:((H>=lo)|(H<=hi))&(S>=smin)&(V>=vmin)
def gray(vmax=0.5,smax=0.2): return lambda H,S,V:(S<=smax)&(V<=vmax)
