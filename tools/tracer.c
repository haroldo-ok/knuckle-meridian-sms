// Small polygon ray tracer: BVH, smooth normals, sun shadow, AO, point lights, fog.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V norm(V a){float l=sqrtf(dot(a,a))+1e-20f;return mul(a,1/l);}
typedef struct{V a,e1,e2,n0,n1,n2;int m;}T;
typedef struct{V lo,hi;int l,r,s,n;}N;
static T*t;static int*ix;static N*nd;static int nn;static V*ce;
static int ax;
static int cmp(const void*a,const void*b){V p=ce[*(int*)a],q=ce[*(int*)b];float x=ax==0?p.x-q.x:ax==1?p.y-q.y:p.z-q.z;return x<0?-1:x>0;}
static void grow(N*n,V p){n->lo.x=fminf(n->lo.x,p.x);n->lo.y=fminf(n->lo.y,p.y);n->lo.z=fminf(n->lo.z,p.z);n->hi.x=fmaxf(n->hi.x,p.x);n->hi.y=fmaxf(n->hi.y,p.y);n->hi.z=fmaxf(n->hi.z,p.z);}
static int build(int s,int n){int id=nn++;N*q=&nd[id];q->lo=v(1e9,1e9,1e9);q->hi=v(-1e9,-1e9,-1e9);
 for(int i=0;i<n;i++){T*k=&t[ix[s+i]];grow(q,k->a);grow(q,add(k->a,k->e1));grow(q,add(k->a,k->e2));}
 q->s=s;q->n=n;q->l=q->r=-1;if(n<=4)return id;
 V d=sub(q->hi,q->lo);ax=d.x>d.y?(d.x>d.z?0:2):(d.y>d.z?1:2);qsort(ix+s,n,4,cmp);
 int h=n/2;int l=build(s,h);int r=build(s+h,n-h);nd[id].l=l;nd[id].r=r;nd[id].n=0;return id;}
static inline int box(N*n,V o,V i,float tm){float a=(n->lo.x-o.x)*i.x,b=(n->hi.x-o.x)*i.x,c=(n->lo.y-o.y)*i.y,d=(n->hi.y-o.y)*i.y,e=(n->lo.z-o.z)*i.z,f=(n->hi.z-o.z)*i.z;
 float lo=fmaxf(fmaxf(fminf(a,b),fminf(c,d)),fminf(e,f)),hi=fminf(fminf(fmaxf(a,b),fmaxf(c,d)),fmaxf(e,f));return hi>=fmaxf(lo,0)&&lo<tm;}
static int hit(V o,V d,float*tm,float*U,float*W,int any){V i=v(1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z));
 int st[64],sp=0,best=-1;st[sp++]=0;while(sp){N*n=&nd[st[--sp]];if(!box(n,o,i,*tm))continue;
  if(n->l<0){for(int k=0;k<n->n;k++){T*q=&t[ix[n->s+k]];V p=cross(d,q->e2);float de=dot(q->e1,p);if(fabsf(de)<1e-12f)continue;float iv=1/de;V s=sub(o,q->a);float u=dot(s,p)*iv;if(u<0||u>1)continue;V r=cross(s,q->e1);float w=dot(d,r)*iv;if(w<0||u+w>1)continue;float h=dot(q->e2,r)*iv;if(h>1e-4f&&h<*tm){*tm=h;best=ix[n->s+k];*U=u;*W=w;if(any)return best;}}}
  else{st[sp++]=n->l;st[sp++]=n->r;}}return best;}
static unsigned sd=1;static inline float rnd(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd>>8)*(1.f/16777216);}
/* cam: [0]=persp? [1..3]=eye [4..6]=target [7]=fov-tan or ortho half height, [8]=vertical shift(ndc)
   mats: per material 8 floats: r,g,b,emit,spec,shininess,noiseAmp,-
   env: sun dir3, sun col3, amb col3, rim, ao dist, ao rays, fog density, fog col3, softness
   pl: point lights n x 7: pos3 col3 radius
   out: rgb(3) alpha dommat shade depth per pixel */
