"""Game Gear art: the same polygon models and arenas, rendered again for a 160x144 window and 4096 colours.
usage: gfx.py arenas|quant|extras [names]"""
import sys,os,inspect,re
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,ROOT+'/tools');os.chdir(ROOT)
import numpy as np
from PIL import Image
import quant
# colour index == Game Gear colour word 0000BBBBGGGGRRRR
quant.SMS=np.array([[(i&15)*17,(i>>4&15)*17,(i>>8)*17] for i in range(4096)],float)
W=lambda r,g,b:r|g<<4|b<<8
quant.FIX=[W(0,0,0),W(15,15,15),W(15,13,2),W(13,2,1)]
quant.LM=np.array([[.38,.85,-.28],[.74,-.85,-.40],[.20,0,.68]])*1.25
def pick(img,fixed,n=16):
    """k-means in the matching space, snapped to 12-bit colours, fixed entries kept"""
    px=quant.lab(img.reshape(-1,3));rs=np.random.RandomState(3);px=px[rs.choice(len(px),min(len(px),30000),False)]
    F=quant.lab(quant.SMS[fixed]);inv=np.linalg.inv(quant.LM);C=[*F]
    for _ in range(n-len(fixed)):
        d=((px[:,None]-np.array(C)[None])**2).sum(-1).min(1);C.append(px[rs.choice(len(px),p=d/d.sum())])
    C=np.array(C)
    for _ in range(40):
        a=((px[:,None]-C[None])**2).sum(-1).argmin(1)
        for k in range(len(fixed),n):
            if (a==k).any(): C[k]=px[a==k].mean(0)
            else: C[k]=px[rs.randint(len(px))]
    o=list(fixed)
    for c in C[len(fixed):]: r=np.clip(np.round(c@inv/17),0,15).astype(int);o.append(int(W(*r)))
    return o
quant.pick=pick
PW,PH,FW,FH,F=1440,80,256,48,1440/2/np.pi
HZ=76                       # horizon, in window pixels; panorama rows 16-95, floor rows 96-143
NF,NG,NL,SW,PC,PR=120,38,30,12,180,10    # floor tiles, panorama: common tiles, tiles per 12-column sector
NAMES_='CANAL GLACIER SHIPYARD HALL RINK CLOCK'.split()
def arenas_(names):
    import arenas as A
    A.PW,A.PH,A.F,A.HZ=PW,PH,F,HZ
    def fv(s,sun,sc,am,fog=0,fc=(0,0,0),pl=()):
        out=[]
        for k in range(33):
            a=k*np.pi/2/64;c,q=np.cos(a),np.sin(a)
            out.append(A.render(s,s.mats,[3,-A.ORB*q,A.EYE,A.ORB*c,a,0,0,F,96-HZ],[*sun,*sc,*am,0,1,0,fog,*fc,0],FW,FH,4,pl)[:,:,:3])
        return np.array(out)
    A.floor_views=fv;src=inspect.getsource(A.Ring.shoot);assert '16-HZ' in src
    for n in names: p,f=A.AR[n]();np.savez(f'gg/build/ar_{n}.npz',p=p.astype(np.float16),f=f.astype(np.float16));print(n,p.shape,f.shape,flush=True)
