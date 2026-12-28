/* minimal Master System for the browser build: Z80 + mode 4 VDP + PSG + Sega mapper */
#include "z80.h"
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;
__attribute__((visibility("default"))) u8 rom[1<<20];u32 px[256*192];float au[2048];
static u32 romsz,nau;static u8 ram[8192],vram[16384],cram[32],reg[16],bank[3],latch,first=1,code,rbuf,status,pad[2]={255,255};static u16 addr;static int line,lc,lp;static z80 c;
void*memset(void*d,int v,unsigned long n){u8*p=d;while(n--)*p++=v;return d;}
void*memcpy(void*d,const void*s,unsigned long n){u8*p=d;const u8*q=s;while(n--)*p++=*q++;return d;}
static u8 rd(void*u,u16 a){if(a>=0xC000)return ram[a&8191];if(a<0x400)return rom[a];return rom[((u32)bank[a>>14]*16384+(a&16383))%romsz];}
static void wr(void*u,u16 a,u8 v){if(a>=0xC000)ram[a&8191]=v;if(a>=0xFFFD)bank[a-0xFFFD]=v;}
static u16 tp[4]={1,1,1,1};static u8 vol[4]={15,15,15,15},nz,pl;static float ct[4];static u8 fl[4];static u16 lf=0x8000;
static void psg(u8 v){if(v&128){pl=(v>>4)&7;int ch=pl>>1;if(pl&1)vol[ch]=v&15;else if(ch==3){nz=v&7;lf=0x8000;}else tp[ch]=(tp[ch]&0x3F0)|(v&15);}
 else{int ch=pl>>1;if(pl&1)vol[ch]=v&15;else if(ch<3)tp[ch]=(tp[ch]&15)|((v&63)<<4);else nz=v&7;}}
static const float VT[16]={1,.794,.631,.501,.398,.316,.251,.2,.158,.126,.1,.079,.063,.05,.04,0};static float sr=44100;
static float sample(void){float o=0,k=223721.6f/sr;for(int i=0;i<3;i++){float p=tp[i]?tp[i]:1;ct[i]-=k;while(ct[i]<=0){ct[i]+=p;fl[i]^=1;}o+=p<2?VT[vol[i]]:p<5?0:(fl[i]?1:-1)*VT[vol[i]];}
 float p=(nz&3)==3?tp[2]:16<<(nz&3);if(p<1)p=1;ct[3]-=k;while(ct[3]<=0){ct[3]+=p;fl[3]^=1;if(fl[3]){u16 b=(nz&4)?((lf^(lf>>3))&1):lf&1;lf=(lf>>1)|(b<<15);}}o+=(lf&1?1:-1)*VT[vol[3]];o*=.13f;static float dc;dc+=(o-dc)*.004f;return o-dc;}
#ifdef GG
static u16 gcram[32];static u8 glatch,gst=255;
#endif
static u8 in(z80*z,u8 p){
#ifdef GG
 if(p==0)return gst;
#endif
 if(p<0x40)return 255;if(p<0x80)return line>218?line-6:line;if(p<0xC0){first=1;if(p&1){u8 s=status;status=0;lp=0;z->int_pending=0;return s;}u8 v=rbuf;rbuf=vram[addr&16383];addr++;return v;}
 if(p&1)return 0xF0|((pad[1]>>2)&15);return (pad[0]&63)|(pad[1]<<6);}
static void out(z80*z,u8 p,u8 v){if(p<0x40)return;if(p<0x80){psg(v);return;}if(p>=0xC0)return;
 if(!(p&1)){first=1;rbuf=v;if(code==3){
#ifdef GG
 if(addr&1)gcram[(addr>>1)&31]=glatch|v<<8;else glatch=v;
#else
 cram[addr&31]=v;
#endif
 }else vram[addr&16383]=v;addr++;return;}
 if(first){latch=v;first=0;addr=(addr&0xFF00)|v;return;}first=1;code=v>>6;addr=((v&63)<<8)|latch;if(code==0){rbuf=vram[addr&16383];addr++;}else if(code==2)reg[v&15]=latch;}
