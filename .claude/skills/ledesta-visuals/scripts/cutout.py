import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
def cut(src, dst, thr=232):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(np.int16)
    lum=a.mean(axis=2)
    light=lum>thr
    lab,n=ndimage.label(light)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(edge))
    # remove the soft ground shadow: light-grey pixels connected to bg below the feet
    fg=~bg
    fg=ndimage.binary_opening(fg,iterations=1)
    # keep largest components (figure + loose bits like sweat drops >40px)
    lab2,n2=ndimage.label(fg); sizes=ndimage.sum(fg,lab2,range(1,n2+1))
    keep=np.isin(lab2,[i+1 for i,s in enumerate(sizes) if s>40])
    alpha=Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    rgba=im.convert('RGBA'); rgba.putalpha(alpha)
    bbox=alpha.point(lambda v:255 if v>10 else 0).getbbox(); rgba=rgba.crop(bbox)
    rgba.save(dst); print(dst, rgba.size, bbox)
for s,d in [('p1b.png','P1'),('p2.png','P2'),('p3.png','P3'),('p4.png','P4'),('p5.png','P5'),('p6b.png','P6')]:
    cut(s,f'cut/{d}.png')
