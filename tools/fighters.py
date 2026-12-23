"""Six original fighters: polygon models + poses, rendered to 7-colour sprites."""
import numpy as np, math, sys, os
from mesh import *
sys.path.insert(0,os.path.dirname(__file__))
D=math.radians
def Ry(a):c,s=math.cos(D(a)),math.sin(D(a));return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def Rz(a):c,s=math.cos(D(a)),math.sin(D(a));return np.array([[c,s,0],[-s,c,0],[0,0,1]])  # row vectors, +a = lean back(ccw)
A=np.array
# colours are 0..3 per channel (native SMS palette). idx 1..7
CH=dict(
 BRAM=dict(pal=[(0,0,1),(2,1,0),(3,2,1),(2,2,0),(3,3,0),(1,1,2),(3,3,3)],alt=[(0,0,0),(2,1,0),(3,2,1),(0,1,1),(0,2,2),(2,1,1),(3,3,2)],h=1.04,bulk=1.32,limb=1.18),
 NAIRA=dict(pal=[(1,0,1),(2,1,1),(3,2,1),(0,1,2),(0,2,2),(1,3,3),(3,1,0)],alt=[(0,0,1),(2,1,1),(3,2,1),(2,0,0),(3,1,1),(3,2,2),(3,3,0)],h=.95,bulk=.95,limb=.95),
 OKORO=dict(pal=[(0,0,0),(1,0,0),(2,1,0),(2,0,0),(3,1,0),(1,1,1),(3,3,2)],alt=[(0,0,0),(1,0,0),(2,1,0),(0,0,2),(0,1,3),(1,1,1),(3,3,2)],h=1.0,bulk=1.15,limb=1.1),
 SUNE=dict(pal=[(0,0,1),(2,1,1),(3,2,2),(1,0,2),(2,1,3),(2,2,2),(3,3,1)],alt=[(0,0,0),(2,1,1),(3,2,2),(0,1,0),(1,2,1),(2,2,2),(3,1,0)],h=1.07,bulk=.86,limb=.88),
 PIPER=dict(pal=[(0,0,1),(2,1,0),(3,2,1),(2,0,1),(3,1,2),(0,2,1),(3,3,3)],alt=[(0,0,0),(2,1,0),(3,2,1),(1,1,0),(3,2,0),(1,1,3),(3,3,3)],h=.93,bulk=.92,limb=.98),
 TOCK=dict(pal=[(0,0,0),(1,1,0),(2,1,0),(3,2,0),(3,3,2),(0,2,3),(1,1,2)],alt=[(0,0,0),(1,0,1),(1,1,1),(2,2,2),(3,3,3),(3,0,1),(1,1,2)],h=1.08,bulk=1.1,limb=.9))
NAMES=list(CH)
# material -> ramp of palette indices, dark..light
SK,HA,TO,TR,GL,SH,AC,GW=range(8)   # skin hair top trousers glove shoe accent glow
RAMP=dict(
 BRAM=[[1,2,3,3],[6,7,7],[2,4,5,5],[1,1,6],[1,2,3],[1,1,2],[4,5,5],[7]],
 NAIRA=[[1,2,3,3],[1,1,1,2],[1,4,5,6],[1,1,4],[4,6,6],[1,2,7],[1,7,7],[6]],
 OKORO=[[1,2,3,3],[1,6,7],[2,4,5,5],[1,4,5,5],[1,6,7],[1,1,6],[1,6,7,7],[7]],
 SUNE=[[1,2,3,3],[2,7,7],[1,4,5,5],[1,6,6],[1,2,3],[1,1,4],[4,6,3],[7]],
 PIPER=[[1,2,3,3],[1,4,5,5],[1,6,6,6],[1,1,4],[4,7,7],[4,5,7],[1,4,5,7],[7]],
 TOCK=[[1,2,3,4],[1,2,3,4,5],[1,2,3,4,5],[1,7,7],[2,3,4,5],[1,2,3,4],[6,6,5],[6]])
