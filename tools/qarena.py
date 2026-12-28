"""360 arenas -> one 16-colour palette, a floor tile codebook, and a panorama whose tiles stream through a slot cache"""
import numpy as np, sys
from quant import *
import quant
quant.LM=np.array([[.38,.85,-.28],[.74,-.85,-.40],[.20,0,.68]])*1.25  # luma, red-green, blue-yellow
NF=84; NG=37; NL=22; SW=12; NB=125; WIN=36; PC=240; PR=14; FC_,FR_=48,8
def feat(T,P):
    r=P[T];b=(r[:,::2,::2]+r[:,1::2,::2]+r[:,::2,1::2]+r[:,1::2,1::2])/4
    return np.concatenate([r.reshape(len(T),-1)*.55,b.reshape(len(T),-1)*2],1).astype(np.float32)
def flips(T): return [T,T[:,:,::-1],T[:,::-1],T[:,::-1,::-1]]
def dmat(A,B,P):
    G=feat(B,P);g2=(G**2).sum(1)[None];o=[]
    for q in flips(A): F=feat(q,P);o.append(((F**2).sum(1)[:,None]+g2-2*F@G.T).clip(0))
    return np.array(o)
def train(U,w,K,P,seedn=2600):
    """U unique tiles, w weights -> K medoids"""
    if len(U)>seedn:
        rs=np.random.RandomState(1);i=np.argsort(-w)[:600];rest=np.setdiff1d(np.arange(len(U)),i);j=rs.choice(rest,seedn-600,False,w[rest]/w[rest].sum());s=np.concatenate([i,j]);ww=w[s].astype(float);ww[600:]=w[rest].sum()/(seedn-600)
        U=U[s];w=ww
    M=dmat(U,U,P).min(0)**.8*w[:,None].astype(np.float32);best=np.full(len(U),1e12,np.float32);S=[]
    for _ in range(min(K,len(U))):
        j=int(np.argmin(np.minimum(best[:,None],M).sum(0)));S.append(j);best=np.minimum(best,M[:,j])
    for _ in range(5):
        a=np.argmin(M[:,S],1);ch=0
        for k in range(len(S)):
            m=np.where(a==k)[0]
            if len(m)==0: S[k]=int(np.argmax(M[:,S].min(1)));ch=1;continue
            j=int(m[np.argmin(M[np.ix_(m,m)].sum(0))]);ch|=j!=S[k];S[k]=j
        if not ch:break
    return U[S]
def assign(T,C,P):
    a=[];f=[]
    for i in range(0,len(T),4000): D=dmat(T[i:i+4000],C,P);n=D.shape[1];k=D.min(0).argmin(1);a.append(k);f.append(D[:,np.arange(n),k].argmin(0))
    return np.concatenate(a),np.concatenate(f)
def slots(cols):
    """cols: [col]->set of tile ids. returns {(col,id):slot} or None if more than NB slots are needed"""
    use={}
    for c,s in enumerate(cols):
        for t in s: use.setdefault(t,[]).append(c)
    arcs=[]
    for t,cs in use.items():
        n=len(cs);gaps=[(cs[(i+1)%n]-cs[i]-1)%PC+1 if n>1 else PC for i in range(n)];br=[i for i in range(n) if gaps[i]>=WIN*1.0]
        if not br: arcs.append((t,0,PC,cs));continue
        for q in range(len(br)):
            i=(br[q]+1)%n;e=br[(q+1)%len(br)];m=[];k=i
            while True:
                m.append(cs[k])
                if k==e:break
                k=(k+1)%n
            arcs.append((t,m[0],min(PC,(m[-1]-m[0])%PC+WIN),m))
    occ=np.zeros((NB,PC),bool);out={}
    arcs.sort(key=lambda a:(-(a[2]==PC),a[1],-a[2]))
    for t,st,ln,m in arcs:
        ix=(st+np.arange(ln))%PC;fr=np.where(~occ[:,ix].any(1))[0]
        if not len(fr):return None
        # tightest fit: slot whose previous arc ended most recently
        gap=[next((g for g in range(PC) if occ[s,(st-1-g)%PC]),PC) for s in fr];s=int(fr[int(np.argmin(gap))]);occ[s,ix]=1
        for c in m: out[(c,t)]=s
    return out
