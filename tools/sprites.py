import numpy as np, sys
from fighters import *; from poses import frames,ORDER
from PIL import Image
PX=37.5   # pixels per unit
W,HH=128,120; GX,GY=64,104   # anchor
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
ENV=[.42,.8,1.0, .92,.92,.92, .46,.46,.46, .55, .35, 10, 0, 0,0,0, .12]
def shade(name,p,shadow=False,scale=PX,w=W,h=HH,gx=GX,gy=GY,ss=5,flip=False):
    m=body(name,p);mats=np.zeros((16,8));mats[:,:3]=1;mats[:,5]=20
    mats[GL,4]=.45 if name in('OKORO','TOCK') else .1;mats[TO,4]=.4 if name=='TOCK' else .06;mats[HA,4]=.25;mats[SH,4]=.2
    half=h/2/scale;cy=(gy-h/2)/scale;cx=(w/2-gx)/scale
    cam=[0,cx,cy+.9,6, cx,cy,0, half,0]
    o=render(m,mats,cam,ENV,w,h,ss)
    a=o[:,:,3];mat=o[:,:,4].astype(int);sh=o[:,:,5];d=o[:,:,6]
    out=np.zeros((h,w),np.uint8);yy,xx=np.mgrid[:h,:w]
    th=BAY[yy%4,xx%4]
    for i in range(11):
        r=np.array(RAMP[name][i]);k=(mat==i)&(a>.42)
        lv=np.clip((sh-.22)/1.05,0,.999)*len(r)-.5
        q=np.floor(lv+.5+(th-.5)*.55).clip(0,len(r)-1).astype(int);out[k]=r[q[k]]
    # interior depth-step outlines for readability
    solid=a>.42
    nd=np.full_like(d,1e8);
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
        s=np.roll(np.where(solid,d,1e8),(dy,dx),(0,1)); nd=np.minimum(nd,s)
    out[solid&(d-nd>.09)]=1
    # silhouette: darken lower/right rim
    e=solid&(~np.roll(solid,-1,0)|~np.roll(solid,-1,1)|~np.roll(solid,1,1));dark=sh<.62;out[e&dark]=1
    if flip: out=out[:,::-1]
    return out
def rgb(ix,pal,bg=(60,70,90)):
    t=np.array([bg]+[tuple(c*85 for c in q) for q in pal],np.uint8);return t[ix]
if __name__=='__main__':
    names=sys.argv[1].split(',') if len(sys.argv)>1 else NAMES
    for n in names:
        F=frames(n);fs=[shade(n,q) for k in ORDER for q in F[k]]
        c=12;r=-(-len(fs)//c);S=np.zeros((r*HH,c*W),np.uint8)
        for i,f in enumerate(fs):S[i//c*HH:i//c*HH+HH,i%c*W:i%c*W+W]=f
        print(n,len(fs));Image.fromarray(rgb(S,CH[n]['pal'])).save(f'shots/sheet_{n}.png')
