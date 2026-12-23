"""Six original arenas along one meridian: polygon scenes -> 320x176 prerender -> 16 colour tiles"""
import numpy as np, math, sys, random
from mesh import *
from PIL import Image
W,H=320,176
class Sc(Mesh):
    def __init__(s): super().__init__();s.mats=[];s.pl=[]
    def mat(s,r,g,b,em=0,sp=0,sh=20): s.mats.append([r,g,b,em,sp,sh,0,0]);return len(s.mats)-1
    def sky(s,cols,z=-70,y0=-6,y1=34):
        n=len(cols)
        for i,c in enumerate(cols):
            m=s.mat(*c,em=1);a=y0+(y1-y0)*i/n;b=y0+(y1-y0)*(i+1)/n
            s.poly([(-90,a,z),(90,a,z),(90,b,z),(-90,b,z)],m)
    def cyl(s,x,z,y0,y1,r0,r1,m,n=12,smooth=True): s.tube((x,y0,z),(x,y1,z),[(0,r0,r0),(1,r1,r1)],m,n=n,smooth=smooth)
    def floor(s,mats,step,x0,x1,z0,z1,y=0,gap=0,rnd=None,brick=False):
        r=rnd or random.Random(1);j=0;z=z0
        while z<z1-1e-6:
            x=x0-(step[0]/2 if brick and j%2 else 0);i=0
            while x<x1:
                m=mats[(i+j)%len(mats)] if not rnd else r.choice(mats)
                s.poly([(x,y,z+step[1]-gap),(x+step[0]-gap,y,z+step[1]-gap),(x+step[0]-gap,y,z),(x,y,z)],m);x+=step[0];i+=1
            z+=step[1];j+=1
CAM=[1,0,2.1,8.0,0,1.66,0,.293,0]
def go(s,sun,sc,am,fog=0,fc=(0,0,0),soft=.05,ss=5,ao=6):
    e=[*sun,*sc,*am,.05,1.6,ao,fog,*fc,soft]
    o=render(s,s.mats,CAM,e,W,H,ss,s.pl);return o[:,:,:3]
def canal():
    s=Sc();r=random.Random(4)
    s.sky([(1.,.62,.30),(1.,.62,.30),(1.,.50,.32),(.85,.38,.42),(.60,.30,.50),(.34,.22,.50),(.2,.16,.42),(.2,.16,.42)],y0=0,y1=26)
    st=[s.mat(.56,.50,.50)];dk=s.mat(.10,.09,.16)
    s.floor([dk],(30,30),-15,15,-4,8,y=-.02);s.floor(st,(2.4,1.1),-12,12,-3.1,3.6,gap=.08,rnd=r,brick=True)
    wa=s.mat(.10,.20,.42,sp=.9,sh=8);s.floor([wa],(80,60),-40,40,-30,-4.4,y=-.9)
    cp=s.mat(.62,.56,.52);s.box((-12,-1.4,-3.9),(-1.9,.18,-3.1),cp);s.box((1.9,-1.4,-3.9),(12,.18,-3.1),cp)
    wd=s.mat(.42,.24,.12);wd2=s.mat(.32,.17,.09);wh=s.mat(.95,.92,.85)
    # lock gate
    for x in np.arange(-1.9,1.9,.38): s.box((x,-1.5,-3.8),(x+.34,.62,-3.6),wd if int(x*10)%2 else wd2)
    s.box((-2.1,.62,-3.9),(2.1,.76,-3.5),wh)
    for q in(-1,1): s.box((min(q*.2,q*4.6),.95,-3.75),(max(q*.2,q*4.6),1.13,-3.55),wh);s.cyl(q*2.1,-3.65,0,1.2,.13,.13,wd2)
    # bollards + rope
    bk=s.mat(.10,.10,.13,sp=.6)
    for x in(-3.4,-5.4,3.4,5.4): s.cyl(x,-3.3,.15,.62,.14,.12,bk);s.ball((x,.66,-3.3),(.19,.1,.19),bk,k=6)
    # houses
    cols=[(.60,.20,.14),(.30,.32,.44),(.66,.42,.20),(.44,.14,.18),(.24,.36,.36),(.60,.30,.16),(.52,.48,.42)]
    win=s.mat(1.,.86,.40,em=1);wn=s.mat(.12,.14,.26,sp=.7);roof=s.mat(.24,.14,.16)
    x=-16.
    i=0
    while x<16:
        w=r.choice((2.2,2.5,2.8));h=r.choice((4.2,4.8,5.4));z=-13.5;m=s.mat(*cols[i%7]);i+=1
        s.box((x,-.6,z-3),(x+w-.06,h,z),m)
        g=i%3;c=x+w/2
        if g==0: s.poly([(x,h,z),(x+w-.06,h,z),(c,h+1.5,z)],m)
        elif g==1:
            for k in range(4): s.box((x+k*w/9,h+k*.36,z-.3),(x+w-.06-k*w/9,h+(k+1)*.36,z),m)
        else: s.box((x+.5,h,z-.3),(x+w-.56,h+.9,z),m);s.box((x+.35,h+.9,z-.35),(x+w-.41,h+1.05,z+.06),wh)
        s.box((x,h-.06,z-.1),(x+w-.06,h+.07,z+.1),wh)
        for yy in np.arange(.9,h-.5,1.15):
            for xx in(x+.35,x+w-.95):
                s.box((xx-.07,yy-.07,z),(xx+.62,yy+.77,z+.04),wh);s.box((xx,yy,z),(xx+.55,yy+.7,z+.07),win if r.random()<.45 else wn)
        x+=w
    s.box((-30,-1,-13.6),(30,-.35,-10.5),cp)
    # lamp posts
    for x in(-4.4,4.4):
        s.cyl(x,-3.4,0,3.0,.06,.045,bk);s.cyl(x,-3.4,3.0,3.45,.12,.2,s.mat(1,.9,.5,em=1.2),n=6);s.cyl(x,-3.4,3.45,3.65,.24,.03,bk,n=6);s.pl.append((x,3.2,-2.9,1.5,1.1,.5,1.7))
    return go(s,(-.7,.55,.5),(.75,.5,.36),(.42,.38,.52),.006,(.9,.5,.4))
