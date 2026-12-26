"""Pasang langit malam (gradasi, awan, bintang, pijar bulan) di belakang render galeri transparan -> situs/aset/*.webp"""
import numpy as np, sys, os
from PIL import Image, ImageFilter
rng=np.random.default_rng(5); D=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'
BULAN=dict(kamboja=(.86,.16),lentera=(.10,.05),kolam=(.63,.30))
def awan(w,h):
    a=np.zeros((h,w))
    for k,g in ((3,.5),(7,.28),(15,.14),(31,.08)): a+=np.asarray(Image.fromarray((rng.random((k,k*2))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255*g
    return np.clip((a-.45)/.35,0,1)
for k in sys.argv[1:]:
    aw=st=None
    for q,g in (('redup',1.),('terang',1.25)):
        im=Image.open(f'{D}blender/detail/{k}-{q}.png').convert('RGBA'); w,h=im.size; f=np.asarray(im,float)/255
        if aw is None:
            aw=awan(w,h); st=np.zeros((h,w)); n=w*h//5200; st[rng.integers(0,h,n),rng.integers(0,w,n)]=rng.random(n)**2.2; st=np.asarray(Image.fromarray((st*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)),float)/255*3.5
        y,x=np.mgrid[0:h,0:w]; t=(y/h)[...,None]; c=np.array([.030,.060,.085])*(1-t)+np.array([.125,.215,.255])*t
        bx,by=BULAN[k]; d=np.hypot((x/w-bx),(y/h-by)*h/w)[...,None]; pij=np.exp(-d*5.2); c=c*(1-aw[...,None]*.25)+aw[...,None]*(np.array([.05,.075,.085])+np.array([.34,.19,.08])*pij)+np.array([.36,.19,.07])*pij**1.6
        c+=(st*(1-aw)*(1-t[...,0]))[...,None]*.9; o=np.clip(c*g,0,1)*(1-f[...,3:])+f[...,:3]*f[...,3:]; Image.fromarray((np.clip(o,0,1)*255).astype('uint8')).save(f'{D}situs/aset/{k}-{q}.webp',quality=85,method=6)
