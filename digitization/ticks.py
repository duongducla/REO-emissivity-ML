import sys, numpy as np; from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(int); h,w=im.shape
dark=im<100
cols=dark.sum(0); ax=int(np.argmax(cols[:w//3])); print('y-axis col',ax,cols[ax])
rows=dark.sum(1); bx=int(np.argmax(rows[h//2:]))+h//2; print('x-axis row',bx,rows[bx])
for side,rng in (('in',range(ax+2,ax+7)),('out',range(ax-6,ax-1))):
    r=[y for y in range(h) if all(dark[y,x] for x in rng)]
    print('ytick',side,r)
for side,rng in (('in',range(bx-6,bx-1)),('out',range(bx+2,bx+7))):
    c=[x for x in range(w) if all(dark[y,x] for y in rng)]
    print('xtick',side,c)