def glacier():
    s=Sc();r=random.Random(9)
    s.sky([(.86,.95,1.)]*2+[(.66,.86,1.),(.48,.74,1.),(.32,.58,.95),(.22,.44,.85),(.16,.34,.75)],y0=-5,y1=28)
    sn=[s.mat(.90,.94,1.),s.mat(.84,.90,1.),s.mat(.80,.88,1.)];ic=s.mat(.45,.75,.95,sp=.8,sh=30);rk=s.mat(.34,.34,.46);
    s.floor([sn[0]],(120,52),-60,60,-48,4)
    for k in range(9):   # packed ice slabs
        x=-6.3+k*1.45;z=-1.9;q=[(x+r.uniform(-.1,.1),.01,z+4.6),(x+1.3,.01,z+4.6),(x+1.2+r.uniform(-.1,.1),.01,z),(x+.05,.01,z)]
        s.poly(q,sn[1+k%2])
    s.poly([(-9,.02,-2.0),(9,.02,-2.0),(9,.02,-2.16),(-9,.02,-2.16)],ic)
    def peak(x,z,h,w,seed):
        q=random.Random(seed);n=9;base=[(x+math.cos(a)*w*q.uniform(.8,1.2),-.5,z+math.sin(a)*w*.8) for a in np.arange(n)*2*math.pi/n]
        mid=[(x+math.cos(a)*w*.42*q.uniform(.6,1.4),h*q.uniform(.42,.66),z+math.sin(a)*w*.38) for a in np.arange(n)*2*math.pi/n];tp=(x+q.uniform(-.3,.3),h,z)
        for i in range(n):
            j=(i+1)%n;s.poly([base[j],base[i],mid[i]],rk);s.poly([base[j],mid[i],mid[j]],rk if q.random()<.6 else sn[2]);s.poly([mid[j],mid[i],tp],sn[0])
    for i,(x,z,h,w) in enumerate([(-19,-42,15,10),(-7,-48,19,11),(6,-44,14,9),(17,-46,20,12),(29,-42,13,9),(-31,-44,16,10),(0,-34,7,7),(-13,-30,6,6),(13,-31,6.5,6)]): peak(x,z,h,w,i+3)
    # serac blocks
    for k in range(16):
        x=-13+k*1.75+r.uniform(-.4,.4)
        h=r.uniform(.7,2.4)*(.6 if abs(x)<3 else 1.1);w=r.uniform(.6,1.1);z=-9-r.uniform(0,2);M=Ry(r.uniform(-30,30))
        s.box((-w,-.2,-w),(w,h,w),ic if k%3 else sn[1],M=M,o=(x,0,z),top=sn[0],taper=r.uniform(.5,.9))
    # dome tents
    for x,c in((-4.7,(.95,.42,.10)),(4.9,(.85,.15,.25))):
        a=s.mat(*c);b=s.mat(c[0]*.6,c[1]*.6,c[2]*.6);cc=(x,0,-4.6);g=[]
        for la in np.radians([0,25,50,72,90]): g.append([(x+math.cos(la)*1.25*math.cos(t),math.sin(la)*1.35,-4.6+math.cos(la)*1.1*math.sin(t)) for t in np.arange(12)*2*math.pi/12])
        s.grid(g,a,smooth=False,caps=False);s.poly([(x-.4,0,-3.42),(x+.4,0,-3.42),(x,.92,-3.75)],b)
    # flag line
    pol=s.mat(.35,.22,.14);fl=[s.mat(.95,.2,.15),s.mat(1,.8,.1),s.mat(.1,.45,.8),s.mat(.1,.65,.4)]
    for x in(-2.9,0,2.9): s.cyl(x,-4.2,0,2.3,.045,.04,pol,n=6)
    for k in range(18):
        x=-2.9+k*5.8/18+.08;t=((x+2.9)%2.9)/2.9;y=2.25-math.sin(t*math.pi)*.35;s.poly([(x,y,-4.2),(x+.26,y,-4.2),(x+.13,y-.34,-4.2)],fl[k%4])
    return go(s,(-.6,.7,.45),(.85,.8,.7),(.34,.42,.60),.007,(.72,.88,1.))