def run(n):
    z=np.load(f'build/ar_{n}.npz');p=prep(z['p'].astype(float),.8,1.3);f=prep(z['f'].astype(float),.8,1.3)
    pal=pick(np.concatenate([p[::2,::2].reshape(-1,3),f[::8,::3,::3].reshape(-1,3)[::2]])[None],FIX);P=lab(SMS[pal]).astype(np.float32)
    ip=dither(p,pal,.35);ff=np.concatenate(list(f),0);ifl=dither(ff,pal,.5)
    # floor
    T=tiles(ifl);U,inv,cnt=np.unique(T.reshape(-1,64),axis=0,return_inverse=True,return_counts=True);U=U.reshape(-1,8,8)
    C=train(U,cnt,NF,P);a,fl=assign(U,C,P);inv=inv.ravel();fm=(a|(fl<<9))[inv].reshape(64,FR_,FC_)
    e_=np.abs(P[ifl.reshape(64,64,384)[1:32]]-P[ifl.reshape(64,64,384)[63:32:-1,:,::-1]]).sum(-1);print(n,'mirror mismatch px %.3f'%(e_>0).mean())
    for k in range(33,64): fm[k]=fm[64-k][:,::-1]^512
    # panorama
    T=tiles(ip);n0=len(T);Up,ip2,cp=np.unique(T.reshape(-1,64),axis=0,return_inverse=True,return_counts=True);Up=Up.reshape(-1,8,8)
    G=train(Up,cp,NG,P,4000);Tg=T.reshape(PR,PC,8,8);D=[G];m=np.zeros((PR,PC),int);g=m.copy();sl=m.copy()
    for s in range(PC//SW):
        L=Tg[:,s*SW:s*SW+SW].reshape(-1,8,8);b0=dmat(L,G,P).min(0).min(1)**.8;M=dmat(L,L,P).min(0)**.8;S=[];b=b0.copy()
        for _ in range(NL): j=int(np.argmin(np.minimum(b[:,None],M).sum(0)));S.append(j);b=np.minimum(b,M[:,j])
        for _ in range(3):
            for k in range(NL):
                o=np.minimum(b0,M[:,[x for q,x in enumerate(S) if q!=k]].min(1));S[k]=int(np.argmin(np.minimum(o[:,None],M).sum(0)))
        D.append(L[S]);a,f_=assign(L,np.concatenate([G,L[S]]),P);loc=a>=NG
        sl[:,s*SW:s*SW+SW]=np.where(loc,a+(s%4)*NL,a).reshape(PR,SW);m[:,s*SW:s*SW+SW]=np.where(loc,a+s*NL,a).reshape(PR,SW);g[:,s*SW:s*SW+SW]=f_.reshape(PR,SW)
    D=np.concatenate(D)
    mx=0
    for c in range(PC):
        have={}
        for q in range(36):
            for r in range(PR): cc=(c+q)%PC;assert have.setdefault(sl[r,cc],m[r,cc])==m[r,cc]
        new=sum(1 for t in set(m[:,(c+36)%PC]) if t not in have.values());mx=max(mx,new)
    print(n,'floor tiles',len(U),'->',len(C),'| pano',len(Up),'->',len(D),'max new/col',mx,flush=True)
    np.savez(f'build/qa_{n}.npz',pal=pal,FT=C,fm=fm,PT=D,pid=m,pfl=g,psl=sl)
    from PIL import Image
    px=show(D,(m|(g<<9)).ravel(),pal,PC);S=Image.new('RGB',(960,112*2+128),(0,0,0));I=Image.fromarray(px);S.paste(I.crop((0,0,960,112)),(0,0));S.paste(I.crop((960,0,1920,112)),(0,112))
    for i,k in enumerate((0,11,22,33)): S.paste(Image.fromarray(show(C,fm[k].ravel(),pal,FC_)),(i%2*480,224+i//2*64))
    S.save(f'shots/qa_{n}.png')
if __name__=='__main__':
    for n in sys.argv[1:] or 'CANAL GLACIER SHIPYARD HALL RINK CLOCK'.split(): run(n)
