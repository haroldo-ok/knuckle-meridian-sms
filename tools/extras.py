"""title screen, portraits, victory busts, big glyphs, font, sparks - all rendered from polygons"""
import numpy as np, glob, sys, math
from PIL import Image, ImageDraw, ImageFont
from mesh import *; from fighters import *; from fighters import P_; import poses
from quant import *
FN='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
import os
if not os.path.exists(FN): FN=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f][0]
def text3d(m,s,x,y,z,h,dep,mat,slant=.18,side=None,width=None):
    f=ImageFont.truetype(FN,64);b=f.getbbox(s);im=Image.new('L',(b[2]+8,80));ImageDraw.Draw(im).text((4-b[0],8-b[1]),s,255,font=f)
    a=np.array(im)>128;ys,xs=np.where(a);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];sc=h/a.shape[0];sx=sc if width is None else width/a.shape[1]
    x-=a.shape[1]*sx/2
    for r in range(a.shape[0]):
        d=np.diff(np.concatenate([[0],a[r].astype(int),[0]]));st=np.where(d==1)[0];en=np.where(d==-1)[0];y1=y+(a.shape[0]-r)*sc;y0=y1-sc;k=(y0-y)*slant
        for q,e in zip(st,en):
            p=lambda X,Y,Z:(x+X*sx+k,Y,Z)
            m.poly([p(q,y0,z),p(e,y0,z),p(e,y1,z),p(q,y1,z)],mat)
            sd=side if side is not None else mat
            up=r==0 or not a[r-1,q:e].all();dn=r==a.shape[0]-1 or not a[r+1,q:e].all()
            m.poly([p(q,y0,z-dep),p(q,y0,z),p(q,y1,z),p(q,y1,z-dep)],sd);m.poly([p(e,y0,z),p(e,y0,z-dep),p(e,y1,z-dep),p(e,y1,z)],sd)
            if up:m.poly([p(q,y1,z),p(e,y1,z),p(e,y1,z-dep),p(q,y1,z-dep)],sd)
            if dn:m.poly([p(q,y0,z-dep),p(e,y0,z-dep),p(e,y0,z),p(q,y0,z)],sd)
def rampcol(n,i,pal='pal'):
    r=RAMP[n][i];c=CH[n][pal][r[-2 if len(r)>2 else -1]-1];c2=CH[n][pal][r[-1]-1];return [(.35*a+.65*b)/3 for a,b in zip(c,c2)]