def Ry(a):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[c,0,-q],[0,1,0],[q,0,c]])
def shipyard():
    s=Sc();r=random.Random(2)
    s.sky([(1.,.80,.36),(1.,.70,.28),(1.,.52,.18),(.95,.36,.16),(.75,.24,.2),(.5,.16,.24),(.32,.12,.26)],y0=-5,y1=25)
    pl=[s.mat(.42,.40,.42,sp=.3),s.mat(.36,.35,.38,sp=.3),s.mat(.48,.44,.44,sp=.3)]
    s.floor([s.mat(.12,.10,.12)],(60,30),-30,30,-22,6,y=-.02);s.floor(pl,(1.9,1.25),-12,12,-4.2,4,gap=.045,rnd=r)
    yl=s.mat(.95,.72,.08);bl=s.mat(.10,.09,.10)
    for k in range(26): s.poly([(-9.1+k*.7,.006,-1.95),(-8.75+k*.7,.006,-1.95),(-8.55+k*.7,.006,-2.25),(-8.9+k*.7,.006,-2.25)],yl)
    # hull : big bow section in dry dock
    hu=s.mat(.62,.13,.10);hu2=s.mat(.16,.20,.30);wt=s.mat(.86,.82,.74);g=[]
    def hullx(t,y): return -9.5+t*13.5+(y*.42 if t>.99 else y*.30*t**3)
    for part,(y0,y1),m in(('a',(.4,2.6),hu),('b',(2.6,2.85),wt),('c',(2.85,5.4),hu2)):
        g=[]
        for y in np.linspace(y0,y1,4): g.append([(hullx(t,y),y,-9.6-(1-math.sqrt(max(0,1-t**3)))*-0-3.2*t**2.2*(1.25-y/7)) for t in np.linspace(0,1,16)])
        s.grid(g,m,closed=False)
    for t in np.linspace(.12,.8,6): s.ball((hullx(t,4.3),4.3,-9.45-3.2*t**2.2*.63),(.2,.2,.08),s.mat(1,.86,.45,em=1),k=6)
    for t in np.linspace(.05,.9,14):
        x=hullx(t,5.4);z=-9.6-3.2*t**2.2*.48;s.box((x-.03,5.4,z),(x+.03,5.95,z+.05),wt)
    s.box((-8.5,5.4,-15),(-3.5,7.4,-12),wt);s.box((-7.6,7.4,-14.5),(-5.2,8.4,-13),wt);s.cyl(-4.6,-13.5,7.3,9.5,.55,.5,hu)
    for x in np.arange(-9,4,1.5): s.box((x,0,-10.6),(x+.45,.5,-9.6),s.mat(.35,.2,.1))
    # gantry crane
    cr=s.mat(.92,.50,.06)
    for x in(6.2,10.4):
        for z in(-13,): s.box((x-.2,0,z-.2),(x+.2,8.6,z+.2),cr)
    for y in(2.4,5.2): s.box((6.2,y,-13.1),(10.4,y+.2,-12.9),cr)
    for a,b in(((6.2,.3),(10.4,2.4)),((10.4,2.6),(6.2,5.2)),((6.2,5.4),(10.4,8.4))): s.tube((a[0],a[1],-13),(b[0],b[1],-13),[(0,.09,.09),(1,.09,.09)],cr,n=5)
    s.box((-1.5,8.6,-13.4),(13,9.2,-12.6),cr);s.box((6.8,9.2,-13.4),(8.6,10.2,-12.6),cr);s.tube((1.5,8.6,-13),(1.5,6.4,-13),[(0,.05,.05),(1,.05,.05)],bl,n=5);s.box((1.1,5.9,-13.2),(1.9,6.4,-12.8),yl)
    # far cranes
    fr=s.mat(.42,.18,.20)
    for x in(-26,-18,19,27): s.box((x-.4,0,-50),(x+.4,14,-49),fr);s.tube((x-3,12,-50),(x+7,17,-50),[(0,.4,.4),(1,.2,.2)],fr,n=5)
    # foreground props: barrels, crates, cable drum
    bb=[s.mat(.12,.34,.50,sp=.4),s.mat(.75,.22,.08,sp=.4)]
    for i,(x,z) in enumerate(((-5.3,-3.7),(-4.6,-4.1),(5.6,-3.9))):
        s.cyl(x,z,0,1.0,.34,.34,bb[i%2]);s.cyl(x,z,.3,.36,.37,.37,bl);s.cyl(x,z,.66,.72,.37,.37,bl)
    s.box((3.7,0,-4.5),(4.8,.95,-3.6),s.mat(.52,.33,.16));s.box((3.95,.95,-4.35),(4.6,1.5,-3.8),s.mat(.45,.28,.13))
    s.pl.append((-1,.6,-8.6,1.6,1.8,2.2,1.2));s.ball((-1,.55,-9.3),(.18,.18,.1),s.mat(.8,1,1,em=1.6),k=6)
    return go(s,(.75,.42,.55),(.95,.62,.36),(.40,.32,.40),.006,(1.,.55,.25))