static u32 col(u8 v){return 0xFF000000|((v>>4&3)*85<<16)|((v>>2&3)*85<<8)|((v&3)*85);}
#ifdef GG
#define COL(i) (0xFF000000|((gcram[i]>>8&15)*17<<16)|((gcram[i]>>4&15)*17<<8)|((gcram[i]&15)*17))
#else
#define COL(i) col(cram[i])
#endif
static void draw(int y){u32*o=px+y*256;u8 pr[256],lo[256];if(!(reg[1]&64)){for(int x=0;x<256;x++)o[x]=0xFF000000;return;}
 int hs=(reg[0]&64)&&y<16?0:reg[8],vy=(y+reg[9])%224;const u8*nt=vram+((reg[2]&14)<<10)+(vy>>3)*64;
 for(int x=0;x<256;x++){int sx=(x-hs)&255;const u8*e=nt+(sx>>3)*2;u16 t=e[0]|e[1]<<8;int r=vy&7,b=sx&7;if(t&0x400)r=7-r;if(!(t&0x200))b=7-b;const u8*q=vram+(t&511)*32+r*4;
  u8 v=(q[0]>>b&1)|(q[1]>>b&1)<<1|(q[2]>>b&1)<<2|(q[3]>>b&1)<<3;pr[x]=v&&(t&0x1000);lo[x]=v|(t&0x800?16:0);}
 u8 used[256];memset(used,0,256);const u8*sat=vram+((reg[5]&0x7E)<<7);int n=0,h=reg[1]&2?16:8;
 for(int i=0;i<64;i++){int sy=sat[i];if(sy==0xD0)break;sy++;if(sy>240)sy-=256;if(y<sy||y>=sy+h)continue;if(++n>8){status|=64;break;}
  int x=sat[128+i*2]-(reg[0]&8?8:0);int t=sat[129+i*2]|(reg[6]&4?256:0);if(h==16)t&=~1;const u8*q=vram+t*32+(y-sy)*4;
  for(int b=7;b>=0;b--,x++){if(x<0||x>255||used[x])continue;u8 v=(q[0]>>b&1)|(q[1]>>b&1)<<1|(q[2]>>b&1)<<2|(q[3]>>b&1)<<3;if(!v)continue;used[x]=1;if(!pr[x])lo[x]=v|16;}}
 for(int x=0;x<256;x++)o[x]=COL(lo[x]);if(reg[0]&32)for(int x=0;x<8;x++)o[x]=COL(16+(reg[7]&15));}
void boot(u32 n,float rate){romsz=n;sr=rate;bank[0]=0;bank[1]=1;bank[2]=2;z80_init(&c);c.read_byte=rd;c.write_byte=wr;c.port_in=in;c.port_out=out;c.sp=0xDFF0;}
void nmi(void){z80_gen_nmi(&c);}
static float acc;
int frame(int p1,int p2){
#ifdef GG
 gst=p1&64?127:255;p1&=63;   /* bit 6 = START */
#endif
 pad[0]=~p1;pad[1]=~p2;nau=0;static unsigned long next;
 for(line=0;line<262;line++){next+=228;if(line==192)status|=128;if(line<=192){if(--lc<0){lc=reg[10];lp=1;}}else lc=reg[10];if(line<192)draw(line);
  while((long)(c.cyc-next)<0){if(((status&128)&&(reg[1]&32))||(lp&&(reg[0]&16))){if(!c.int_pending)z80_gen_int(&c,0xFF);}z80_step(&c);}
  acc+=sr/60/262;while(acc>=1){acc-=1;if(nau<2048)au[nau++]=sample();}}
 return nau;}
u8*romp(void){return rom;}u32*pxp(void){return px;}float*aup(void){return au;}u8*ramp(void){return ram;}
u8*regp(void){return reg;}u8*vrp(void){return vram;}
