import numpy as np
SMS=np.array([[r*85,g*85,b*85] for b in range(4) for g in range(4) for r in range(4)],float) # index = sms colour byte
B=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
LW=np.array([.9,1.25,.75])
LM=None
def lab(x): return np.asarray(x,float)*LW if LM is None else np.asarray(x,float)@LM
def pick(img,fixed,n=16):
    px=lab(img.reshape(-1,3))[::3];C=lab(SMS);D=((px[:,None]-C[None])**2).sum(-1)**.75
    # also credit ordered-dither mixes: error to segment midpoint handled by dithering later
    ch=list(fixed);best=D[:,ch].min(1)
    while len(ch)<n:
        g=[np.minimum(best,D[:,i]).sum() if i not in ch else 1e18 for i in range(64)];i=int(np.argmin(g));ch.append(i);best=np.minimum(best,D[:,i])
    for _ in range(4):
        for k in range(len(fixed),n):
            o=D[:,[c for j,c in enumerate(ch) if j!=k]].min(1);g=[np.minimum(o,D[:,i]).sum() if i not in ch or i==ch[k] else 1e18 for i in range(64)];ch[k]=int(np.argmin(g))
    return ch
def dither(img,pal,amt=.8):
    """two-colour ordered dither: for each pixel pick best pair/ratio"""
    h,w,_=img.shape;P=lab(SMS[pal]);px=lab(img).reshape(-1,3);n=len(pal)
    th=np.tile(B,(h//4+1,w//4+1))[:h,:w].reshape(-1)
    best=np.full(len(px),1e18);o=np.zeros(len(px),int)
    for i in range(n):
        for j in range(i,n):
            d=P[j]-P[i];L=(d*d).sum()
            if i==j: t=np.zeros(len(px));pen=0
            else:
                if L>150**2: continue
                t=np.clip(((px-P[i])@d)/L,0,1);t=np.round(t*4)/4;pen=L*.10*(t*(1-t)*4)/amt
            e=((px-(P[i]+t[:,None]*d))**2).sum(1)+pen
            k=e<best;best[k]=e[k];o[k]=np.where(t[k]>th[k],j,i)
    return o.reshape(h,w)
def tiles(ix): h,w=ix.shape;return ix.reshape(h//8,8,w//8,8).swapaxes(1,2).reshape(-1,8,8)
def vq(ix,pal,K,w=None,seed=0,fixed=()):
    """reduce to K tiles (with H/V flips) by k-medoids on perceptual distance. returns tiles[K], map entries"""
    T=tiles(ix);P=lab(SMS[pal]);n=len(T)
    def feat(t):
        r=P[t];b=(r[:,::2,::2]+r[:,1::2,::2]+r[:,::2,1::2]+r[:,1::2,1::2])/4
        return np.concatenate([r.reshape(len(t),-1)*.55,b.reshape(len(t),-1)*2],1).astype(np.float32)
    F0=feat(T);D=np.zeros((4,n,n),np.float32)
    for f in range(4):
        q=T[:,:,::-1] if f&1 else T;q=q[:,::-1] if f&2 else q;G=feat(q);D[f]=((F0**2).sum(1)[:,None]+(G**2).sum(1)[None]-2*F0@G.T).clip(0)
    M=D.min(0);M=M**.8
    if w is not None: M=M*np.asarray(w)[:,None]
    # greedy facility location then swaps
    best=np.full(n,1e12);S=[]
    u=[];
    for _ in range(min(K,n)):
        g=np.minimum(best[:,None],M).sum(0);j=int(np.argmin(g));
        if S and best.max()<1e-3:break
        S.append(j);best=np.minimum(best,M[:,j])
    for _ in range(6):
        a=np.argmin(M[:,S],1);ch=False
        for k in range(len(S)):
            m=np.where(a==k)[0]
            if len(m)==0:
                j=int(np.argmax(M[:,S].min(1)));S[k]=j;ch=True;continue
            j=int(m[np.argmin(M[np.ix_(m,m)].sum(0))])
            if j!=S[k]:S[k]=j;ch=True
        if not ch:break
    a=np.argmin(M[:,S],1);f=np.array([int(np.argmin(D[:,i,S[a[i]]])) for i in range(n)])
    return T[S],a|(f<<9)
def enc(t): # 8x8 idx -> 32 bytes planar
    o=bytearray()
    for r in t:
        for p in range(4): o.append(int(sum(((int(v)>>p)&1)<<(7-x) for x,v in enumerate(r))))
    return bytes(o)
def show(T,m,pal,w):
    h=len(m)//w;o=np.zeros((h*8,w*8),int)
    for i,e in enumerate(m):
        t=T[e&511];t=t[:,::-1] if e&512 else t;t=t[::-1] if e&1024 else t;o[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=t
    return SMS[pal][o].astype(np.uint8)
FIX=[0,63,15,3]   # black white yellow red
def prep(a,g=.85,sat=1.15):
    a=a.clip(0,1)**g*255;m=a.mean(-1,keepdims=True);return (m+(a-m)*sat).clip(0,255)
if __name__=='__main__':
    from PIL import Image
    s=Image.new('RGB',(960,352))
    for i,n in enumerate('CANAL GLACIER SHIPYARD HALL RINK CLOCK'.split()):
        a=prep(np.load(f'build/st_{n}.npy'));pal=pick(a,FIX);ix=dither(a,pal);W=np.where(np.arange(880)//40>=15,1.7,1);T,m=vq(ix,pal,209,W)
        np.savez(f'build/q_{n}.npz',pal=pal,T=T,m=m);o=show(T,m,pal,40);s.paste(Image.fromarray(o),(i%3*320,i//3*176));print(n,len(np.unique(tiles(ix).reshape(880,-1),axis=0)))
    s.resize((1920,704),0).save('shots/q.png')