def hall():
    s=Sc();r=random.Random(7)
    s.sky([(.05,.10,.24)]*8,y0=0,y1=28)
    # aurora ribbons
    for off,c,z in((0,(.10,.85,.45),-60),(3,(.15,.55,.75),-62),(6,(.55,.20,.70),-64)):
        for k in range(40):
            x=-34+k*1.75;b=11+3*math.sin(k*.33+off)+off*.8;hgt=5+2*math.sin(k*.7+off);e=.55+.45*math.sin(k*.9+off)
            for q in range(3): f=(1-q/3)*e;m=s.mat(c[0]*f+.03,c[1]*f+.08,c[2]*f+.2,em=1) if len(s.mats)<50 else 8+(k*3+q)%40;s.poly([(x,b+q*hgt/3,z),(x+1.76,b+q*hgt/3,z),(x+1.76,b+(q+1)*hgt/3,z),(x,b+(q+1)*hgt/3,z)],m)
    sn=s.mat(.62,.72,.92);s.floor([sn],(90,50),-45,45,-56,-3.6,y=-.05)
    w1=[s.mat(.46,.28,.16),s.mat(.40,.23,.13),s.mat(.52,.33,.19)];wd=s.mat(.30,.16,.10);wk=s.mat(.20,.10,.08)
    for i,x in enumerate(np.arange(-10,10,.62)): s.poly([(x,0,4),(x+.58,0,4),(x+.58,0,-3.4),(x,0,-3.4)],w1[r.randrange(3)])
    s.floor([wk],(30,30),-15,15,-3.5,5,y=-.03)
    # carved hall behind (stepped gables)
    def gable(x,z,w,h,m): s.poly([(x-w,h,z),(x+w,h,z),(x,h+w*1.25,z)],m)
    rf=s.mat(.24,.15,.16);lit=s.mat(1.,.72,.26,em=1)
    for lv,(w,h0,h1,z) in enumerate(((3.6,0,2.5,-13),(2.4,3.2,5.0,-14.5),(1.3,6.4,7.8,-15.5))):
        s.box((-w,h0,z-3),(w,h1,z),wd);
        s.poly([(-w-.6,h1-.25,z+.5),(-w-.6,h1-.25,z-3),(0,h1+w*.62,z-3),(0,h1+w*.62,z+.5)],rf);s.poly([(w+.6,h1-.25,z+.5),(0,h1+w*.62,z+.5),(0,h1+w*.62,z-3),(w+.6,h1-.25,z-3)],rf)
        s.poly([(-w,h1,z),(w,h1,z),(0,h1+w*.58,z)],w1[1])
        for x in np.arange(-w+.3,w,.75): s.box((x,h0,z),(x+.12,h1,z+.08),wk)
        for q in(-1,1): s.tube((q*(w+.6),h1-.25,z+.5),(q*(w+1.0),h1+.5,z+.55),[(0,.12,.12),(1,.03,.03)],w1[2],n=6)
    s.cyl(0,-15.6,8.4,10.8,.35,.02,rf,n=6)
    s.box((-.7,0,-13),(.7,1.9,-12.9),lit);s.box((-.06,0,-12.95),(.06,1.9,-12.85),wk)
    for x in(-2.7,-1.7,1.35,2.35): s.box((x,.9,-13),(x+.45,1.7,-12.88),lit)
    # firs
    fg=s.mat(.08,.22,.22);fg2=s.mat(.70,.80,.95)
    for k in range(22):
        x=-24+k*2.3+r.uniform(-.6,.6)
        if abs(x)<4.6: continue
        h=r.uniform(4,7.5);z=-18-r.uniform(0,8)
        for q in range(3): s.cyl(x,z,h*(.12+q*.25),h*(.55+q*.225),h*(.26-.06*q),.02,fg,n=7,smooth=False);
    # railing posts w/ torches
    for x in(-6.6,-4.4,-2.2,2.2,4.4,6.6): s.box((x-.11,0,-3.4),(x+.11,1.15,-3.18),w1[0]);s.cyl(x,-3.29,1.15,1.5,.15,.03,wk,n=6)
    for a,b in((-9,-2.2),(2.2,9)):
        for y in(.45,.9): s.box((a,y,-3.33),(b,y+.12,-3.25),w1[2])
    fi=s.mat(1.,.85,.35,em=1.3);f2=s.mat(1.,.45,.10,em=1.1)
    for x in(-3.3,3.3):
        s.cyl(x,-3.0,0,1.5,.07,.07,wk,n=6);s.cyl(x,-3.0,1.4,1.7,.12,.28,wk,n=8);s.cyl(x,-3.0,1.65,2.35,.24,.02,f2,n=7);s.cyl(x,-2.9,1.65,2.05,.14,.02,fi,n=7);s.pl.append((x,2.1,-2.4,2.0,1.15,.45,2.0))
    return go(s,(.3,.8,.5),(.22,.36,.50),(.22,.26,.44),0,(0,0,0))
