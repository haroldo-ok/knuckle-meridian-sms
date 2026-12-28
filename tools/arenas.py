"""Six 360-degree arenas: polygon panorama (1920x112) + floor seen from 64 orbit angles (384x64 each).
Scenery is authored in 'street' coordinates (x along the ring, y up, z away) and bent round the ring."""
import numpy as np, math, random, sys
from mesh import *
from stages import Sc
PW,PH,FW,FH,NA=1920,112,384,64,64
F=PW/2/math.pi; EYE=1.87; ORB=8.; HZ=100
class Ring(Sc):
    def __init__(s): super().__init__();s.phi=0;s.ph=[];s.lights=[]
    def sync(s): s.ph+=[s.phi]*(len(s.v)-len(s.ph))
    def at(s,deg): s.sync();s.phi=math.radians(deg);return s
    def lamp(s,x,y,z,r,g,b,R): s.lights.append((s.phi,x,y,z,r,g,b,R))
    def bend(s):
        s.sync();V=np.array(s.v,float);N=np.array(s.n,float);ph=np.array(s.ph)[:,None]
        r=np.maximum(-V[:,:,2],.5);a=ph+V[:,:,0]/(r+ORB);c,q=np.cos(a),np.sin(a)
        s.v=np.stack([r*q,V[:,:,1],-r*c],-1);nx,nz=N[:,:,0].copy(),N[:,:,2].copy();s.n=np.stack([nx*c-nz*q,N[:,:,1],nx*q+nz*c],-1)
        s.pl=[]
        for p,x,y,z,*e in s.lights: r=-z;a=p+x/(r+ORB);s.pl.append((r*math.sin(a),y,-r*math.cos(a),*e))
    def skyring(s,cols,y0,y1,z=-90):
        n=len(cols);s.at(0)
        for i,c in enumerate(cols):
            m=s.mat(*c,em=1);a=y0+(y1-y0)*i/n;b=y0+(y1-y0)*(i+1)/n
            for k in range(48): x0=-308+k*616/48;s.poly([(x0,a,z),(x0+12.9,a,z),(x0+12.9,b,z),(x0,b,z)],m)
    def ground(s,m,z0=-12,z1=-90,y=-.02,n=96):
        s.at(0)
        for k in range(n): a=k*2*math.pi/n;b=(k+1)*2*math.pi/n;s.poly([(a*(-z0+ORB),y,z0),(b*(-z0+ORB),y,z0),(b*(-z1+ORB),y,z1),(a*(-z1+ORB),y,z1)],m)
    def around(s,z): return 2*math.pi*(-z+ORB)
    def band(s,z,y0,y1,m,d=.3,top=None,step=2.75):
        L=s.around(z);n=int(L/step)
        for k in range(n): s.box((k*L/n,y0,z-d),((k+1)*L/n+.01,y1,z),m,top=top)
    def shoot(s,sun,sc,am,fog=0,fc=(0,0,0),ss=4,ao=6):
        s.bend();e=[*sun,*sc,*am,.05,1.6,ao,fog,*fc,.05]
        return render(s,s.mats,[2,ORB,EYE,0,0,0,0,F,16-HZ],e,PW,PH,ss,s.pl)[:,:,:3]
def floor_views(s,sun,sc,am,fog=0,fc=(0,0,0),pl=()):
    out=[]
    for k in range(NA):
        a=k*math.pi/2/NA;c,q=math.cos(a),math.sin(a)
        out.append(render(s,s.mats,[3,-ORB*q,EYE,ORB*c,a,0,0,F,128-HZ],[*sun,*sc,*am,0,1,0,fog,*fc,0],FW,FH,3,pl)[:,:,:3])
    return np.array(out)
def quad4(f):
    """draw f(sign transforms) so the pattern has 4-fold symmetry round the ring centre"""
    for k in range(4):
        c,q=[(1,0),(0,1),(-1,0),(0,-1)][k];f(lambda x,z:(x*c-z*q,z*c+x*q))