def title():
    s=Mesh();M=[];mt=lambda r,g,b,em=0,sp=0,sh=20:(M.append([r,g,b,em,sp,sh,0,0]),len(M)-1)[1]
    sky=[mt(*c,em=1) for c in((.75,.22,.28),(.55,.14,.34),(.33,.10,.36),(.16,.07,.30),(.05,.04,.18),(.0,.0,.10))]
    for i,q in enumerate(sky): s.poly([(-40,-16+i*5,-30),(40,-16+i*5,-30),(40,-16+(i+1)*5,-30),(-40,-16+(i+1)*5,-30)],q)
    sea=mt(.05,.20,.50,sp=.6);land=mt(.12,.45,.28);ln=mt(1,.8,.25,em=.9);g2=mt(.10,.32,.62)
    # low-poly globe with one blazing meridian
    c=np.array([0,-3.0,-6]);R=5.6;s.ball(c,R,sea,n=36,k=22)
    rr=np.random.RandomState(8)
    for _ in range(9):
        la,lo=rr.uniform(-.1,1.1),rr.uniform(.3,2.8);n=9;pts=[]
        for i in range(n):
            q=i*2*math.pi/n;a=la+math.sin(q)*rr.uniform(.12,.28);b=lo+math.cos(q)*rr.uniform(.14,.36);pts.append(c+(R+.05)*np.array([math.cos(a)*math.cos(b),math.sin(a),math.cos(a)*math.sin(b)]))
        cc=nrm(np.mean(pts,0)-c)*(R+.12)+c
        for i in range(n): s.poly([cc,pts[i],pts[(i+1)%n]],land)
    for lo in np.radians(np.arange(0,181,22.5)):
        for a in np.radians(np.arange(-20,90,7)):
            f=lambda a:c+(R+.03)*np.array([math.cos(a)*math.cos(lo),math.sin(a),math.cos(a)*math.sin(lo)])
            hot=abs(lo-math.pi/2)<.01;t=.11 if hot else .03;s.tube(f(a),f(a+math.radians(7)),[(0,t,t),(1,t,t)],ln if hot else g2,n=5)
    f1=mt(1.,.92,.55,sp=.3);s1=mt(.80,.30,.05);f2=mt(.92,.96,1.,sp=.3);s2=mt(.22,.30,.62)
    text3d(s,'KNUCKLE',-.15,2.15,1,1.25,.7,f1,side=s1,width=6.3);text3d(s,'MERIDIAN',-.15,.62,1.2,1.15,.7,f2,side=s2,width=6.6)
    cam=[1,-.5,.2,10,0,.75,0,.335,0]
    a=render(s,M,cam,[-.5,.8,.9,.85,.8,.75,.35,.35,.45,.1,1,5,0,0,0,0,.05],256,192,5)
    img=prep(a[:,:,:3]);
    # two fighters in 3D facing off in front of the globe
    for n,fr,gx,fl in(('OKORO','heavy',58,0),('SUNE','idle',200,1)):
        i,al=rgbf(n,poses.frames(n)[fr][1 if fr=='heavy' else 0],50,128,128,60,122)
        if fl:i,al=i[:,::-1],al[:,::-1]
        x0=gx-(60 if not fl else 68);y0=184-122
        for yy in range(128):
            for xx in range(128):
                X,Y=x0+xx,y0+yy
                if 0<=X<256 and Y<192 and al[yy,xx]>.4 : img[Y,X]=i[yy,xx]
    return img
def rgbf(n,p,sc,w,h,gx,gy,sun=(.42,.8,1.0),pal='pal'):
    m=body(n,p);mats=np.zeros((16,8));
    for i in range(11): mats[i,:3]=rampcol(n,i,pal);mats[i,4]=.12;mats[i,5]=18
    mats[EY,:3]=.03;mats[VI,3]=.7;
    if n=='OKORO': mats[HA2,:3]=.08
    if n=='TOCK': mats[HA2,:3]=.02
    if n=='TOCK': mats[GL,4]=mats[HA,4]=mats[TO,4]=.6
    half=h/2/sc;cy=(gy-h/2)/sc;cx=(w/2-gx)/sc
    o=render(m,mats,[0,cx,cy+.7,6,cx,cy,0,half,0],[*sun,.85,.82,.78,.40,.40,.48,.5,.35,12,0,0,0,0,.1],w,h,5)
    return prep(o[:,:,:3],.8,1.25),o[:,:,3]
def bust(n,sc,w,h,ex=.0,ey=0):
    p=dict(poses.frames(n)['win'][0]);p['hyaw']=48;p['yaw']=62;p['lh']=(.34,-.34,-.1);p['rh']=(.24,-.42,.2);p['head']=0;H=CH[n]['h']
    i,al=rgbf(n,p,sc,w,h,w/2-(.02+ex)*sc,h/2+(1.42*H+ey)*sc);return i,al
def compose(i,al,c0,c1):
    h,w=al.shape;t=np.linspace(0,1,h)[:,None,None];bg=np.array(c0)*(1-t)+np.array(c1)*t;bg=np.broadcast_to(bg,(h,w,3));a=al[:,:,None];return i*a+bg*(1-a)