void render(int n,const float*vt,const float*nm,const int*mi,const float*mats,const float*cam,const float*env,int npl,const float*pl,int w,int h,int ss,float*out){
 t=malloc(sizeof(T)*n);ix=malloc(4*n);nd=malloc(sizeof(N)*(2*n+2));ce=malloc(sizeof(V)*n);nn=0;sd=12345;
 for(int i=0;i<n;i++){const float*q=vt+9*i,*k=nm+9*i;V a=v(q[0],q[1],q[2]),b=v(q[3],q[4],q[5]),c=v(q[6],q[7],q[8]);t[i].a=a;t[i].e1=sub(b,a);t[i].e2=sub(c,a);t[i].n0=v(k[0],k[1],k[2]);t[i].n1=v(k[3],k[4],k[5]);t[i].n2=v(k[6],k[7],k[8]);t[i].m=mi[i];ce[i]=mul(add(add(a,b),c),1/3.f);ix[i]=i;}
 build(0,n);
 V eye=v(cam[1],cam[2],cam[3]),f=norm(sub(v(cam[4],cam[5],cam[6]),eye)),r=norm(cross(f,v(0,1,0))),u=cross(r,f);
 V sun=norm(v(env[0],env[1],env[2])),sc=v(env[3],env[4],env[5]),am=v(env[6],env[7],env[8]),fc=v(env[13],env[14],env[15]);
 int aon=(int)env[11];
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float cr=0,cg=0,cb=0,al=0,dp=0;int ms[64]={0};float sh[64]={0};
  for(int s=0;s<ss*ss;s++){float px=(x+((s%ss)+.5f)/ss-w*.5f)/(h*.5f),py=-(y+((s/ss)+.5f)/ss-h*.5f)/(h*.5f)+cam[8];V o,d;
   if(cam[0]>2.5f){ /* orbit floor view: eye cam[1..3], heading cam[4], focal px cam[7], first row below horizon cam[8] */
     float X=(x+((s%ss)+.5f)/ss-w*.5f)/cam[7],Y=-(y+((s/ss)+.5f)/ss+cam[8])/cam[7],c=cosf(cam[4]),q=sinf(cam[4]);o=eye;d=norm(v(X*c+q,Y,X*q-c));}
   else if(cam[0]>1.5f){ /* slit-scan panorama: eye slides round a circle of radius cam[1] */
     float a=(x+((s%ss)+.5f)/ss)/cam[7],Y=-(y+((s/ss)+.5f)/ss+cam[8])/cam[7],c=cosf(a),q=sinf(a);o=v(-cam[1]*q,cam[2],cam[1]*c);d=norm(v(q,Y,-c));}
   else if(cam[0]>0){o=eye;d=norm(add(f,add(mul(r,px*cam[7]),mul(u,py*cam[7]))));}else{o=add(eye,add(mul(r,px*cam[7]),mul(u,py*cam[7])));d=f;}
   V sn=sun;if(cam[0]>1.5f&&cam[0]<2.5f){float a=(x+.5f)/cam[7],c=cosf(a),q=sinf(a);sn=v(sun.x*c-sun.z*q,sun.y,sun.x*q+sun.z*c);}
   float tm=1e8,U,W;int k=hit(o,d,&tm,&U,&W,0);if(k<0)continue;T*q=&t[k];const float*m=mats+8*q->m;
   V p=add(o,mul(d,tm));V g=norm(cross(q->e1,q->e2));V nn_=norm(add(add(mul(q->n0,1-U-W),mul(q->n1,U)),mul(q->n2,W)));
   if(dot(g,d)>0)g=mul(g,-1);if(dot(nn_,g)<0)nn_=mul(nn_,-1);
   V op=add(p,mul(g,2e-3f));float ao=1;
   if(aon){int hc=0;for(int i=0;i<aon;i++){V a;do a=v(rnd()*2-1,rnd()*2-1,rnd()*2-1);while(dot(a,a)>1);a=norm(add(nn_,norm(a)));float tt=env[10],a1,a2;if(hit(op,a,&tt,&a1,&a2,1)>=0)hc++;}ao=1-hc/(float)aon;}
   V sj=norm(add(sn,mul(v(rnd()-.5f,rnd()-.5f,rnd()-.5f),env[16])));
   float nl=dot(nn_,sj),l=0,sp=0;if(nl>0){float tt=1e8,a1,a2;if(hit(op,sj,&tt,&a1,&a2,1)<0){l=nl;V hv=norm(sub(sj,d));sp=m[4]*powf(fmaxf(dot(nn_,hv),0),m[5]);}}
   V li=add(mul(am,ao*(.75f+.25f*nn_.y)),mul(sc,l));
   for(int i=0;i<npl;i++){const float*L=pl+7*i;V to=sub(v(L[0],L[1],L[2]),p);float di=sqrtf(dot(to,to));V td=mul(to,1/di);float c=dot(nn_,td);if(c<=0)continue;float tt=di-.05f,a1,a2;if(tt>0&&hit(op,td,&tt,&a1,&a2,1)>=0)continue;float at=c/(1+di*di/(L[6]*L[6]));li=add(li,mul(v(L[3],L[4],L[5]),at));}
   if(cam[0]>1.5f&&m[3]>.95f)li=v(.3f,.3f,.3f);
   float rim=env[9]*powf(1-fabsf(dot(nn_,d)),3)*fmaxf(nn_.y+.3f,0);
   V c=v(m[0]*li.x,m[1]*li.y,m[2]*li.z);c=add(c,v(m[0]*m[3]+sp+rim*.5f,m[1]*m[3]+sp+rim*.5f,m[2]*m[3]+sp+rim*.5f));
   float fg=1-expf(-tm*env[12]);if(m[3]>.9f)fg*=.4f;c=add(mul(c,1-fg),mul(fc,fg));
   cr+=c.x;cg+=c.y;cb+=c.z;al++;dp+=tm;ms[q->m]++;sh[q->m]+=(li.x+li.y+li.z)/3+sp+rim+m[3];}
  float*O=out+7*(y*w+x);int b=0;for(int i=1;i<64;i++)if(ms[i]>ms[b])b=i;
  if(al){O[0]=cr/al;O[1]=cg/al;O[2]=cb/al;O[6]=dp/al;O[4]=b;O[5]=sh[b]/ms[b];}else{O[0]=O[1]=O[2]=O[5]=0;O[4]=-1;O[6]=1e8;}O[3]=al/(ss*ss);}
 free(t);free(ix);free(nd);free(ce);}