def plate(s,T,pts,m,y=0): p=[T(*q) for q in pts];s.poly([(x,y,z) for x,z in p],m)
def grid_floor(s,base,line,step,gap,R=22,off=0):
    s.poly([(-90,-.01,90),(90,-.01,90),(90,-.01,-90),(-90,-.01,-90)],line)
    n=int(R/step);o_=off*step
    for i in range(-n,n):
        for j in range(-n,n): x,z=i*step+gap/2-o_,j*step+gap/2-o_;w=step-gap;s.poly([(x,0,z+w),(x+w,0,z+w),(x+w,0,z),(x,0,z)],base[(i+j)%len(base)])
def ringband(s,r0,r1,m,y=.01,n=72,skip=None):
    for k in range(n):
        if skip and skip(k): continue
        a,b=k*2*math.pi/n,(k+1)*2*math.pi/n;s.poly([(r0*math.cos(a),y,r0*math.sin(a)),(r1*math.cos(a),y,r1*math.sin(a)),(r1*math.cos(b),y,r1*math.sin(b)),(r0*math.cos(b),y,r0*math.sin(b))],m)
def sqband(s,r0,r1,m,y=.01):
    quad4(lambda T:plate(s,T,[(-r1,r1),(r1,r1),(r0,r0),(-r0,r0)],m,y))
