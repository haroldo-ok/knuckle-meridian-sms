import numpy as np,json,sys
from quant import SMS
A='CANAL GLACIER SHIPYARD HALL RINK CLOCK'.split();L=json.load(open('/tmp/ang.json'));v=np.memmap('/tmp/ang.raw',np.uint8,'r').reshape(-1,192,256,4)
z=np.load(f'build/qa_{A[L[0][10]]}.npz');pal=z['pal']
def cells(T,m,g):
    t=T[m];o=np.where((g&1)[...,None,None]>0,t[...,::-1],t);return np.where((g&2)[...,None,None]>0,o[...,::-1,:],o)
P=cells(z['PT'],z['pid'],z['pfl']).transpose(0,2,1,3).reshape(112,1920)
fm=z['fm'];F=cells(z['FT'],fm&511,fm>>9).transpose(0,1,3,2,4).reshape(64,64,384)
key=lambda a:a[...,0].astype(int)//85+a[...,1].astype(int)//85*4+a[...,2].astype(int)//85*16
P=pal[P];F=pal[F];kr=[round(64*8/(305.6*1.87/(28+8*r+4))) for r in range(8)]
out=[];prevB=None
for i,l in enumerate(L):
    k=key(v[i]);bd=k[16:60,8:]
    # nearest exact panorama offset
    best=None
    for d in sorted(range(-60,61),key=abs):
        B=l[3]+d;e=(bd[::3,::5]!=P[:44:3][:, (B+np.arange(8,256,5))%1920]).mean()
        if best is None or e<best[0]-1e-9: best=(e,d)
        if e<.03: break
    # floor: which angle / pan is on screen, by row, ignoring sprites
    def ferr(a,pan):
        er=[]
        for r in range(8):
            o=64+((pan*kr[r])>>6);er.append((k[128+r*8:136+r*8,8:]!=F[a,r*8:r*8+8][:,o+np.arange(8,256)]).mean())
        return er
    fb=None
    for da in(0,-1,1,-2,2,-3,3,-4,4):
        for dp in(0,-5,5,-4,4,-3,3,-2,2,-1,1,-10,10):
            p=l[5]+dp
            if min(64+((p*q)>>6) for q in kr)<0 or max(64+((p*q)>>6) for q in kr)>128: continue
            er=ferr((l[4]+da)&63,p);m=np.median(er)
            if fb is None or m<fb[0]-1e-9: fb=(m,da,dp,max(er))
            if m<.10:break
        if fb and fb[0]<.10:break
    if fb is None: fb=(1,0,0,1)
    out.append((best[1],round(best[0],2),fb[1],fb[2],round(float(fb[0]),2),round(float(fb[3]),2)))
np.save('/tmp/angout.npy',np.array(out));o=np.array(out)
bad=(np.arange(len(L))>4)&(o[:,1]>.2)&(np.array([l[9] for l in L])==0);fl=(o[:,4]>.25)&(np.arange(len(L))>4)
print(A[L[0][10]],'frames',len(L),'backdrop mismatches',bad.sum(),'floor mismatches',fl.sum(),'dropped',sum(l[7] for l in L))
# apparent camera jumps: displayed backdrop position between frames
B=np.array([l[3] for l in L])+o[:,0];j=np.abs(np.diff(B));print('biggest backdrop step px',j.max(),'steps>24:',(j>24).sum())
n=0
for i in range(len(L)):
    if bad[i] or fl[i] or (i and j[i-1]>24):
        print(L[i],out[i]);n+=1
        if n>25:break