def rink():
    s=Sc();r=random.Random(5)
    bg=s.mat(.10,.06,.20);s.sky([(.07,.04,.16)]*2,z=-30,y0=-3,y1=20)
    a=s.mat(.55,.30,.62,sp=.5,sh=30);b=s.mat(.42,.24,.56,sp=.5,sh=30);s.floor([a,b],(1.25,1.25),-20,20,-7.5,4,rnd=None)
    ln=s.mat(.1,.95,.9,em=.8);s.box((-20,.0,-2.35),(20,.012,-2.15),ln);
    wl=s.mat(.9,.88,.95);rd=s.mat(.95,.15,.45,em=.5)
    s.box((-20,0,-7.9),(20,1.0,-7.6),wl);s.box((-20,1.0,-8),(20,1.14,-7.5),rd);s.box((-20,.3,-7.6),(20,.45,-7.55),s.mat(.1,.3,.8))
    # stands with a polygon crowd
    st=s.mat(.20,.16,.34);cc=[s.mat(*q) for q in((.85,.35,.2),(.2,.6,.75),(.9,.75,.2),(.35,.75,.35),(.75,.3,.65),(.8,.8,.85))];sk=[s.mat(.85,.6,.42),s.mat(.45,.28,.2),s.mat(.7,.45,.3)]
    for k in range(4):
        y=.5+k*.75;z=-9.2-k*1.3;s.box((-22,y-1.5,z-1.3),(22,y,z),st)
        for i in range(26):
            x=-15+i*1.2+(k%2)*.6+r.uniform(-.1,.1);m=r.choice(cc);up=r.random()<.3
            s.box((x-.24,y,z-.7),(x+.24,y+.62,z-.4),m,taper=.8);s.ball((x,y+.82,z-.55),(.19,.22,.19),r.choice(sk),n=8,k=5)
            if up: s.box((x-.36,y+.5,z-.6),(x-.24,y+1.15,z-.48),m);s.box((x+.24,y+.5,z-.6),(x+.36,y+1.15,z-.48),m)
    # neon sign: a skate wheel with wings and zigzag
    pk=s.mat(1.,.25,.65,em=1.3);cy=s.mat(.2,1.,.95,em=1.2);yw=s.mat(1.,.9,.3,em=1.2)
    pan=s.mat(.12,.08,.24);s.box((-6.4,5.0,-13.6),(6.4,8.0,-13.3),pan)
    def ring(x,y,z,R,t,m,n=16):
        for i in range(n): q0,q1=i*2*math.pi/n,(i+1)*2*math.pi/n;s.tube((x+R*math.cos(q0),y+R*math.sin(q0),z),(x+R*math.cos(q1),y+R*math.sin(q1),z),[(0,t,t),(1,t,t)],m,n=5)
    ring(0,6.55,-13.1,1.25,.11,pk);ring(0,6.55,-13.1,.72,.09,yw,12);ring(0,6.55,-13.1,.3,.09,cy,8)
    for q in(-1,1):
        for k in range(3):
            pts=[(q*(1.9+i*.75),7.15-k*.62+(.18 if i%2 else -.18)-abs(i)*.02) for i in range(6-k)]
            for u,v2 in zip(pts,pts[1:]): s.tube((u[0],u[1],-13.1),(v2[0],v2[1],-13.1),[(0,.08,.08),(1,.08,.08)],(cy,pk,yw)[k],n=5)
    s.pl+= [(0,6.5,-11,2.2,.6,1.4,3.5)]
    # trusses + spotlights
    tr=s.mat(.42,.42,.55,sp=.4);
    for y in(4.35,4.75): 0 and s.box((-12,y,-6.1),(12,y+.07,-6.0),tr)
    for i in range(0): s.tube((-12+i*.8,4.38,-6.05),(-11.6+i*.8 if i%2 else -11.2+i*.8,4.78,-6.05),[(0,.035,.035),(1,.035,.035)],tr,n=4)
    for x,c in((-3.6,(1,.4,.8)),(-1.2,(.4,1,1)),(1.2,(1,.9,.4)),(3.6,(1,.4,.8))):
        s.cyl(x,-6.0,4.0,4.35,.24,.14,s.mat(.08,.08,.12),n=8);s.ball((x,3.98,-6.0),(.2,.1,.2),s.mat(*c,em=1.4),k=5,n=8);s.pl.append((x,3.6,-4,c[0]*1.1,c[1]*1.1,c[2]*1.1,1.8))
    return go(s,(.1,1,.6),(.45,.42,.5),(.40,.34,.52),0)
