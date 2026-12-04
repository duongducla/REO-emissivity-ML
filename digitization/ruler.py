# usage: ruler.py pdf page dpi x0 y0 x1 y1 out.png  (fractions of page)
import sys, subprocess, os, tempfile
TMP = os.path.join(tempfile.gettempdir(), 'rp')
from PIL import Image, ImageDraw
pdf,page,dpi=sys.argv[1],sys.argv[2],int(sys.argv[3]); x0,y0,x1,y1=map(float,sys.argv[4:8]); out=sys.argv[8]
subprocess.run(['pdftoppm','-f',page,'-l',page,'-r',str(dpi),'-png','-singlefile',pdf,TMP],check=True)
im=Image.open(TMP + '.png').convert('RGB'); W,H=im.size
c=im.crop((int(x0*W),int(y0*H),int(x1*W),int(y1*H))); c.save(out.replace('.png','_raw.png'))
d=ImageDraw.Draw(c); w,h=c.size
for y in range(0,h,25):
    d.line([(0,y),(8 if y%100 else 20,y)],fill=(0,160,255)); 
    if y%100==0: d.text((22,y-5),str(y),fill=(0,120,255))
for x in range(0,w,25):
    d.line([(x,h-1),(x,h-(8 if x%100 else 20))],fill=(0,160,255))
    if x%100==0: d.text((x+2,h-30),str(x),fill=(0,120,255))
c.save(out); print(c.size)