# ------------------------------------------------------------------ panoramas
def canal():
    s=Ring();r=random.Random(4)
    s.skyring([(1.,.64,.32),(1.,.54,.32),(.92,.42,.40),(.70,.32,.48),(.42,.24,.50),(.26,.18,.46)],-3,29)
    cp=s.mat(.62,.56,.52);dk=s.mat(.30,.26,.30);s.ground(dk);s.at(0);s.band(-12,-.4,.55,cp,.5);wh=s.mat(.95,.92,.85);s.band(-11.9,.55,.68,wh,.7)
    cols=[s.mat(*q) for q in((.60,.20,.14),(.30,.32,.44),(.66,.42,.20),(.44,.14,.18),(.24,.36,.36),(.60,.30,.16))]
    win=s.mat(1.,.86,.40,em=1);wn=s.mat(.12,.14,.26,sp=.7);roof=s.mat(.24,.14,.16);wd=s.mat(.42,.24,.12);bk=s.mat(.10,.10,.13)
    z=-19.;L=s.around(z);n=46;w=L/n
    for i in range(n):
        s.at(i*360/n);x=0;m=cols[(i*5+i//6)%6]
        if i%23 in(3,4,5): continue
        h=r.choice((4.1,4.7,5.2));c=x+w/2;s.box((x,-.6,z-3),(x+w-.08,h,z),m)
        g=(i*7)%3
        if g==0:s.poly([(x,h,z),(x+w-.08,h,z),(c,h+1.6,z)],m)
        elif g==1:
            for k in range(3):s.box((x+k*w/7,h+k*.42,z-.3),(x+w-.08-k*w/7,h+(k+1)*.42,z),m)
        else:s.box((x+.8,h,z-.3),(x+w-.9,h+1.0,z),m)
        s.box((x,h-.08,z-.1),(x+w-.08,h+.08,z+.1),wh)
        for yy in(1.0,2.35,3.6)[:3 if h>4.5 else 2]:
            for xx in(x+.55,x+w-1.45):s.box((xx,yy,z),(xx+.85,yy+.85,z+.1),win if r.random()<.5 else wn)
    # two landmarks: windmill and lock bridge
    ml=s.mat(.36,.22,.16)
    s.at(4.5/46*360);s.tube((0,0,-20),(0,5.0,-20),[(0,1.9,1.9),(1,1.1,1.1)],ml,n=8,smooth=False);s.cyl(0,-20,5,6.1,1.25,.1,roof,n=8)
    for k in range(4):
        a=.5+k*math.pi/2;u=np.array([math.cos(a),math.sin(a)]);p=np.array([-u[1],u[0]])
        c0=np.array([0,5.0]);q=[c0+u*.5,c0+u*3.1,c0+u*3.1+p*.62,c0+u*.5+p*.62];s.poly([(*t,-18.5) for t in q],wh)
    s.at(27.5/46*360)
    for q in(-1,1):s.box((q*2.2-.25,-.5,-16.4),(q*2.2+.25,4.6,-16),wh)
    s.box((-2.6,4.3,-16.4),(2.6,4.7,-16),wh);s.tube((-2.2,4.6,-15.9),(-5.6,2.2,-15.9),[(0,.12,.12),(1,.12,.12)],wd,n=5);s.tube((2.2,4.6,-15.9),(5.6,2.2,-15.9),[(0,.12,.12),(1,.12,.12)],wd,n=5);s.box((-5.6,.6,-16.3),(5.6,1.0,-15.9),wd)
    lg=s.mat(1,.9,.5,em=1.2)
    for k in range(12): s.at(k*30+8);s.cyl(0,-12.2,.6,3.0,.07,.06,bk,n=6);s.ball((0,3.25,-12.2),(.24,.3,.24),lg,n=8,k=6);s.lamp(0,3.2,-13.5,1.2,.9,.4,2.2)
    a=s.shoot((-.5,.6,.5),(.45,.34,.28),(.62,.52,.62))
    f=Ring();st=f.mat(.62,.52,.50);ln=f.mat(.26,.20,.26);gd=f.mat(.80,.66,.46);grid_floor(f,[st],ln,2.0,.13);sqband(f,3.9,4.25,gd)
    return a,floor_views(f,(0,1,0),(.3,.25,.2),(.72,.62,.70))
def glacier():
    s=Ring();r=random.Random(9)
    s.skyring([(.80,.93,1.),(.66,.86,1.),(.52,.77,1.),(.40,.66,.98),(.28,.54,.92),(.22,.44,.85)],-3,29)
    sn=s.mat(.94,.97,1.);s2=s.mat(.78,.87,1.);ic=s.mat(.40,.72,.95,sp=.4,sh=30);rk=s.mat(.34,.36,.52);rl=s.mat(.46,.48,.66);s.ground(sn)
    for k in range(17):
        q=random.Random(k+3);s.at(k*360/17+q.uniform(-4,4));z=-50-q.uniform(0,16);h=q.uniform(11,21);w=q.uniform(9,14);n=8
        base=[(math.cos(a)*w,-1,z+math.sin(a)*w*.7) for a in np.arange(n)*2*math.pi/n];mid=[(math.cos(a)*w*.42*q.uniform(.7,1.3),h*q.uniform(.45,.68),z+math.sin(a)*w*.3) for a in np.arange(n)*2*math.pi/n];tp=(q.uniform(-1.5,1.5),h,z)
        for i in range(n): j=(i+1)%n;m=rk if i%2 else rl;s.poly([base[j],base[i],mid[i]],m);s.poly([base[j],mid[i],mid[j]],m);s.poly([mid[j],mid[i],tp],sn if i%2 else s2)
    for k in range(40):
        s.at(k*9+r.uniform(-2,2));h=r.uniform(.8,2.2);w=r.uniform(.9,1.7);s.box((-w,-.3,-13.8),(w,h,-12.2),ic if k%3 else s2,top=sn,taper=r.uniform(.6,.9))
    for a,c in((20,(.95,.42,.10)),(140,(.85,.15,.25)),(255,(.98,.75,.10))):
        s.at(a);A=s.mat(*c);B=s.mat(c[0]*.5,c[1]*.5,c[2]*.5);g=[[(math.cos(la)*2.4*math.cos(t),.6+math.sin(la)*2.5,-16.5+math.cos(la)*2*math.sin(t)) for t in np.arange(10)*2*math.pi/10] for la in np.radians([0,30,60,90])]
        s.grid(g,A,smooth=False,caps=False);s.poly([(-.7,.6,-14.3),(.7,.6,-14.3),(0,2.2,-14.9)],B)
    pol=s.mat(.35,.22,.14);fl=[s.mat(.95,.2,.15),s.mat(1,.8,.1),s.mat(.1,.45,.8)]
    for c in(80,200,320):
        s.at(c)
        for x in(-6,0,6): s.cyl(x,-12.4,0,4.6,.09,.07,pol,n=6)
        for k in range(16): x=-6+k*.75+.1;t=((x+6)%6)/6;y=4.5-math.sin(t*math.pi)*.8;s.poly([(x,y,-12.3),(x+.62,y,-12.3),(x+.31,y-.75,-12.3)],fl[k%3])
    a=s.shoot((-.5,.7,.5),(.45,.42,.36),(.60,.64,.74),.003,(.75,.9,1.))
    f=Ring();b=f.mat(.84,.92,1.);l=f.mat(.42,.68,.92);d=f.mat(.62,.82,1.)
    f.poly([(-90,-.01,90),(90,-.01,90),(90,-.01,-90),(-90,-.01,-90)],b)
    def cracks(T):
        P=[[(0,0),(1.7,.9),(3.4,.4),(5.4,1.8),(10,1.2),(20,3)],[(1.7,.9),(2.6,2.6)],[(5.4,1.8),(7.2,4.6),(12,7)]]
        P=P+[[(-x,z) for x,z in p] for p in P]
        for p in P:
            for (x0,z0),(x1,z1) in zip(p,p[1:]):
                L=math.hypot(x1-x0,z1-z0);nx,nz=-(z1-z0)/L*.08,(x1-x0)/L*.08;plate(f,T,[(x0-nx,z0-nz),(x1-nx,z1-nz),(x1+nx,z1+nz),(x0+nx,z0+nz)],l)
    quad4(cracks);ringband(f,4.2,4.5,l)
    return a,floor_views(f,(0,1,0),(.3,.28,.25),(.70,.72,.78))
def shipyard():
    s=Ring();r=random.Random(2)
    s.skyring([(1.,.82,.38),(1.,.70,.28),(1.,.54,.20),(.92,.38,.18),(.74,.26,.22),(.52,.18,.26)],-3,29)
    gd=s.mat(.26,.22,.26);s.ground(gd);yl=s.mat(.95,.72,.08);bl=s.mat(.12,.10,.12);cr=s.mat(.92,.48,.06);wt=s.mat(.88,.82,.72)
    s.at(0);L=s.around(-12);n=60
    for k in range(n): x=k*L/n;s.box((x,-.4,-12.3),(x+L/n+.01,.75,-12),yl if k%2 else bl)
    lt=s.mat(1,.88,.45,em=1)
    # two hulls on slipways, side on
    for a,c1,c2,fl in((30,(.66,.13,.10),(.18,.24,.36),1),(200,(.10,.34,.36),(.70,.66,.60),-1)):
        s.at(a);h1=s.mat(*c1);h2=s.mat(*c2);X=lambda t,y:fl*(-15+t*26+(y*.75 if t>.99 else y*.5*t**3))
        for y0,y1,m in((.3,2.4,h1),(2.4,2.75,wt),(2.75,5.6,h2)):
            s.grid([[(X(t,y),y,-17-3.4*t**2.2*(1.2-y/8)) for t in np.linspace(0,1,14)] for y in(y0,y1)],m,closed=False)
        for t in np.linspace(.1,.82,8): x=X(t,4.3);s.box((x-.3,4.05,-17.0),(x+.3,4.6,-16.75),lt)
        s.box((min(fl*-13,fl*-4),5.6,-20),(max(fl*-13,fl*-4),7.4,-18),wt);s.cyl(fl*-7.5,-19,7.2,9.5,1.0,.9,h1)
    # gantry cranes + warehouses
    fr=s.mat(.46,.20,.22);wh=[s.mat(.50,.26,.16),s.mat(.36,.30,.34)]
    for a in(88,152,262,330):
        s.at(a)
        for x in(-3.6,3.6): s.box((x-.35,0,-18.4),(x+.35,6.6,-17.8),cr)
        s.box((-8,6.4,-18.6),(8,7.1,-17.6),cr);s.box((-1,7.1,-18.6),(1.6,8.2,-17.6),cr)
        s.tube((-3.6,.6,-18),(3.6,6.2,-18),[(0,.16,.16),(1,.16,.16)],cr,n=4);s.tube((2.0,6.4,-17.5),(2.0,3.4,-17.5),[(0,.08,.08),(1,.08,.08)],bl,n=4);s.box((1.2,2.4,-17.9),(2.8,3.4,-17.2),yl)
    for a in(110,132,285,306):
        s.at(a);s.box((-4.2,0,-30),(4.2,3.6,-26),wh[a%2]);s.poly([(-4.4,3.6,-25.9),(4.4,3.6,-25.9),(0,5.2,-25.9)],wh[a%2]);s.box((-1.2,0,-26),(1.2,2.4,-25.8),lt)
    for k in range(9): s.at(k*40+15);s.box((-.5,0,-70),(.5,14,-69),fr);s.tube((-4,11,-69),(9,17,-69),[(0,.5,.5),(1,.25,.25)],fr,n=4)
    bb=[s.mat(.14,.36,.52),s.mat(.75,.24,.10)]
    for k in range(14): s.at(k*25.7+6);s.cyl(0,-13,0,1.9,.6,.6,bb[k%2],n=10);s.cyl(1.4,-13.3,0,1.9,.6,.6,bb[(k+1)%2],n=10)
    a=s.shoot((.5,.6,.5),(.45,.34,.22),(.62,.52,.54))
    f=Ring();p=f.mat(.44,.42,.48);l=f.mat(.18,.16,.20);y=f.mat(.95,.72,.10);grid_floor(f,[p],l,2.6,.12)
    sqband(f,4.0,4.4,y);quad4(lambda T:[plate(f,T,[(x-.25,4.4),(x+.25,4.4),(x+.25,4.0),(x-.25,4.0)],l,.02) for x in np.arange(-3.5,3.6,1.0)])
    return a,floor_views(f,(0,1,0),(.3,.22,.15),(.70,.62,.62))
def hall():
    s=Ring();r=random.Random(7)
    s.skyring([(.06,.12,.28)]*2,-3,29);au=[]
    for off,c in((0,(.10,.80,.42)),(3.2,(.12,.50,.70))):
        for k in range(60):
            s.at(k*6);b=11+3.2*math.sin(k*2*math.pi/60*4+off)+off;hh=5.5
            for q in range(3):
                g=(1-q/3);key=(off,q)
                if key not in[x[0] for x in au]: au.append((key,s.mat(c[0]*g+.03,c[1]*g+.08,c[2]*g+.2,em=1)))
                m=dict(au)[key];b2=11+3.2*math.sin((k+1)*2*math.pi/60*4+off)+off;w=6*math.pi/180*(ORB+80+off)
                s.poly([(0,b+q*hh/3,-80-off),(w,b2+q*hh/3,-80-off),(w,b2+(q+1)*hh/3,-80-off),(0,b+(q+1)*hh/3,-80-off)],m)
    s.ground(s.mat(.60,.70,.92));w1=[s.mat(.46,.28,.16),s.mat(.54,.34,.20)];wd=s.mat(.32,.17,.10);wk=s.mat(.20,.10,.09);rf=s.mat(.26,.17,.20);lit=s.mat(1.,.74,.28,em=1)
    s.at(0);s.band(-12,.35,.55,w1[0],.15);s.band(-12,.95,1.2,w1[1],.15)
    fi=s.mat(1.,.88,.35,em=1.3);f2=s.mat(1.,.45,.10,em=1.1);n=40
    for k in range(n):
        s.at(k*9);s.box((-.2,0,-12.2),(.2,1.5,-11.9),w1[1])
        if k%5==2: s.cyl(0,-12,1.5,2.6,.12,.12,wk,n=6);s.cyl(0,-12,2.5,3.0,.2,.45,wk,n=8);s.cyl(0,-12,3.0,4.3,.4,.03,f2,n=7);s.cyl(0,-11.6,3.0,3.7,.24,.03,fi,n=7);s.lamp(0,3.4,-13,1.4,.8,.3,2.4)
    def house(a,z,k,tiers):
        s.at(a)
        for lv,(w,h0,h1,dz) in enumerate(tiers):
            w*=k;h0*=k;h1*=k;zz=z-dz;s.box((-w,h0,zz-3),(w,h1,zz),wd)
            for q in(-1,1): s.poly([(q*(w+.9*k),h1-.3*k,zz+.6),(0,h1+w*.7,zz+.6),(0,h1+w*.7,zz-3),(q*(w+.9*k),h1-.3*k,zz-3)],rf)
            s.poly([(-w,h1,zz),(w,h1,zz),(0,h1+w*.62,zz)],w1[0])
            for q in(-1,1): s.tube((q*(w+.9*k),h1-.3*k,zz+.6),(q*(w+1.4*k),h1+.6*k,zz+.6),[(0,.16,.16),(1,.04,.04)],w1[1],n=5)
        w=tiers[0][0]*k;s.box((-.7*k,0,z),(.7*k,2.0*k,z+.1),lit);s.box((-.07,0,z+.1),(.07,2.0*k,z+.16),wk)
        for q in(-1,1): s.box((q*w*.62-.4*k,1.0*k,z),(q*w*.62+.4*k,1.8*k,z+.1),lit)
    house(0,-17,1.25,[(4.4,0,2.5,0),(2.9,3.4,4.9,1),(1.5,5.8,6.9,2)]);house(125,-19,1.0,[(4.2,0,2.3,0),(2.4,3.6,4.6,1)]);house(228,-18,1.1,[(3.6,0,2.4,0),(1.8,3.6,5.6,1)])
    fg=s.mat(.08,.25,.25);fg2=s.mat(.05,.17,.22)
    for k in range(46):
        a=k*7.83+r.uniform(-1.5,1.5)
        if min(abs((a-c+180)%360-180) for c in(0,125,228))<15: continue
        s.at(a);h=r.uniform(5,8.5);z=-19-r.uniform(0,9)
        for q in range(3): s.cyl(0,z,h*(.1+q*.25),h*(.55+q*.225),h*(.28-.06*q),.02,fg if k%2 else fg2,n=7,smooth=False)
    a=s.shoot((.3,.8,.5),(.16,.24,.34),(.42,.46,.66))
    f=Ring();p=[f.mat(.60,.36,.22),f.mat(.52,.31,.19)];l=f.mat(.20,.10,.10);g=f.mat(.85,.62,.26)
    f.poly([(-90,-.01,90),(90,-.01,90),(90,-.01,-90),(-90,-.01,-90)],l)
    for k in range(18): r0=k*1.05+.04;r1=(k+1)*1.05-.04;quad4(lambda T:plate(f,T,[(-r1+.05,r1),(r1-.05,r1),(max(r0-.05,0),r0),(-max(r0-.05,0),r0)],p[k%2]))
    ringband(f,3.2,3.45,g)
    return a,floor_views(f,(0,1,0),(.2,.15,.1),(.72,.68,.80))
def rink():
    s=Ring();r=random.Random(5);s.skyring([(.09,.05,.20)]*2,-3,29)
    wl=s.mat(.92,.90,.98);rd=s.mat(.95,.15,.45,em=.6);bu=s.mat(.12,.35,.85);st=s.mat(.24,.18,.40);s.ground(st)
    s.at(0);s.band(-12,-.4,1.15,wl,.3);s.band(-11.9,1.15,1.4,rd,.4);s.band(-11.95,.35,.6,bu,.1)
    cc=[s.mat(*q) for q in((.85,.35,.2),(.2,.6,.75),(.9,.75,.2),(.75,.3,.65))];sk=[s.mat(.85,.6,.42),s.mat(.50,.30,.22)]
    for k in range(3):
        y=1.3+k*1.25;z=-15-k*2.0;s.at(0);s.band(z,y-2,y,st,1.9);L=s.around(z);n=int(L/2.3)
        for i in range(n):
            s.at((i+(k%2)*.5)*360/n);x=0;m=cc[(i*3+k)%4];q=(i*5+k)%7
            s.box((x-.5,y,z-1.1),(x+.5,y+.85,z-.6),m,taper=.8);s.ball((x,y+1.2,z-.8),(.36,.42,.36),sk[(i+k)%2],n=8,k=5)
            if q<2: s.box((x-.75,y+.6,z-.9),(x-.5,y+1.7,z-.7),m);s.box((x+.5,y+.6,z-.9),(x+.75,y+1.7,z-.7),m)
    pk=s.mat(1.,.25,.65,em=1.3);cy=s.mat(.2,1.,.95,em=1.2);yw=s.mat(1.,.9,.3,em=1.2);pan=s.mat(.14,.09,.28)
    def ring(x,y,z,R,t,m,n=16):
        for i in range(n): a,b=i*2*math.pi/n,(i+1)*2*math.pi/n;s.tube((x+R*math.cos(a),y+R*math.sin(a),z),(x+R*math.cos(b),y+R*math.sin(b),z),[(0,t,t),(1,t,t)],m,n=4)
    for j,a in enumerate((0,90,180,270)):
        s.at(a);s.box((-7.5,6.0,-24.4),(7.5,10.4,-24),pan)
        if j%2==0:
            ring(0,8.2,-23.8,1.75,.17,pk);ring(0,8.2,-23.8,1.0,.15,yw,12)
            for q in(-1,1):
                for k in range(2):
                    p=[(q*(2.6+i*.95),9.0-k*1.5+(.32 if i%2 else -.32)) for i in range(5)]
                    for u,v in zip(p,p[1:]): s.tube((*u,-23.8),(*v,-23.8),[(0,.15,.15),(1,.15,.15)],(cy,yw)[k],n=4)
        else:
            for q in(-5,0,5):   # neon stars
                p=[(q+(1.6 if i%2==0 else .7)*math.sin(i*math.pi/5),8.2+(1.6 if i%2==0 else .7)*math.cos(i*math.pi/5)) for i in range(11)]
                for u,v in zip(p,p[1:]): s.tube((*u,-23.8),(*v,-23.8),[(0,.15,.15),(1,.15,.15)],cy if q else pk,n=4)
    for a in(45,135,225,315):
        s.at(a);s.box((-4,7.9,-24.4),(4,8.3,-24),wl)
        for x in(-3,-1,1,3): s.ball((x,7.5,-23.8),(.5,.45,.3),yw if x in(-3,3) else cy,n=8,k=5)
    a=s.shoot((.1,1,.6),(.35,.32,.4),(.58,.52,.72))
    f=Ring();b=[f.mat(.70,.40,.84),f.mat(.34,.14,.50)];l=f.mat(.32,.16,.50);cyn=f.mat(.1,.95,.95,em=.4);grid_floor(f,b,l,2.6,.0,off=.5);ringband(f,4.0,4.3,cyn);ringband(f,1.2,1.4,cyn)
    return a,floor_views(f,(0,1,0),(.25,.22,.28),(.72,.68,.80))
def clock():
    s=Ring();r=random.Random(3);s.skyring([(.16,.11,.16)]*2,-3,29)
    wa=[s.mat(.40,.28,.28),s.mat(.36,.25,.26)];mo=s.mat(.20,.14,.18);br=s.mat(.86,.58,.18,sp=.5,sh=25);bd=s.mat(.52,.32,.12,sp=.3);ir=s.mat(.10,.09,.14);wd=s.mat(.44,.27,.17);gl=s.mat(1.,.90,.55,em=1);gl2=s.mat(1.,.76,.36,em=1)
    s.ground(mo);s.at(0);s.band(-12,-.4,.5,wd,.4);s.band(-12.1,1.1,1.35,br,.1);z=-22;L=s.around(z);n=54
    for k in range(36): s.at(k*10);s.cyl(0,-12.1,.4,1.2,.11,.11,br,n=6)
    s.at(0)
    for j in range(9):
        for i in range(n): x=(i+(j%2)*.5)*L/n;s.box((x,j*1.3-.4,z-.4),(x+L/n-.14,j*1.3+.78,z),wa[(i*3+j)%2])
    s.band(z-.5,-1,13,mo,.2)
    C=lambda R,q,zz,cy:(R*math.cos(q),cy+R*math.sin(q),zz)
    def dial(R,cy,h1,h2):
        m=24;z=-21.8
        for i in range(m):
            a,b=i*2*math.pi/m,(i+1)*2*math.pi/m;s.poly([C(0,0,z,cy),C(R*.7,a,z,cy),C(R*.7,b,z,cy)],gl);s.poly([C(R*.7,a,z,cy),C(R,a,z,cy),C(R,b,z,cy),C(R*.7,b,z,cy)],gl2)
            s.tube(C(R,a,z+.2,cy),C(R,b,z+.2,cy),[(0,.32,.32),(1,.32,.32)],br,n=5)
            if i%2==0: s.tube(C(R*.78,a,z+.1,cy),C(R*.92,a,z+.1,cy),[(0,.15,.15),(1,.15,.15)],ir,n=4)
        for h,l,w in((h1,.72,.15),(h2,.5,.2)): s.tube(C(-.1*R,h,z+.2,cy),C(l*R,h,z+.2,cy),[(0,w,w),(1,w*.5,w*.5)],ir,n=4)
        s.ball(C(0,0,z+.2,cy),.35,br,k=6,n=8)
    def gear(x,y,z,R,nt,m,t=.5,ph=0):
        k=nt*4;pt=[(x+(R if i%4<2 else R*.84)*math.cos(ph+i*2*math.pi/k),y+(R if i%4<2 else R*.84)*math.sin(ph+i*2*math.pi/k)) for i in range(k)];ce=[(x+R*.6*math.cos(ph+i*2*math.pi/k),y+R*.6*math.sin(ph+i*2*math.pi/k)) for i in range(k)]
        for i in range(k):
            j=(i+1)%k;a,b,c,d=pt[i],pt[j],ce[j],ce[i];s.poly([(*d,z+t),(*a,z+t),(*b,z+t),(*c,z+t)],m);s.poly([(*a,z),(*b,z),(*b,z+t),(*a,z+t)],m)
        for i in range(5): q=ph+i*2*math.pi/5;s.tube((x,y,z+t/2),(x+R*.66*math.cos(q),y+R*.66*math.sin(q),z+t/2),[(0,R*.11,.1),(1,R*.09,.1)],m,n=4)
        s.tube((x,y,z-.1),(x,y,z+t+.15),[(0,R*.2,R*.2),(1,R*.2,R*.2)],m,n=8)
    for a,q in((0,(1.0,2.4)),(180,(.2,1.2))):
        s.at(a);dial(4.6,5.6,*q);s.lamp(0,5,-17,1.0,.8,.45,4)
    for a in(45,135,225,315):
        s.at(a);gear(-4.2,3.4,-21,3.0,14,br);gear(1.6,5.8,-21.3,2.5,12,bd,ph=.12);gear(5.6,3.0,-21,2.2,11,br,ph=.2)
    for a in(90,270):   # pendulum bays
        s.at(a);s.box((-3.4,0,-21.9),(3.4,9,-21.7),ir);s.tube((0,9,-21.4),(1.0,3.4,-21.4),[(0,.12,.12),(1,.12,.12)],br,n=5);s.ball((1.1,2.8,-21.4),(1.25,1.25,.3),br,n=14,k=7)
        for q in(-3.6,3.6): s.box((q-.35,0,-21.9),(q+.35,9.4,-21.2),wd)
    a=s.shoot((.2,.9,.9),(.28,.24,.26),(.58,.48,.54))
    f=Ring();p=f.mat(.56,.35,.22);l=f.mat(.22,.13,.14);g=f.mat(.92,.66,.24);q0=f.mat(.44,.27,.18)
    f.poly([(-90,-.01,90),(90,-.01,90),(90,-.01,-90),(-90,-.01,-90)],p)
    for r0,r1,m in((0,1.0,g),(1.0,1.15,l),(3.9,4.0,l),(4.0,4.5,g),(4.5,4.62,l),(8,8.2,l),(13,13.3,l)): ringband(f,r0,r1,m)
    for k in range(12):
        a_=k*math.pi/6;u=(math.cos(a_),math.sin(a_));v=(-u[1],u[0])
        for r0,r1,w,m in((2.9 if k%3==0 else 3.3,3.8,.16,g),(4.62,40,.06,l)): f.poly([(u[0]*x+v[0]*y,.015,u[1]*x+v[1]*y) for x,y in((r0,-w),(r1,-w),(r1,w),(r0,w))],m)
    return a,floor_views(f,(0,1,0),(.28,.22,.15),(.72,.64,.66))
AR=dict(CANAL=canal,GLACIER=glacier,SHIPYARD=shipyard,HALL=hall,RINK=rink,CLOCK=clock)
if __name__=='__main__':
    from PIL import Image
    for n in sys.argv[1:] or AR:
        p,f=AR[n]();np.savez(f'build/ar_{n}.npz',p=p.astype(np.float16),f=f.astype(np.float16))
        q=lambda a:Image.fromarray((a.clip(0,1)**.85*255).astype(np.uint8))
        S=Image.new('RGB',(960,112*2+64*2));I=q(p);S.paste(I.crop((0,0,960,112)),(0,0));S.paste(I.crop((960,0,1920,112)),(0,112))
        for i,k in enumerate((0,11,22,33)): S.paste(q(f[k]),(i%2*480,224+i//2*64))
        S.save(f'shots/ar_{n}.png')