def clock():
    s=Sc();r=random.Random(3)
    wa=[s.mat(.34,.24,.26),s.mat(.30,.21,.24),s.mat(.38,.27,.27)]
    # brick back wall with round clock window
    for j in range(16):
        for i in range(24):
            x=-15+i*1.3+(j%2)*.65;y=-.5+j*.62
            if math.hypot(x+.6,(y+.3)-4.5)<3.0: continue
            s.box((x,y,-9.4),(x+1.25,y+.58,-9),r.choice(wa))
    s.poly([(-20,-1,-9.45),(20,-1,-9.45),(20,12,-9.45),(-20,12,-9.45)],s.mat(.14,.10,.14))
    gl=s.mat(1.,.88,.52,em=1);gl2=s.mat(1.,.76,.36,em=1);br=s.mat(.78,.52,.16,sp=.8,sh=25);bd=s.mat(.46,.28,.10,sp=.6);ir=s.mat(.10,.09,.14,sp=.5)
    n=24;C=lambda R,q,z:(R*math.cos(q),4.5+R*math.sin(q),z)
    for i in range(n):
        q0,q1=i*2*math.pi/n,(i+1)*2*math.pi/n
        s.poly([C(0,0,-8.99),C(2.0,q0,-8.99),C(2.0,q1,-8.99)],gl);s.poly([C(2.0,q0,-8.99),C(3.0,q0,-8.99),C(3.0,q1,-8.99),C(2.0,q1,-8.99)],gl2)
        s.tube(C(3.0,q0,-8.8),C(3.0,q1,-8.8),[(0,.2,.2),(1,.2,.2)],br,n=6)
        if i%2==0: s.tube(C(2.35,q0,-8.9),C(2.75,q0,-8.9),[(0,.08,.08),(1,.08,.08)],ir,n=5)
    for i in range(6): q=i*math.pi/6;s.tube(C(-2.9,q,-8.92),C(2.9,q,-8.92),[(0,.03,.03),(1,.03,.03)],bd,n=4)
    s.tube(C(-.5,2.0,-8.8),C(2.2,2.0,-8.8),[(0,.10,.10),(1,.04,.04)],ir,n=5);s.tube(C(-.3,.45,-8.75),C(1.5,.45,-8.75),[(0,.13,.13),(1,.06,.06)],ir,n=5);s.ball(C(0,0,-8.75),.22,br,k=6)
    def gear(x,y,z,R,nt,m,t=.35,ph=0):
        pts=[];
        for i in range(nt*4):
            q=ph+i*2*math.pi/(nt*4);rr=R if i%4<2 else R*.84;pts.append((x+rr*math.cos(q),y+rr*math.sin(q)))
        cen=[(x+R*.62*math.cos(ph+i*2*math.pi/(nt*4)),y+R*.62*math.sin(ph+i*2*math.pi/(nt*4))) for i in range(nt*4)]
        k=len(pts)
        for i in range(k):
            j=(i+1)%k;a,b,c,d=pts[i],pts[j],cen[j],cen[i]
            s.poly([(*d,z+t),(*a,z+t),(*b,z+t),(*c,z+t)],m);s.poly([(*a,z),(*b,z),(*b,z+t),(*a,z+t)],m);s.poly([(*c,z),(*d,z),(*d,z+t),(*c,z+t)],m)
        for i in range(5):
            q=ph+i*2*math.pi/5;s.tube((x,y,z+t/2),(x+R*.66*math.cos(q),y+R*.66*math.sin(q),z+t/2),[(0,R*.10,.1),(1,R*.075,.1)],m,n=5)
        s.tube((x,y,z-.1),(x,y,z+t+.15),[(0,R*.2,R*.2),(1,R*.2,R*.2)],m,n=10)
    gear(-5.6,2.2,-7.4,2.0,14,br);gear(-7.6,5.6,-7.9,2.2,16,bd,ph=.1);gear(-4.3,5.6,-7.8,1.05,9,br,ph=.2)
    gear(5.8,2.6,-7.4,2.3,16,bd);gear(4.5,6.2,-7.8,1.3,10,br,ph=.15);gear(8.0,6.0,-7.8,1.9,14,br,ph=.05)
    # floor : planks on iron grid, beams
    w=[s.mat(.50,.32,.18),s.mat(.46,.29,.16)];s.floor([ir],(40,20),-20,20,-9,5,y=-.03)
    s.floor(w[:1],(1.6,30),-14.4,14,-8,4,gap=.07)
    for x in(-2.9,2.9):
        s.box((x-.28,0,-6.2),(x+.28,9,-5.7),wa[2]) if 0 else None
    s.box((-15,7.6,-6),(15,8.2,-5.5),w[1])
    for x in(-6.2,6.2): s.box((x-.25,0,-5.9),(x+.25,7.6,-5.5),w[1]);s.box((x-.35,0,-6.0),(x+.35,.4,-5.4),bd)
    # hanging bell weights
    for x,y in((-2.0,3.0),(2.2,2.3)):
        pass
    s.pl.append((0,4.5,-6.5,1.5,1.2,.65,3.6))
    for x in(-6.2,6.2): s.ball((x,2.7,-5.2),(.16,.22,.16),s.mat(1,.8,.4,em=1.4),k=6,n=8);s.pl.append((x,2.7,-4.6,1.3,.8,.3,1.6))
    return go(s,(.2,.9,.9),(.30,.26,.30),(.36,.28,.36),0)
ST=dict(CANAL=canal,GLACIER=glacier,SHIPYARD=shipyard,HALL=hall,RINK=rink,CLOCK=clock)
if __name__=='__main__':
    for n in sys.argv[1:] or ST:
        a=ST[n]();np.save(f'build/st_{n}.npy',a);Image.fromarray((a.clip(0,1)**.85*255).astype(np.uint8)).save(f'shots/st_{n}.png')