BGC=dict(BRAM=((60,40,110),(190,90,90)),NAIRA=((30,90,170),(170,230,255)),OKORO=((90,20,50),(250,140,40)),SUNE=((10,20,60),(20,130,120)),PIPER=((30,10,60),(150,60,150)),TOCK=((50,30,40),(150,90,40)))
def glyph(ch,sz=16):
    f=ImageFont.truetype(FN,60);im=Image.new('L',(64,64));b=f.getbbox(ch)
    big=Image.new('L',(max(b[2]-b[0],1),max(b[3]-b[1],1)));ImageDraw.Draw(big).text((-b[0],-b[1]),ch,255,font=f)
    asc=f.getbbox('H');hh=asc[3]-asc[1]
    if ch in '.':big=big.resize((16,14));im.paste(big,(22,46))
    elif ch in "I1!":im.paste(big.resize((26 if ch!='!' else 16,56)),(19 if ch!='!' else 24,3))
    else:im.paste(big.resize((54,56)),(4,3))
    a=np.array(im.resize((16,16),Image.BOX))>120
    o=np.zeros((16,16),int);sh=np.roll(a,(1,1),(0,1));o[sh]=3;yy=np.arange(16)[:,None]
    o[a]=np.where(yy<7,1,2).repeat(16,1)[a];return o
FC="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.!-?>/"
F8={}
def font8():
    # original 7x7 bold pixel face
    src="""A.111..11.11.11.11.1111111.11.11.11.11.
"""
    out=[]
    for ch in FC:
        f=ImageFont.truetype(FN,8) if 0 else None
        out.append(BIT[ch])
    return out
raw="""
A:0011100 0110110 1100011 1111111 1100011 1100011 1100011
B:1111110 1100011 1100011 1111110 1100011 1100011 1111110
C:0011110 0110011 1100000 1100000 1100000 0110011 0011110
D:1111100 1100110 1100011 1100011 1100011 1100110 1111100
E:1111111 1100000 1100000 1111110 1100000 1100000 1111111
F:1111111 1100000 1100000 1111110 1100000 1100000 1100000
G:0011111 0110000 1100000 1100111 1100011 0110011 0011111
H:1100011 1100011 1100011 1111111 1100011 1100011 1100011
I:0111111 0001100 0001100 0001100 0001100 0001100 0111111
J:0011111 0000110 0000110 0000110 0000110 1100110 0111100
K:1100011 1100110 1101100 1111000 1111100 1101110 1100111
L:0110000 0110000 0110000 0110000 0110000 0110000 0111111
M:1100011 1110111 1111111 1111111 1101011 1100011 1100011
N:1100011 1110011 1111011 1111111 1101111 1100111 1100011
O:0111110 1100011 1100011 1100011 1100011 1100011 0111110
P:1111110 1100011 1100011 1100011 1111110 1100000 1100000
Q:0111110 1100011 1100011 1100011 1101111 1100110 0111101
R:1111110 1100011 1100011 1100111 1111100 1101110 1100111
S:0111100 1100110 1100000 0111110 0000011 1100011 0111110
T:0111111 0001100 0001100 0001100 0001100 0001100 0001100
U:1100011 1100011 1100011 1100011 1100011 1100011 0111110
V:1100011 1100011 1100011 1110111 0111110 0011100 0001000
W:1100011 1100011 1101011 1111111 1111111 1110111 1100011
X:1100011 1110111 0111110 0011100 0111110 1110111 1100011
Y:0110011 0110011 0110011 0011110 0001100 0001100 0001100
Z:1111111 0000111 0001110 0011100 0111000 1110000 1111111
0:0011100 0100110 1100011 1100011 1100011 0110010 0011100
1:0001100 0011100 0001100 0001100 0001100 0001100 0111111
2:0111110 1100011 0000111 0011110 0111100 1110000 1111111
3:0111111 0000110 0001100 0011110 0000011 1100011 0111110
4:0001110 0011110 0110110 1100110 1111111 0000110 0000110
5:1111110 1100000 1111110 0000011 0000011 1100011 0111110
6:0011110 0110000 1100000 1111110 1100011 1100011 0111110
7:1111111 1100011 0000110 0001100 0011000 0011000 0011000
8:0111100 1100010 1110010 0111100 1001111 1000011 0111110
9:0111110 1100011 1100011 0111111 0000011 0000110 0111100
.:0000000 0000000 0000000 0000000 0000000 0011000 0011000
!:0011000 0011000 0011000 0011000 0011000 0000000 0011000
-:0000000 0000000 0000000 0111110 0000000 0000000 0000000
?:0111110 1100011 0000111 0011110 0011000 0000000 0011000
>:0110000 0111000 0111100 0111110 0111100 0111000 0110000
/:0000011 0000110 0001100 0011000 0110000 1100000 0000000
"""
BIT={l[0]:np.array([[int(c) for c in r] for r in l[2:].split()]) for l in raw.strip().split('\n')}
def fonttiles():
    o=[np.zeros((8,8),int)]
    for ch in FC: t=np.zeros((8,8),int);t[:7,:7]=BIT[ch];o.append(t)
    return o   # tile 0 blank(black), then FC