def ik(a,t,l1,l2,pole):
    d=t-a;L=np.linalg.norm(d);L2=min(max(L,abs(l1-l2)+.02),(l1+l2)*.995);u=d/(L+1e-9);t=a+u*L2
    x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-x*x,0));p=np.asarray(pole,float);p=p-u*np.dot(p,u);p=nrm(p)
    return a+u*x+p*h,t
BASE=dict(pel=(0,.84),lean=8,yaw=40,pyaw=30,head=0,lh=(.36,-.04,-.10),rh=(.24,-.10,.10),lf=(.23,.09,-.10),rf=(-.25,.09,.12),
          lt=0,rt=0,rot=0,turn=0,roll=0,le=(-.2,-1,-.3),re=(-.3,-1,.4),lk=(1,.1,-.1),rk=(1,.1,.3),off=(0,0))
def P_(**k): d=dict(BASE);d.update(k);return d
def body(name,p):
    c=CH[name];H=c['h'];B=c['bulk'];LB=c['limb'];m=Mesh();s=lambda q:np.asarray(q,float)*H
    pel=A([p['pel'][0],p['pel'][1],0.])*H
    tl=.47*H
    R1=Ry(-p['pyaw'])
    up=nrm(A([math.sin(D(p['lean'])),math.cos(D(p['lean'])),math.sin(D(p['roll']))]))
    neck=pel+up*tl
    sw=A([math.sin(D(p['yaw']))*-1,0,math.cos(D(p['yaw']))])   # to right shoulder (near camera)
    pw=A([math.sin(D(p['pyaw']))*-1,0,math.cos(D(p['pyaw']))])
    sw=nrm(sw-up*np.dot(sw,up)*.6)
    SW=.17*(.55+.45*B)*H; HW=.085*(.6+.4*B)*H
    sho=neck-up*.07*H; Rs=sho+sw*SW; Ls=sho-sw*SW
    front=nrm(np.cross(up,sw))  # chest forward
    if front[0]<0 and abs(p['yaw'])<90: front=-front
    # torso loft with twisting sections
    rings=[]
    top={'PIPER':.9,'SUNE':.95}.get(name,1)
    prof=[(-.10,.112,.095),(.0,.125,.105),(.22,.112,.095),(.45,.128,.108),(.68,.158,.120),(.85,.165,.115),(.97,.11,.085),(1.04,.05,.05)]
    if name=='BRAM': prof=[(-.32,.165,.150),(-.1,.150,.145),(.15,.150,.155),(.45,.152,.150),(.7,.160,.130),(.88,.160,.115),(.98,.11,.085),(1.04,.05,.05)]
    if name=='NAIRA': prof=[(-.22,.150,.13),(-.1,.135,.115),(.1,.115,.10),(.4,.135,.112),(.68,.158,.120),(.88,.16,.112),(.98,.11,.09),(1.05,.05,.05)]
    if name=='SUNE': prof=[(-.62,.20,.15),(-.4,.175,.135),(-.1,.13,.105),(.18,.105,.09),(.45,.125,.10),(.7,.155,.115),(.88,.16,.105),(.98,.1,.08),(1.04,.05,.05)]
    if name=='TOCK': prof=[(-.1,.10,.09),(.05,.115,.10),(.16,.06,.06),(.28,.06,.06),(.36,.15,.13),(.6,.18,.15),(.88,.17,.13),(.98,.10,.09),(1.04,.05,.05)]
    for t,a,b in prof:
        q=min(max(t,0),1);w=nrm(pw*(1-q)+sw*q);w=nrm(w-up*np.dot(w,up));f=np.cross(up,w)
        cc=pel+up*tl*t
        rings.append([cc+w*a*B*H*math.cos(x)+f*b*B*H*math.sin(x) for x in np.arange(14)*2*math.pi/14])
    m.grid(rings,TO)
    # belt / hips
    hp=[(-.12,.125,.115),(.0,.13,.115),(.08,.125,.11)] if name not in('BRAM','SUNE','NAIRA') else None
    if hp:m.tube(pel+up*tl*-.16,pel+up*tl*.06,[(0,.095*B*H,.095*B*H),(.4,.128*B*H,.112*B*H),(1,.127*B*H,.108*B*H)],TR,wide=pw)
    # legs
    TL=.42*H;SL=.42*H
    for sd,key,k in((-1,'lf','lk'),(1,'rf','rk')):
        hip=pel+pw*HW*sd-up*.02*H
        ft=A(p[key])*H*A([1,1,1]);
        if key+'r' in p: ft=ft+pel
        kn,an=ik(hip,ft,TL,SL,p[k])
        r=LB*H
        m.tube(hip,kn,[(-.08,.07*r,.075*r),(.15,.093*r,.095*r),(.6,.078*r,.08*r),(1.02,.062*r,.062*r)],TR)
        m.ball(kn,.064*r,TR if name!='PIPER' else GL,k=6)
        lm={'BRAM':SH,'PIPER':SH,'NAIRA':SH,'SUNE':TR}.get(name,TR)
        m.tube(kn,an,[(-.03,.06*r,.06*r),(.25,.07*r,.072*r),(.7,.052*r,.054*r),(1,.048*r,.05*r)],TR)
        if lm!=TR: m.tube(kn+(an-kn)*.42,an,[(0,.072*r,.074*r),(.1,.074*r,.076*r),(1,.058*r,.060*r)],lm)
        # shoe
        tilt=p['lt' if sd<0 else 'rt'];fd=A([math.cos(D(tilt)),math.sin(D(tilt)),.18*sd]);fd=nrm(fd);fu=nrm(A([-math.sin(D(tilt)),math.cos(D(tilt)),0]))
        a=an-fd*.075*H-fu*.04*H;b=an+fd*.19*H-fu*.045*H
        m.tube(a,b,[(0,.035*r,.03*r),(.06,.05*r,.05*r),(.4,.056*r,.054*r),(.8,.056*r,.04*r),(1,.03*r,.025*r)],SH)
        if name=='PIPER':
            for w in(.12,.42,.86): m.ball(a+(b-a)*w-fu*.055*H,.034*H,AC,k=5,n=8)
        if name=='TOCK': m.ball(kn,.075*H,GL,k=6)
    # arms
    UA=.27*H;FA=.26*H
    for sd,S,key,e in((-1,Ls,'lh','le'),(1,Rs,'rh','re')):
        t=sho+A(p[key])*H
        el,wr=ik(S,t,UA,FA,p[e]);r=LB*H
        sleeve={'PIPER':SK,'TOCK':TR}.get(name,TO)
        m.ball(S,.078*r*(1.15 if name in('OKORO','TOCK') else 1),TO if name!='TOCK' else GL,k=6)
        m.tube(S,el,[(0,.066*r,.07*r),(.35,.066*r,.068*r),(1,.05*r,.05*r)],sleeve)
        m.ball(el,.052*r,sleeve,k=6)
        fm={'NAIRA':TO,'BRAM':TO,'OKORO':SK,'SUNE':TO,'PIPER':SK,'TOCK':TR}[name]
        m.tube(el,wr,[(0,.05*r,.052*r),(.3,.056*r,.056*r),(1,.04*r,.04*r)],fm)
        g=nrm(wr-el)
        if name=='OKORO': m.tube(el+(wr-el)*.35,wr,[(0,.078*r,.078*r),(1,.056*r,.056*r)],GL)
        if name in('SUNE','BRAM'): m.tube(el+(wr-el)*.8,wr,[(0,.056*r,.056*r),(1,.054*r,.054*r)],TO)
        fs=.078*r*{'BRAM':1.08,'OKORO':1.2,'TOCK':1.3}.get(name,1)
        m.ball(wr+g*.055*H,(fs,fs*.92,fs),GL if name not in('SUNE',) else SK,k=7)
        if name=='TOCK' : m.ball(el,.066*H,GL,k=6)
    # head
    hu=nrm(up+A([0,.55,0]) if p['rot']==0 else up);ha=p['head']
    hy=p.get('hyaw',28);hr=.128*H
    fz=A([math.cos(D(hy))*math.cos(D(ha)),math.sin(D(ha)),math.sin(D(hy))])
    if p.get('back'): fz=fz*A([-1,1,-1])
    fw=nrm(fz-hu*np.dot(fz,hu));hu=nrm(hu+fz*0);
    # tilt head up/down
    hu=nrm(hu-fw*math.tan(D(ha))*.6);rt=nrm(np.cross(fw,hu));fw=np.cross(hu,rt)
    hc=neck+hu*.125*H+fw*.02*H
    M=np.array([fw,hu,rt])
    m.tube(neck-up*.04*H,hc,[(0,.055*H*LB,.055*H*LB),(1,.05*H*LB,.05*H*LB)],SK)
    X=lambda x,y,z:hc+(A([x,y,z])*hr)@M
    if name!='TOCK':
        m.ball(hc,A([.98,1.12,.86])*hr,SK,M,14,10)
        m.ball(X(.42,-.5,0),A([.55,.48,.58])*hr,SK,M,10,6)
        m.ball(X(1.0,-.02,0),A([.16,.2,.14])*hr,SK,M,8,5)
        for z in(-.36,.36): m.ball(X(.86,.16,z),A([.14,.13,.17])*hr,EY,M,8,5)
    if name=='BRAM':
        m.ball(X(.48,-.62,0),A([.72,.72,.86])*hr,HA,M,12,7)   # beard
        m.ball(X(.98,-.2,0),A([.2,.13,.46])*hr,HA,M,8,5)
        m.grid([[X(a*math.cos(q)*(1.15 if math.cos(q)<0 else 1),h-(.35 if math.cos(q)<-.2 and a>1.2 else 0),a*math.sin(q)) for q in np.arange(14)*2*math.pi/14] for a,h in((1.55,.32),(1.5,.42),(1.03,.55),(.95,.95),(.6,1.3),(.1,1.36))],AC)
    if name=='NAIRA':
        m.ball(X(-.1,.18,0),A([1.03,1.12,1.0])*hr,HA,M,12,9,lo=-20)
        m.ball(X(-.35,-.05,0),A([.85,1.0,.98])*hr,HA,M,12,8)
        sway=p.get('sway',0)
        q=X(-1,-.1,.1);b1=q+A([-.10-sway*.1,-.13+sway*.10,.03])*H;b2=b1+A([-.05-sway*.14,-.17+sway*.16,0])*H
        m.tube(q,b1,[(0,.045*H,.045*H),(1,.042*H,.042*H)],HA,n=8);m.tube(b1,b2,[(0,.044*H,.044*H),(.8,.036*H,.036*H),(1,.02*H,.02*H)],HA,n=8);m.ball(b2,.03*H,AC,k=5,n=8)
        m.tube(neck-up*.05*H,neck+hu*.06*H,[(0,.115*H,.105*H),(.5,.125*H,.115*H),(1,.09*H,.085*H)],AC)
        m.tube(neck+A([-.08,0,.02])*H,neck+A([-.26-sway*.12,-.08+sway*.16,.05])*H,[(0,.05*H,.03*H),(1,.055*H,.02*H)],AC,n=8)
        m.tube(X(0,.42,0),X(0,.62,0),[(0,1.1*hr,1.1*hr),(1,1.05*hr,1.05*hr)],AC,n=12)
    if name=='OKORO':
        # welding mask with bright visor
        ang=np.radians(np.linspace(-72,72,7))
        for (y0,y1,mt) in((-1.05,.05,GL),(.05,.5,VI),(.5,1.15,GL)):
            g=[[X(1.24*math.cos(t)*(.9 if abs(y)>1 else 1)+.02,y,1.06*math.sin(t)*(.85 if abs(y)>1 else 1)) for t in ang] for y in(y0,y1)]
            m.grid(g,mt,closed=False)
        m.ball(X(0,.25,0),A([1.1,1.05,1.0])*hr,GL,M,12,8,lo=0)
        m.ball(X(-.1,.1,0),A([1.0,1.0,.95])*hr,HA2,M,12,8)
    if name=='SUNE':
        m.ball(X(-.12,.2,0),A([1.05,1.15,.98])*hr,HA,M,12,9,lo=-10)
        m.ball(X(-.4,-.1,0),A([.75,1.05,.92])*hr,HA,M,12,8)
        m.ball(X(.55,.78,.2),A([.6,.36,.7])*hr,HA,M,10,6)
        m.tube(neck-up*.06*H,neck+hu*.05*H,[(0,.13*H,.10*H),(1,.095*H,.085*H)],AC)
    if name=='PIPER':
        m.ball(X(-.08,.22,0),A([1.22,1.16,1.12])*hr,HA,M,14,9,lo=-14)
        m.tube(X(-1.0,1.05,0),X(1.0,1.05,0),[(0,.1*hr,.1*hr),(.3,.24*hr,.4*hr),(.7,.24*hr,.4*hr),(1,.1*hr,.1*hr)],GL,n=8)
        m.tube(X(-.9,-.3,.3),X(-1.7-p.get('sway',0)*.9,-1.0+p.get('sway',0)*.9,.3),[(0,.22*hr,.22*hr),(.5,.3*hr,.3*hr),(1,.08*hr,.08*hr)],GL,n=8)
    if name=='TOCK':
        fa=nrm(fw+A([0,0,.55]));u2=nrm(hu-fa*np.dot(fa,hu));Q=lambda r,z,q:hc+fa*z*hr+(u2*math.sin(q)+np.cross(u2,fa)*math.cos(q))*r*hr
        th=np.arange(18)*2*math.pi/18
        m.grid([[Q(r,z,q) for q in th] for r,z in((.9,-.6),(1.28,-.5),(1.34,0),(1.34,.42),(1.14,.52))],GL,caps=True)
        m.grid([[Q(r,z,q) for q in th] for r,z in((1.12,.5),(.02,.56))],VI,caps=False)
        for q,l,w in((D(90),.92,.10),(D(-20),.62,.14)):
            e=A([math.cos(q+math.pi/2),math.sin(q+math.pi/2)])
            m.tube(Q(0,.62,0),Q(l,.62,q),[(0,w*hr,w*hr),(1,w*hr,w*hr)],HA2,n=6)
        m.ball(hc+hu*1.5*hr,A([.34,.34,.34])*hr,HA,k=6);m.ball(hc-fa*.5*hr,hr*.8,GL)
        cc=pel+up*tl*.66+nrm(front+A([0,0,.6]))*.15*H   # chest pendulum glow
        m.ball(cc,.055*H,VI,k=6)
    if name=='OKORO': m.tube(pel+up*tl*.05,pel+up*tl*.15,[(0,.135*B*H,.118*B*H),(1,.133*B*H,.115*B*H)],GL,wide=pw)
    # whole-body turn (spin) then roll in plane about pelvis
    V=np.array(m.v);N=np.array(m.n)
    if p['turn']:
        T=Ry(p['turn']);c0=A([pel[0],0,0]);V=(V-c0)@T+c0;N=N@T
    if p['rot']:
        T=Rz(p['rot']);V=(V-pel)@T+pel;N=N@T
    V=V+A([p['off'][0],p['off'][1],0])*H
    if p.get('ground'): V[:,:,1]-=V[:,:,1].min()
    m.v=list(V);m.n=list(N);return m
EY,VI,HA2=8,9,10
for n in NAMES: RAMP[n]+= [[1],[7] if n!='TOCK' else [5],[1]]
RAMP['PIPER'][EY]=[1]
RAMP['NAIRA'][HA]=[1,1,1,1,4]
RAMP['NAIRA'][HA2]=[1]