def quant_(names):
    import qarena as Q
    from quant import dither,tiles,show,prep,lab
    for n in names:
        z=np.load(f'gg/build/ar_{n}.npz');p=prep(z['p'].astype(float),.8,1.2);f=prep(z['f'].astype(float),.8,1.2)
        pal=pick(np.concatenate([p.reshape(-1,3),f[::4,::3,::3].reshape(-1,3)])[None],quant.FIX);P=lab(quant.SMS[pal]).astype(np.float32)
        ip=dither(p,pal,.22);ifl=dither(np.concatenate(list(f),0),pal,.35)
        T=tiles(ifl);U,inv,cnt=np.unique(T.reshape(-1,64),axis=0,return_inverse=True,return_counts=True);U=U.reshape(-1,8,8)
        C=Q.train(U,cnt,NF,P);a,fl=Q.assign(U,C,P);fm=(a|(fl<<9))[inv.ravel()].reshape(33,FH//8,FW//8)
        T=tiles(ip);Up,_,cp=np.unique(T.reshape(-1,64),axis=0,return_inverse=True,return_counts=True)
        G=Q.train(Up.reshape(-1,8,8),cp,NG,P,4000);Tg=T.reshape(PR,PC,8,8);D=[G];m=np.zeros((PR,PC),int);g=m.copy();sl=m.copy()
        for s in range(PC//SW):
            L=Tg[:,s*SW:s*SW+SW].reshape(-1,8,8);b0=Q.dmat(L,G,P).min(0).min(1)**.8;M=Q.dmat(L,L,P).min(0)**.8;S=[];b=b0.copy()
            for _ in range(NL): j=int(np.argmin(np.minimum(b[:,None],M).sum(0)));S.append(j);b=np.minimum(b,M[:,j])
            for _ in range(3):
                for k in range(NL): o=np.minimum(b0,M[:,[x for q,x in enumerate(S) if q!=k]].min(1));S[k]=int(np.argmin(np.minimum(o[:,None],M).sum(0)))
            D.append(L[S]);a,f_=Q.assign(L,np.concatenate([G,L[S]]),P);loc=a>=NG;R=slice(s*SW,s*SW+SW)
            sl[:,R]=np.where(loc,a+(s%3)*NL,a).reshape(PR,SW);m[:,R]=np.where(loc,a+s*NL,a).reshape(PR,SW);g[:,R]=f_.reshape(PR,SW)
        D=np.concatenate(D);assert len(D)<=512 and sl.max()<128
        for c in range(PC):
            have={}
            for q in range(24):
                for r in range(PR): cc=(c+q)%PC;assert have.setdefault(sl[r,cc],m[r,cc])==m[r,cc]
        np.savez(f'gg/build/qa_{n}.npz',pal=pal,FT=C,fm=fm,PT=D,pid=m,pfl=g,psl=sl);print(n,'floor',len(U),'->',len(C),'pano',len(Up),'->',len(D),flush=True)
        px=show(D,(m|(g<<9)).ravel(),pal,PC);S=np.zeros((80+48,1440,3),np.uint8);S[:80]=px
        for i,k in enumerate((0,8,16,24,32)): S[80:,i*260:i*260+256]=show(C,fm[k].ravel(),pal,FW//8)
        Image.fromarray(S).save(f'shots/gg_{n}.png')
def extras_():
    import extras as X
    from quant import dither,tiles,show,vq,prep
    X.SMS=quant.SMS;X.FIX=quant.FIX;X.pick=pick
    src=inspect.getsource(X.title)
    for a,b in(("256,192,5","160,144,6"),(".335,0]",".405,0]"),("'heavy',58,0","'heavy',36,0"),("'idle',200,1","'idle',126,1"),(",50,128,128,60,122)",",33,128,128,60,122)"),("184-122","141-122"),("0<=X<256 and Y<192","0<=X<160 and Y<144")): assert a in src,a;src=src.replace(a,b)
    exec(src,X.__dict__);t=X.title();pal=pick(t,quant.FIX);ix=dither(t,pal,.4);T,m=vq(ix,pal,360);np.savez('gg/build/title.npz',pal=pal,T=T,m=m)
    ims=[show(T,m,pal,20)]
    N=X.NAMES;al=np.concatenate([X.compose(*X.bust(n,74,24,32,ey=.02),*X.BGC[n]) for n in N],1);pal=pick(al,quant.FIX);ix=dither(al,pal,.4);np.savez('gg/build/port.npz',pal=pal,T=tiles(ix));ims.append(quant.SMS[pal][ix].astype(np.uint8))
    for n in N:
        al=X.compose(*X.bust(n,166,96,104,ey=-.08),*X.BGC[n]);pal=pick(al,quant.FIX);ix=dither(al,pal,.4);T,m=vq(ix,pal,156);np.savez(f'gg/build/bust_{n}.npz',pal=pal,T=T,m=m);ims.append(show(T,m,pal,12))
    S=np.zeros((144+110,760,3),np.uint8);S[:144,:160]=ims[0];S[:32,170:314]=ims[1]
    for i in range(6): S[146:250,i*100:i*100+96]=ims[2+i]
    Image.fromarray(S).save('shots/gg_x.png')
if __name__=='__main__':
    k=sys.argv[1];n=sys.argv[2:] or NAMES_
    arenas_(n) if k=='arenas' else quant_(n) if k=='quant' else extras_()