def bars():
    o=[]
    for k in range(9):
        t=np.zeros((8,8),int);t[0]=t[7]=1
        for y in range(1,7):
            for x in range(8): t[y,x]=(1 if y==1 else 2) if x>=8-k else (3 if y in(3,4,5,6) else 0)
        o.append(t)
    e=np.zeros((8,8),int);e[:,7]=1;e[0,7]=e[7,7]=0;o.append(e)
    for full in(0,1):
        t=np.zeros((8,8),int)
        for y in range(8):
            for x in range(8):
                d=abs(x-3.5)+abs(y-3.5)
                if d<4: t[y,x]=1
                if d<3: t[y,x]=2 if full else 0
        o.append(t)
    return o
def sparks():
    out=[]
    for rad,inner,n,hollow in((.75,.42,8,0),(1.05,.55,8,.3),(.62,.5,12,.25),(1.0,.9,16,.6)):
        m=Mesh();pts=[]
        for i in range(n*2):
            a=i*math.pi/n+.2;r=rad*(1 if i%4==0 else .8) if i%2==0 else inner if hollow<.5 else rad*.86;pts.append((r*math.cos(a),r*math.sin(a),0))
        for i in range(n*2): m.poly([(0,0,.25),pts[i],pts[(i+1)%(n*2)]],0)
        o=render(m,[[1,1,1,0,0,20,0,0]],[0,0,0,6,0,0,0,1,0],[.2,.4,1,.8,.8,.8,.3,.3,.3,0,1,0,0,0,0,0,0],16,16,5);a=o[:,:,3]>.45
        yy,xx=np.mgrid[:16,:16];a&=np.hypot(xx-7.5,yy-7.5)/8>=hollow;out.append(a.astype(int)*8)
    return out
if __name__=='__main__':
    t=title();pal=pick(t,FIX);ix=dither(t,pal);T,m=vq(ix,pal,392);np.savez('build/title.npz',pal=pal,T=T,m=m)
    a=show(T,m,pal,32)
    P=[compose(*bust(n,120,40,48,ey=.02),*BGC[n]) for n in NAMES];al=np.concatenate(P,1);pal=pick(al,FIX);ix=dither(al,pal)
    np.savez('build/port.npz',pal=pal,T=tiles(ix),ix=ix);b=SMS[pal][ix].astype(np.uint8)
    S=Image.new('RGB',(256+400,192+48+16+136));S.paste(Image.fromarray(a),(0,0));S.paste(Image.fromarray(b),(0,192))
    for i,n in enumerate(NAMES):
        al=compose(*bust(n,215,128,136,ey=-.08),*BGC[n]);pal=pick(al,FIX);ix=dither(al,pal);T,m=vq(ix,pal,205);np.savez(f'build/bust_{n}.npz',pal=pal,T=T,m=m)
        S.paste(Image.fromarray(show(T,m,pal,16)),(260+(i%3)*130,(i//3)*138))
    c=np.concatenate([glyph(x) for x in 'ROUND123FIGHT!K.O.'],1);S.paste(Image.fromarray(SMS[FIX][c].astype(np.uint8)),(0,244))
    c=np.concatenate(fonttiles()+bars(),1);S.paste(Image.fromarray(SMS[FIX][c].astype(np.uint8)),(0,262))
    c=np.concatenate(sparks(),1);S.paste(Image.fromarray((c*31).astype(np.uint8)),(0,280))
    S.resize((1312,784),0).save('shots/x.png')
