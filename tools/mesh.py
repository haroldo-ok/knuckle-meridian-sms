import numpy as np, ctypes, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib=ctypes.CDLL(R+'/build/tracer.so')
F=lambda a:np.ascontiguousarray(a,np.float32)
P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def nrm(a): a=np.asarray(a,float); return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
class Mesh:
    def __init__(s): s.v=[];s.n=[];s.m=[]
    def grid(s,pts,mat,smooth=True,closed=True,caps=True):
        """pts [rings][sides][3] -> quads"""
        pts=np.asarray(pts,float);r,k,_=pts.shape
        if not closed: k-=1
        nx=np.roll(pts,-1,1); du=np.roll(pts,-1,1)-np.roll(pts,1,1)
        dv=np.gradient(pts,axis=0); N=nrm(np.cross(du,dv)); c=pts.mean(1,keepdims=True)
        if closed:
            flip=np.sum(N*(pts-c),-1).mean()<0
            if flip:N=-N
        for i in range(r-1):
            for j in range(k):
                j2=(j+1)%pts.shape[1]
                a,b,cc,d=pts[i,j],pts[i,j2],pts[i+1,j2],pts[i+1,j]
                na,nb,nc,nd=N[i,j],N[i,j2],N[i+1,j2],N[i+1,j]
                if not smooth: g=nrm(np.cross(b-a,d-a)); na=nb=nc=nd=g
                s.v+= [[a,b,cc],[a,cc,d]]; s.n+=[[na,nb,nc],[na,nc,nd]]; s.m+=[mat,mat]
        if caps and closed:
            for i,e in((0,1),(r-1,r-2)):
                cen=pts[i].mean(0); g=nrm(cen-pts[e].mean(0))
                for j in range(k):
                    s.v.append([cen,pts[i,j],pts[i,(j+1)%k]]);s.n.append([g,g,g]);s.m.append(mat)
    def poly(s,pts,mat):
        pts=np.asarray(pts,float);g=nrm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))
        for i in range(1,len(pts)-1): s.v.append([pts[0],pts[i],pts[i+1]]);s.n.append([g]*3);s.m.append(mat)
    def box(s,lo,hi,mat,M=None,o=None,top=None,taper=1.0):
        x0,y0,z0=lo;x1,y1,z1=hi;cx=(x0+x1)/2;cz=(z0+z1)/2
        t=lambda x,c:c+(x-c)*taper
        p=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[t(x0,cx),y1,t(z0,cz)],[t(x1,cx),y1,t(z0,cz)],[t(x1,cx),y1,t(z1,cz)],[t(x0,cx),y1,t(z1,cz)]],float)
        if M is not None:p=p@np.asarray(M)
        if o is not None:p=p+np.asarray(o)
        for i,f in enumerate(((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))): s.poly(p[list(f)],top if (top is not None and i==1) else mat)
    def tube(s,a,b,prof,mat,wide=None,n=12,smooth=True):
        """loft along a->b. prof: (t, r_wide, r_other)"""
        a=np.asarray(a,float);b=np.asarray(b,float);d=nrm(b-a)
        w=np.array([0,0,1.]) if wide is None else np.asarray(wide,float)
        w=w-d*np.dot(w,d)
        if np.linalg.norm(w)<1e-3: w=np.array([1.,0,0])-d*d[0]
        w=nrm(w);o=np.cross(d,w);th=np.arange(n)*2*np.pi/n
        s.grid([[a+(b-a)*t+w*np.cos(q)*rw+o*np.sin(q)*ro for q in th] for t,rw,ro in prof],mat,smooth)
    def ball(s,c,r,mat,M=None,n=12,k=8,smooth=True,lo=-90,hi=90):
        c=np.asarray(c,float);r=np.broadcast_to(np.asarray(r,float),3)
        g=[]
        for la in np.radians(np.linspace(lo,hi,k)):
            ring=np.array([[np.cos(la)*np.cos(q),np.sin(la),np.cos(la)*np.sin(q)] for q in np.arange(n)*2*np.pi/n])*r
            if M is not None: ring=ring@np.asarray(M)
            g.append(ring+c)
        s.grid(g,mat,smooth)
    def arrays(s): return F(s.v),F(s.n),np.ascontiguousarray(s.m,np.int32)
def render(mesh,mats,cam,env,w,h,ss,pl=()):
    v,n,m=mesh.arrays();out=np.zeros((h,w,7),np.float32);pl=F(pl).reshape(-1,7) if len(pl) else F([[0]*7])[:0]
    mats=F(mats);cam=F(cam);env=F(env)
    lib.render(len(m),P(v),P(n),P(m),P(mats),P(cam),P(env),len(pl),P(pl) if len(pl) else None,w,h,ss,P(out));return out
