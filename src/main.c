/* KNUCKLE MERIDIAN - an original one-on-one fighter for the Sega Master System */
#include "SMSlib.h"
#include "PSGlib.h"
#include "../gen/assets.h"
#include "data.h"
#include "trig.h"
SMS_EMBED_SEGA_ROM_HEADER(9999,0);
SMS_EMBED_SDSC_HEADER(2,0,2026,12,22,"Claude","Knuckle Meridian","Prerendered 3D fighter");

#define U 1
#define D 2
#define L 4
#define R 8
#define B1 16
#define B2 32
#define GROUND 170
#define FR(c,f,l) frame_dir[((u16)(c)*NFRAMES+(f))*2+(l)]
enum{IDLE,WALKF,WALKB,CROUCH,JUMP,ATTACK,GUARD,HIT,FALL,DOWN,GETUP,SIDE,DASHF,DASHB,WIN};
typedef struct{
 s16 x,z,y,v,vy;                      /* ring position, height, speed: 1/16 px */
 u8 h,va;                             /* heading and direction of travel, 256 = full turn */
 u8 sx,sy,sdir,ut,dt,wall;
 u8 ch,face,st,step,tm,mv,done,hp,hpd,wins,inv,stun,buf,jug,combo,held,press,tapk,tapt,anim,want,low,hitby;
 /* tile streaming */
 u8 buf_on,loading,left,jbank,shown,next;const u8*jsrc;u16 jdst;
 u8 np[2];
}Fighter;
Fighter f[2];
u8 offs[2][2][36];
u8 saty[64],satxn[128],satn;
u8 game_state,mode,skill,stage_no,round_no,timer,ttick,cpu2,winner,fcount,paused,hitstop,shake;
u8 ladder;
u8 sktype,skt,skx,sky_;
u16 keys,prevk;u8 pk[2],pp[2];
u16 rng=0x1234;
/* --- orbit camera --- */
u16 camA,bscroll;                     /* heading in panorama px (1920 = full turn), left edge of the view */
u16 camcol;s16 pan;u8 ang,axis_,near_px,cam_go,cam_lock,vram_busy,stbank;
s16 cam_spin;u8 focus;
u16 cache[128];u16 colb[2][14];u8 coln[2],cbn;
const u8*fl_src[8];u8 fl_bank,sh_next[8],sh_now[8];
/* queued name-table writes: VRAM is only touched before the first floor interrupt */
u16 qa[64],qv[64];u8 qh,qt;
const u8*gl_src;u16 gl_dst;
const u8*up_src;u8 up_n;
u8 frames_total;   /* counts video frames in ISR for lag checks */
volatile u8 vcount_;u8 maxlag;u16 livef,lagn;

static u8 rnd(void){rng^=rng<<7;rng^=rng>>9;rng^=rng<<8;return (u8)rng;}

#define PX(v) ((s8)((u16)((v)<<4)>>8))
#define P7(v) ((s8)((u16)((v)<<1)>>8))
/* signed 8x8 multiply from a quarter-square table kept in RAM at D000 (low bytes) / D100 (high bytes) */
s16 smul(s8 a,s8 b) __naked{__asm
 ld h,a
 xor l
 ld c,a
 ld a,h
 or a
 jp p,1$
 neg
1$:
 ld h,a
 ld a,l
 or a
 jp p,2$
 neg
2$:
 ld l,a
 add a,h
 ld b,a
 ld a,h
 sub l
 jr nc,3$
 neg
3$:
 ld l,b
 ld h,#0xD0
 ld e,(hl)
 inc h
 ld d,(hl)
 ld l,a
 ld b,(hl)
 dec h
 ld a,e
 sub (hl)
 ld e,a
 ld a,d
 sbc a,b
 ld d,a
 bit 7,c
 ret z
 xor a
 sub e
 ld e,a
 sbc a,a
 sub d
 ld d,a
 ret
__endasm;}
static void smul_init(void){u16 i,q=0;for(i=0;i<256;i++){q=(i*i)>>2;((u8*)0xD000)[i]=(u8)q;((u8*)0xD100)[i]=q>>8;}}
/* ---------- fast tile upload: ROM stores 3 bitplanes, 4th plane selects the player's half of the palette ---------- */
static void up1_fast(void) __naked{__asm
 ld hl,(_up_src)
 ld a,(_up_n)
 ld d,a
 ld c,#0xBE
 xor a
1$:
 .rept 16
 outi
 outi
 outi
 out (0xBE),a
 .endm
 dec d
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void up2_fast(void) __naked{__asm
 ld hl,(_up_src)
 ld a,(_up_n)
 ld d,a
1$:
 .rept 16
 ld a,(hl)
 ld e,a
 out (0xBE),a
 inc hl
 ld a,(hl)
 out (0xBE),a
 or e
 ld e,a
 inc hl
 ld a,(hl)
 out (0xBE),a
 or e
 out (0xBE),a
 inc hl
 .endm
 dec d
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void up1_slow(void) __naked{__asm
 ld hl,(_up_src)
 ld a,(_up_n)
 ld d,a
 ld c,#0xBE
1$:
 ld e,#16
2$:
 xor a
 outi
 nop
 nop
 nop
 nop
 outi
 nop
 nop
 nop
 nop
 outi
 nop
 nop
 nop
 nop
 nop
 out (0xBE),a
 dec e
 jp nz,2$
 dec d
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void up2_slow(void) __naked{__asm
 ld hl,(_up_src)
 ld a,(_up_n)
 ld d,a
1$:
 ld b,#16
2$:
 ld a,(hl)
 ld e,a
 out (0xBE),a
 inc hl
 ld a,(hl)
 nop
 nop
 out (0xBE),a
 or e
 ld e,a
 inc hl
 ld a,(hl)
 out (0xBE),a
 or e
 nop
 nop
 nop
 nop
 out (0xBE),a
 inc hl
 djnz 2$
 dec d
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void sat_copy(void) __naked{__asm
 ld a,#0x00
 out (0xBF),a
 ld a,#0x7F
 out (0xBF),a
 ld hl,#_saty
 ld c,#0xBE
 .rept 48
 outi
 .endm
 ld a,#0x80
 out (0xBF),a
 ld a,#0x7F
 out (0xBF),a
 ld hl,#_satxn
 .rept 92
 outi
 .endm
 ret
__endasm;}

u8 hs_now,split_on,aud_done;volatile u8 mute;u16 aud_ticks;
void music_tick(void);
/* runs every vertical blank, even when the game loop is late: puts the backdrop scroll and the floor split back */
static void isr(void) __naked{__asm
 ld hl,#_vcount_
 inc (hl)
 ld a,(_aud_done)
 or a
 call z,_music_tick
 xor a
 ld (_aud_done),a
 ld a,(_split_on)
 or a
 ret z
 ld a,(_hs_now)
 out (0xBF),a
 ld a,#0x88
 out (0xBF),a
 ld a,#63
 out (0xBF),a
 ld a,#0x8A
 out (0xBF),a
 ret
__endasm;}
/* Music and sound effects run entirely from interrupts, once per video frame, whatever the game loop is doing.
   In a fight the tick hangs off the scanline interrupt half way down the floor, clear of the vertical blank that
   tile uploads need; everywhere else (and if that line is ever missed) the frame interrupt does it.
   The interrupted code may have any ROM bank mapped and any register live, so both are put back. */
static void psg_run(void){PSGFrame();PSGSFXFrame();}
void music_tick(void) __naked{__asm
 ld a,(_mute)
 or a
 ret nz
 push bc
 push de
 push hl
 push iy
 ld hl,(_aud_ticks)
 inc hl
 ld (_aud_ticks),hl
 ld a,(0xFFFF)
 push af
 ld a,#2
 ld (0xFFFF),a
 call _psg_run
 pop af
 ld (0xFFFF),a
 pop iy
 pop hl
 pop de
 pop bc
 ret
__endasm;}
/* the game loop only starts and stops sounds; the player's state is changed with interrupts held off */
#define DI __asm__("di")
#define EI __asm__("ei")
static void music(void*m){DI;PSGPlay(m);EI;}
static void jingle(void*m){DI;PSGPlayNoRepeat(m);EI;}
static void sfx(void*s){DI;PSGSFXPlay(s,SFX_CHANNELS2AND3);EI;}
static void music_stop(void){DI;PSGStop();EI;}

/* ---------- streaming ---------- */
static void job(u8 i){
 Fighter*p=i?&f[1]:&f[0];const Ref*r;const u8*q;u8 n,b;u8*o;u8 w;
 if(p->loading)return;w=p->want|(p->face<<7);if(w==p->shown||p->ch>5)return;
 r=&FR(p->ch,p->want,p->face);SMS_mapROMBank(r->bank);q=r->p;n=*q++;b=p->buf_on^1;
 p->np[b]=n;o=offs[i][b];memcpy(o,q,n<<1);q+=n<<1;
 p->jsrc=q;p->jbank=r->bank;p->left=n;p->next=w;p->loading=1;
 p->jdst=0x4000|((256+(i?72:0)+(b?36:0))<<5);
}
static void pump(u8 i,u8 n,u8 fast){
 Fighter*p=&f[i];
 if(!p->loading)return;
 if(n>p->left)n=p->left;
 SMS_mapROMBank(p->jbank);up_src=p->jsrc;up_n=n;
 SMS_setAddr(p->jdst);
 if(fast){if(i)up2_fast();else up1_fast();}else{if(i)up2_slow();else up1_slow();}
 p->jsrc=up_src;p->jdst+=(u16)n<<6;
 if(!(p->left-=n)){p->loading=0;p->buf_on^=1;p->shown=p->next;}
}
static void stream_all(void){ /* display off */
 u8 i;for(i=0;i<2;i++){if(f[i].ch>5)continue;f[i].loading=0;f[i].shown=0xFF;job(i);pump(i,18,0);}
}
static const u8 ttab[4]={0,36,72,108};
const u8*pf_o;u8*pf_xn;u8*pf_yy;u8 pf_x,pf_t,pf_y,pf_n;
/* offsets (dx,dy)* -> sprite table; sprites that would wrap round a screen edge are parked off-screen */
static void pf_emit(void) __naked{__asm
 exx
 ld hl,(_pf_yy)
 ld a,(_pf_y)
 ld c,a
 ld a,(_pf_n)
 ld b,a
 exx
 ld hl,(_pf_o)
 ld de,(_pf_xn)
 ld a,(_pf_x)
 ld c,a
 ld a,(_pf_t)
 ld b,a
1$:
 ld a,(hl)
 add a,c
 ld (de),a
 inc de
 ex de,hl
 ld (hl),b
 ex de,hl
 inc de
 sbc a,a
 inc b
 inc b
 xor (hl)
 inc hl
 jp m,2$
 ld a,(hl)
 inc hl
 exx
 add a,c
 ld (hl),a
 inc hl
 dec b
 exx
 jp nz,1$
 ret
2$:
 inc hl
 exx
 ld (hl),#224
 inc hl
 dec b
 exx
 jp nz,1$
 ret
__endasm;}
static void put_fighter(u8 i){
 static const Fighter*p;static u8 n,k;p=i?&f[1]:&f[0];k=i<<1;
 if(p->ch>5)return;
 if(p->buf_on){k++;n=p->np[1];}else n=p->np[0];
 if(!n)return;if(satn+n>46)n=46-satn;
 pf_o=(const u8*)offs+ttab[k];pf_t=ttab[k];pf_n=n;pf_x=p->sx;
 pf_y=p->sy-1-(p->y?(u8)((u16)(p->y<<4)>>8):0);pf_yy=saty+satn;pf_xn=satxn+satn+satn;satn+=n;
 pf_emit();
}
/* ring position -> screen: across the view scales with depth, depth moves the feet up or down */
s8 pj_c,pj_s,pj_x,pj_z,pj_b,pj_pan;const Fighter*pj_p;
static void project1(void) __naked{__asm
 ld hl,(_pj_p)
 ld e,(hl)
 inc hl
 ld d,(hl)
 inc hl
 ld a,(hl)
 inc hl
 ld h,(hl)
 ld l,a
 add hl,hl
 add hl,hl
 add hl,hl
 add hl,hl
 ld a,h
 ld (_pj_z),a
 ex de,hl
 add hl,hl
 add hl,hl
 add hl,hl
 add hl,hl
 ld a,h
 ld (_pj_x),a
 ld hl,(_pj_s)
 call _smul
 push de
 ld hl,(_pj_c)
 ld a,(_pj_z)
 call _smul
 pop hl
 ex de,hl
 or a
 sbc hl,de
 add hl,hl
 ld a,h
 sra a
 sra a
 sra a
 ld b,a
 sra a
 sra a
 add a,b
 cp #17
 jp m,1$
 ld a,#16
1$:
 ld (_pj_b),a
 ld hl,(_pj_c)
 ld a,(_pj_x)
 call _smul
 push de
 ld hl,(_pj_s)
 ld a,(_pj_z)
 call _smul
 pop hl
 add hl,de
 add hl,hl
 ld a,(_pj_pan)
 ld b,a
 ld a,h
 sub b
 jp po,2$
 ld a,h
 or a
 ld a,#112
 jp p,3$
 ld a,#-112
 jp 3$
2$:
 or a
 jp m,4$
 cp #112
 jr c,3$
 ld a,#112
 jp 3$
4$:
 cp #-112
 jr nc,3$
 ld a,#-112
3$:
 push af
 ld hl,(_pj_b)
 call _smul
 ex de,hl
 add hl,hl
 pop af
 add a,h
 ld (_pj_x),a
 ret
__endasm;}
static void project(void){
 pj_c=CS(ang);pj_s=SN(ang);pj_pan=(s8)pan;
 pj_p=&f[0];project1();f[0].sy=GROUND+pj_b;f[0].sx=(u8)(pj_x<-114?-114:pj_x>114?114:pj_x)+128;
 pj_p=&f[1];project1();f[1].sy=GROUND+pj_b;f[1].sx=(u8)(pj_x<-114?-114:pj_x>114?114:pj_x)+128;
}
static void build(void){
 u8 n;
 satn=0;if(game_state>=3)project();
 if(skt){
  if(skx>16&&skx<240){u8 t=144+(sktype<<3)+(skt<5?4:0);saty[0]=saty[1]=sky_;satxn[0]=skx-8;satxn[1]=t;satxn[2]=skx;satxn[3]=t+2;satn=2;}
  skt--;}
 /* nearer fighter in front; share the 8-per-line limit by alternating now and then */
 n=f[1].sy>f[0].sy+2?1:f[0].sy>f[1].sy+2?0:fcount&1;if((fcount&3)==3)n^=1;
 put_fighter(n);put_fighter(n^1);
 saty[satn]=0xD0;
 job(0);job(1);
}
static void pads(void){
 u8 i,n;u16 k=SMS_getKeysStatus();
 for(i=0;i<2;i++){n=(u8)(i?(k>>6):k)&63;pp[i]=n&~pk[i];pk[i]=n;}
}
static u8 atan8(s16 y,s16 x){
 u8 r,q=0;u16 a,b;
 if(x<0){a=-x;q|=1;}else a=x;if(y<0){b=-y;q|=2;}else b=y;
 if(!a&&!b)return 0;
 while((a|b)>1023){a>>=1;b>>=1;}
 r=b<=a?at[(b<<5)/a]:64-at[(a<<5)/b];
 if(q&1)r=128-r;if(q&2)r=-r;return r;
}
/* 1/16 px -> px and product -> px, as left shifts plus a byte move (right shifts are loops on a Z80) */
static u8 hyp8(s8 a,s8 b){u8 x=a<0?-a:a,y=b<0?-b:b;if(x<y){u8 q=x;x=y;y=q;}y>>=1;y-=y>>2;x+=y;return x<y?255:x;}
/* >>7 by doubling and taking the high byte */
static s8 r7(s16 v){v+=64;v<<=1;return (s8)(v>>8);}
static void move(Fighter*p,s8 v,u8 a){if(v){p->x+=r7(smul(v,CS(a)));p->z+=r7(smul(v,SN(a)));}}

/* floor rows get their own sub-tile scroll so the ground slides in perspective */
static void line_isr(void){}
/* build.sh points the interrupt vector here: floor rows are served in ~200 cycles, frame interrupts go on to SMSlib */
void fast_isr(void) __naked{__asm
 push af
 in a,(0x7E)
 cp #192
 jr c,1$
 pop af
 jp _SMS_isr
1$:
 in a,(0xBF)
 ld a,(_vram_busy)
 or a
 jr nz,2$
 in a,(0x7E)
 sub #124
 jr c,3$
 rrca
 rrca
 rrca
 and #0x1F
 cp #8
 jr nc,2$
 push hl
 push af
 ld hl,#_sh_now
 add a,l
 ld l,a
 adc a,h
 sub l
 ld h,a
 ld a,(hl)
 out (0xBF),a
 ld a,#0x88
 out (0xBF),a
 pop af
 pop hl
 cp #3
 jr nz,2$
 ld a,#1
 ld (_aud_done),a
 ei                       ; later floor rows may interrupt the music
 call _music_tick
2$:
 pop af
 ei
 reti
3$:                       ; line 63: from here on, one interrupt per floor row
 ld a,#7
 out (0xBF),a
 ld a,#0x8A
 out (0xBF),a
 pop af
 ei
 reti
__endasm;}
/* 8 rows x 32 cells of prerendered floor view, paced for active display */
static void floor_blit(void) __naked{__asm
 push ix
 ld ix,#_fl_src
 ld de,#0x7C00
1$:
 ld a,e
 out (0xBF),a
 ld a,d
 out (0xBF),a
 ld l,0(ix)
 ld h,1(ix)
 inc ix
 inc ix
 ld bc,#0x40BE
2$:
 outi
 jp nz,2$
 ld hl,#64
 add hl,de
 ex de,hl
 ld a,d
 cp #0x7E
 jp nz,1$
 pop ix
 ret
__endasm;}
const u8*wc_src;u16 wc_dst;
static void col_blit(void) __naked{__asm
 ld hl,(_wc_src)
 ld de,(_wc_dst)
 ld bc,#0x0EBE
1$:
 ld a,e
 out (0xBF),a
 ld a,d
 out (0xBF),a
 ld a,(hl)
 inc hl
 out (0xBE),a
 ld a,e
 add a,#64
 ld e,a
 ld a,d
 adc a,#0
 ld d,a
 ld a,(hl)
 inc hl
 out (0xBE),a
 djnz 1$
 ret
__endasm;}
/* one background tile, src in up_src */
static void tile_blit(void) __naked{__asm
 ld hl,(_up_src)
 ld bc,#0x20BE
1$:
 outi
 jp nz,1$
 ret
__endasm;}
/* the other three tiles of a 2x2 glyph, straight on from tile_blit */
static void tile_blit2(void) __naked{__asm
 ld bc,#0x60BE
1$:
 outi
 jp nz,1$
 ret
__endasm;}
/* bring panorama column j (unwrapped) into the slot cache; its map cells go to colb[n] */
static u8 load_col(u16 j,u8 n){
 const u16*m;u8 r,s,k=0;u16 e,t;u16*o=colb[n];
 SMS_mapROMBank(stbank);m=(const u16*)(0x8000+(j%240)*56);coln[n]=(u8)j&31;
 for(r=14;r;r--){*o++=e=*m++;t=*m++;s=(u8)(t>>9);t&=511;
  if(cache[s]!=t){cache[s]=t;up_src=(const u8*)(0x8000+(t<<5));SMS_setAddr(0x4000|((e&511)<<5));SMS_mapROMBank(stbank+1);tile_blit();SMS_mapROMBank(stbank);k++;}}
 return k;
}
static void put_col(u8 n){wc_src=(const u8*)colb[n];wc_dst=0x7880|(coln[n]<<1);col_blit();}
static void floor_plan(void){
 u8 a=ang&63,r;const u8*s;
 if(a==63){fl_bank=stbank+1;s=(const u8*)(0x8000+15360);}
 else{fl_bank=stbank+2;while(a>=21){a-=21;fl_bank++;}s=(const u8*)(0x8000+(u16)a*768);}
 for(r=0;r<8;r++){u8 o=64+(s8)(smul((s8)pan,krow[r])>>6),c=(u8)(o+7)>>3;sh_next[r]=(c<<3)-o;fl_src[r]=s+(c<<1);s+=96;}
}
static void set_ang(void){ang=(u8)(((camA%1920)<<1)/15);}
static u8 cam_plan(void){
 s16 d,p;u16 b,c;u8 k=0,go=0;
 cbn=0;
 if(cam_spin){camA+=cam_spin;go=1;}
 else{
  s8 e=axis_-ang;if(e>64||e<-64)e+=128;
  if(e>1||e<-1){d=(s16)e*15>>4;if(d>14)d=14;else if(d<-14)d=-14;if(!d)d=e>0?1:-1;camA+=d;go=1;}
 }
 {s16 x=focus<2?PX(f[focus].x):(PX(f[0].x)+PX(f[1].x))>>1,z=focus<2?PX(f[focus].z):(PX(f[0].z)+PX(f[1].z))>>1;
  p=P7(smul((s8)x,CS(ang))+smul((s8)z,SN(ang)));if(p>48)p=48;if(p<-48)p=-48;}
 if(p!=pan){d=p-pan;if(d>5)d=5;if(d<-5)d=-5;if(go||d>1||d<-1){pan+=d;go=1;}}
 if(!go)return 0;
 set_ang();
 b=camA-128+((pan*3)>>3);c=b>>3;
 while(camcol!=c&&cbn<2&&k<5){
  if((s16)(c-camcol)>0){camcol++;k+=load_col(camcol+32,cbn++);}
  else{camcol--;k+=load_col(camcol+1,cbn++);}
 }
 if(camcol!=c)b=(s16)(c-camcol)>0?(camcol<<3)+7:camcol<<3;
 bscroll=b;floor_plan();cam_go=1;return k;
}
static void mq(u8 x,u8 y,u16 v){qa[qt]=XYtoADDR(x,y);qv[qt]=v;qt=(qt+1)&63;}
static void flush(u8 n){while(n--&&qh!=qt){SMS_setAddr(qa[qh]);SMS_setTile(qv[qh]);qh=(qh+1)&63;}}
static u8 vb;
static void vsync(void){
 u8 a,c=0,n,lag=vcount_-vb;if(game_state==4){livef++;if(lag)lagn++;if(lag>maxlag)maxlag=lag;}
 SMS_waitForVBlank();vb=vcount_;vram_busy=1;
 sat_copy();
 if(game_state>=3&&game_state<=5){
  if(cam_go)memcpy(sh_now,sh_next,8);
  a=0;if(shake){shake--;a=(shake&2)?2:0;}
  hs_now=a-(u8)bscroll;SMS_setBGScrollX(hs_now);
 }
 fcount++;
 a=(f[1].loading&&!f[0].loading)||(!f[0].loading&&f[1].st==ATTACK);
 if(!f[a].loading)a^=1;
 if(cam_go)pump(a,a?3:4,1);else pump(a,a?5:8,1);
 if(game_state>=3&&game_state<=5){
  if(cam_go){c=1;cam_go=0;
   for(n=0;n<cbn;n++)put_col(n);
   SMS_mapROMBank(fl_bank);floor_blit();
   flush(6);
  }else{
   n=0;
   if(gl_src){SMS_mapROMBank(GLYPH_BANK);up_src=gl_src;SMS_setAddr(gl_dst);tile_blit();tile_blit2();gl_src=0;n=9;}
   flush(12);
   if(!cam_lock)n=cam_plan();
   if(!cam_go)pump(a,3,0);
  }
  if(SMS_getVCount()>=63)SMS_setLineCounter(7);
 }else{pump(a,4,0);pump(a^1,3,0);}
 vram_busy=0;
 pads();
}
/* ---------- text ---------- */
static u8 chr(char c){
 if(c>='A'&&c<='Z')return c-'A'+1;if(c>='0'&&c<='9')return c-'0'+27;
 switch(c){case '.':return 37;case '!':return 38;case '-':return 39;case '?':return 40;case '>':return 41;case '/':return 42;case ',':return 37;}
 return 0;
}
static void text(u8 x,u8 y,const char*s){SMS_setNextTileatXY(x,y);while(*s)SMS_setTile(chr(*s++));}
static u8 slen(const char*s){u8 n=0;while(*s++)n++;return n;}
static void ctext(u8 y,const char*s){text(16-(slen(s)>>1),y,s);}
static void blank(u8 x,u8 y,u8 n){SMS_setNextTileatXY(x,y);while(n--)SMS_setTile(0);}

static void clear(void){
 SMS_displayOff();SMS_disableLineInterrupt();split_on=0;game_state=9;cam_go=0;qh=qt=0;gl_src=0;SMS_setBGScrollX(0);
 SMS_VRAMmemsetW(XYtoADDR(0,0),0,32*24*2);
 satn=0;saty[0]=0xD0;skt=0;SMS_waitForVBlank();sat_copy();
 SMS_mapROMBank(FONT_BANK);SMS_loadTiles(FONT_PTR,0,FONT_TILES*32);
}
static void load_scene(const Ref*r,u8 w,u8 h,u8 x,u8 y){
 const u8*p=r->p;u16 n;u8 i;
 SMS_mapROMBank(r->bank);SMS_loadBGPalette(p);p+=16;n=*(const u16*)p;p+=2;
 for(i=0;i<h;i++){SMS_loadTileMap(x,y+i,p,(u16)w*2);p+=(u16)w*2;}
 SMS_loadTiles(p,FONT_TILES,n*32);
}
static u8 spal[16];
static void sprite_pal(void){
 u8 i;spal[0]=0;spal[8]=63;
 for(i=0;i<7;i++){spal[1+i]=f[0].ch<6?fpal[f[0].ch][0][i]:0;spal[9+i]=f[1].ch<6?fpal[f[1].ch][f[0].ch==f[1].ch][i]:0;}
 SMS_loadSpritePalette(spal);
}

/* ---------- HUD ---------- */
static void bar(u8 i,u8 cell){ /* cell 0 = innermost */
 u8 hp=f[i].hpd,k=cell<<3;k=hp>k?hp-k:0;if(k>8)k=8;
 /* P1 drains towards the timer */
 if(i==0){mq(13-cell,0,BAR_TILE+k);}
 else mq(18+cell,0,(BAR_TILE+k)|TILE_FLIPPED_X);
}
static void hud_time(void){mq(15,0,27+timer/10);mq(16,0,27+timer%10);}
static void hud(void){
 u8 i,j;blank(0,0,32);blank(0,1,32);
 for(i=0;i<2;i++){for(j=0;j<13;j++)bar(i,j);for(j=0;j<2;j++)mq(i?18+j:13-j,1,BAR_TILE+10+(f[i].wins>j));}
 text(1,1,names[f[0].ch]);text(31-slen(names[f[1].ch]),1,names[f[1].ch]);hud_time();flush(63);
}
static u8 ban_x,ban_n;
static void banner(const char*s){
 u8 n=slen(s),i,j,k,used=0,t;char seen[6];
 cam_lock=1;while(cam_go)vsync();
 ban_x=(u8)camcol+1+15-n;ban_n=n;
 for(i=0;i<n;i++){char c=s[i];if(c==' ')continue;
  for(j=0;j<used&&seen[j]!=c;j++);
  if(j==used&&used<6){seen[used++]=c;t=(c>='A'&&c<='Z')?c-'A':(c>='0'&&c<='9')?26+c-'0':c=='!'?36:37;
   gl_src=GLYPH_PTR+(u16)t*128;gl_dst=0x4000|((BANNER_BASE+(u16)j*4)<<5);vsync();build();}
 }
 for(k=0;k<2;k++)for(i=0;i<n;i++){
  for(j=0;j<used&&seen[j]!=s[i];j++);
  j=s[i]==' '?0:BANNER_BASE+j*4+k*2;
  mq((ban_x+i*2)&31,8+k,j);mq((ban_x+i*2+1)&31,8+k,j?j+1:0);}
}
static void unbanner(void){
 u8 i,k;u16 c;
 for(k=0;k<2;k++)for(i=0;i<ban_n*2;i++){
  c=camcol+1+(u8)(ban_x+i-(u8)(camcol+1));SMS_mapROMBank(stbank);
  mq((ban_x+i)&31,8+k,((const u16*)(0x8000+(c%240)*56))[(6+k)*2]);}
 for(i=0;i<5;i++){vsync();build();}
 cam_lock=0;
}

/* ---------- fight logic ---------- */
static void set(Fighter*p,u8 s){p->st=s;p->tm=0;p->step=0;p->done=0;p->buf=0;p->v=0;p->low=0;p->ut=p->dt=0;}
static void attack(Fighter*p,u8 m){
 set(p,ATTACK);p->mv=m==M_SIG?M_SIG+p->ch:m;p->low=(m==M_SWEEP||m==M_UPPER);
 sfx(m==M_SIG?SFX_CHARGE:SFX_SWING);
}
static void spark(Fighter*q,s8 o,u8 h,u8 t){skx=q->sx+(q->face?-o:o);sky_=q->sy-h-8;sktype=t;skt=10;}
#define near_() near_px
static void damage(Fighter*q,Fighter*p,u8 d){
 u16 v=((u16)d*stats[p->ch].power*stats[q->ch].guts)>>8;
 if(q->jug)v=(v+1)>>1;
 if(cpu2&&p==&f[1])v=skill==0?(v*3)>>2:v;
 if(!v)v=1;
 q->hp=q->hp>v?q->hp-(u8)v:0;
}
static void check_hit(u8 i){
 Fighter*p=i?&f[1]:&f[0],*q=i?&f[0]:&f[1];const Move*m;static s16 d,dx,dz,lat;static u8 back,h,g,fl;static s8 c,s;
 if(p->st!=ATTACK||p->done)return;m=&moves[p->mv];if(p->step!=m->act)return;
 if(p->tm<2&&p->mv!=M_AKICK)return;                   /* let the pose land on screen first */
 if(q->inv||q->st==DOWN||q->st==GETUP||q->st==WIN)return;
 /* true 3D test: how far along my line of attack, and how far off it */
 if(near_px>100)return;dx=PX(q->x)-PX(p->x);dz=PX(q->z)-PX(p->z);c=CS(p->h);s=SN(p->h);
 d=P7(smul((s8)dx,c)+smul((s8)dz,s));lat=P7(smul((s8)dz,c)-smul((s8)dx,s));if(lat<0)lat=-lat;
 if(d<-6||d>m->reach+stats[p->ch].reach+9)return;
 if(lat>((m->fl&F_TRACK)?44:12))return;
 h=(u8)(q->y>>4);
 if(q->st==FALL){if(h>58||q->jug>4)return;}
 else if(q->y>0){if(m->lvl==LOW||h>40)return;}
 if(p->mv==M_AKICK&&p->y>(44<<4))return;
 if(q->low&&m->lvl==HIGH&&q->y==0)return;
 p->done=1;
 {s8 e=q->h+128-p->h;fl=e>40||e<-40;}                 /* caught from the side or behind */
 back=!fl&&q->held&(q->face?R:L);
 g=back&&q->y==0&&(q->st<=CROUCH||q->st==GUARD)&&q->st!=JUMP&&!(q->low?m->lvl==MID:m->lvl==LOW);
 if(g){ h=q->low;set(q,GUARD);q->low=h;q->stun=10+(m->fl&F_HEAVY?6:0);q->v=22;q->va=p->h;hitstop=4;sfx(SFX_BLOCK);
  spark(q,14,h?26:44,1);
  if(m->fl&F_CHIP&&q->hp>2)q->hp-=2;
  move(p,-48,p->h);q->hitby=1;return;}
 damage(q,p,m->dmg+((fl||q->st==ATTACK)?m->dmg>>2:0));     /* counter hit bonus */
 p->combo=(q->st==HIT||q->st==FALL)?p->combo+1:1;
 spark(q,6,q->st==FALL?h+14:m->lvl==LOW?12:m->lvl==HIGH?56:42,0);
 sfx(m->fl&F_HEAVY?SFX_HEAVY:SFX_HIT);hitstop=m->fl&F_HEAVY?9:5;if(m->fl&F_HEAVY)shake=8;
 q->hitby=2;q->face=p->face^1;q->va=p->h;q->wall=0;q->h=p->h+128;
 if(q->st==FALL||q->y>0){u8 j=q->jug+1;set(q,FALL);q->jug=j;q->vy=m->fl&F_LAUNCH?46:44-j*5;q->v=14;}
 else if(q->hp==0||(m->fl&F_LAUNCH)){set(q,FALL);q->jug=0;q->vy=(m->fl&F_LAUNCH)?66:46;q->v=(m->fl&F_LAUNCH)?9:26;}
 else if(m->fl&F_KNOCK){set(q,FALL);q->jug=3;q->vy=m->lvl==LOW?26:38;q->v=(m->push>>1)+8;}
 else{set(q,HIT);q->step=m->lvl!=HIGH;q->stun=m->stun;q->v=m->push;}
}
static void think_player(u8 i){
 Fighter*p=i?&f[1]:&f[0];static Fighter*q;static u8 k,e,fw,bk,tap;static const Stat*s;static const Move*m;
 q=i?&f[0]:&f[1];k=p->held;e=p->press;tap=0;s=&stats[p->ch];if(p->face){fw=L;bk=R;}else{fw=R;bk=L;}
 if(p->tapt)p->tapt--;
 if(e&(L|R)){u8 t=e&(L|R);if(p->tapt&&p->tapk==t){tap=t;p->tapt=0;}else{p->tapk=t;p->tapt=14;}}
 p->tm++;p->anim++;
 if(p->inv)p->inv--;
 switch(p->st){
 case GUARD:
  p->want=p->low?12:11;move(p,p->v,p->va);p->v-=(p->v+7)>>3;
  if(p->tm>=p->stun)set(p,IDLE);break;
 case HIT:
  p->want=30+p->step;move(p,p->v,p->va);p->v-=(p->v+7)>>3;
  if(p->tm>=p->stun)set(p,IDLE);break;
 case FALL:
  move(p,p->v,p->va);p->y+=p->vy;p->vy-=3;p->want=p->vy>4?32:33;
  if(p->y<=0){p->y=0;if(p->vy<-40&&p->step==0&&p->jug<3){p->step=1;p->vy=20;shake=4;sfx(SFX_BLOCK);p->jug=5;}else{set(p,DOWN);p->jug=0;}}break;
 case DOWN:
  p->want=34;if(p->hp&&(p->tm>38||(p->tm>14&&(e&(U|B1|B2))))){set(p,GETUP);}break;
 case GETUP:
  p->want=p->tm<10?35:8;if(p->tm>18){set(p,IDLE);p->inv=10;}break;
 case SIDE:   /* circle the opponent, always turning to face them; keep holding to keep walking */
  p->h=axis_+(i?128:0);p->face=p->sx>q->sx;
  move(p,p->tm<14?36:24,p->h+p->sdir);
  p->want=(p->anim&8?36:37)+((p->sdir==64)==(p->face==0)?0:2);
  if(e&(B1|B2)&&p->tm>5)goto neutral;
  if(p->tm>=15&&!(k&(U|D)))set(p,IDLE);
  if(p->tm>200)p->tm=20;break;
 case DASHF:case DASHB:
  p->h=axis_+(i?128:0);move(p,p->st==DASHF?44:-44,p->h);p->want=4+((p->tm>>2)&3);
  if(p->st==DASHF&&e&(B1|B2))goto neutral;
  if(p->tm>(p->st==DASHF?14:10))set(p,IDLE);break;
 case JUMP:
  move(p,p->v,p->va);p->y+=p->vy;p->vy-=4;p->want=p->vy>20?9:10;
  if(e&(B1|B2)&&p->y>160){s16 v=p->v;attack(p,M_AKICK);p->v=v;}
  if(p->y<=0){p->y=0;set(p,IDLE);}break;
 case ATTACK:
  m=&moves[p->mv];
  if(e&B1)p->buf=1;else if(e&B2)p->buf=2;
  if(p->mv==M_AKICK){p->want=29;move(p,p->v,p->va);p->y+=p->vy;p->vy-=4;if(p->y<=0){p->y=0;set(p,IDLE);}break;}
  if(e==0||p->tm>3||p->step){}
  else if((k&(B1|B2))==(B1|B2)&&p->mv<M_SIG){attack(p,M_SIG);break;}
  p->want=m->fr[p->step];
  if(p->step<=m->act&&p->step+1>=m->act&&!p->done)move(p,m->lunge,p->h);
  if(p->tm>=m->du[p->step]){
   p->tm=0;p->step++;
   if(p->step==m->act&&p->mv>=M_SIG)sfx(SFX_SWING);
   if(p->step>m->act&&p->buf){
    if(p->mv==M_JAB){attack(p,p->buf==1?M_CROSS:M_THRUST);break;}
    if(p->mv==M_CROSS){attack(p,p->buf==1?M_HEAVY:M_ROUND);break;}
   }
   if(p->step>=m->n){set(p,IDLE);}
  }break;
 case WIN:p->want=44+(p->tm>24);if(p->tm>60)p->tm=60;break;
 default:
 neutral:
  p->jug=0;
  p->h=axis_+(i?128:0);p->face=p->sx==q->sx?i:p->sx>q->sx;fw=p->face?L:R;bk=p->face?R:L;
  if((k&(B1|B2))==(B1|B2)&&e&(B1|B2)){attack(p,M_SIG);break;}
  if(e&B1){attack(p,k&D?M_UPPER:k&fw?M_HEAVY:M_JAB);break;}
  if(e&B2){attack(p,k&D?M_SWEEP:k&fw?M_THRUST:M_ROUND);break;}
  /* tap up = step into the screen, tap down = step out of it, hold up = jump, hold down = crouch */
  if(e&U&&!(k&(L|R))){p->ut=1;}
  else if(p->ut){if(!(k&U)){set(p,SIDE);p->sdir=p->face?64:-64;sfx(SFX_MOVE);p->want=38;break;}if(++p->ut>7){p->ut=0;e|=U;k|=U;goto leap;}}
  if(e&D)p->dt=1;
  else if(p->dt){if(!(k&D)){if(p->dt<9){set(p,SIDE);p->sdir=p->face?-64:64;sfx(SFX_MOVE);p->want=36;break;}p->dt=0;}else if(p->dt<20)p->dt++;}
  if(tap==fw){set(p,DASHF);break;}
  if(tap==bk){set(p,DASHB);p->inv=6;break;}
  if(e&U&&k&(L|R)){
 leap:
   set(p,JUMP);p->vy=s->jump;p->va=p->h;p->v=k&fw?26:k&bk?-26:0;p->want=9;break;}
  if(k&D){p->low=1;p->st=CROUCH;p->want=(k&bk&&q->st==ATTACK&&near_()<76)?12:8;break;}
  p->low=0;
  if(k&bk){
   if(q->st==ATTACK&&near_()<76){p->st=IDLE;p->want=11;break;}
   p->st=WALKB;move(p,-s->back,p->h);p->want=7-((p->anim>>3)&3);}
  else if(k&fw){p->st=WALKF;move(p,s->walk,p->h);p->want=4+((p->anim>>3)&3);}
  else{p->st=IDLE;p->want=(p->anim>>3)&3;}
 }
}
#define RING 112
static void bearings(void){static s16 dx,dz;dx=PX(f[1].x)-PX(f[0].x);dz=PX(f[1].z)-PX(f[0].z);
 if(dx>127||dx<-127||dz>127||dz<-127){dx>>=1;dz>>=1;near_px=hyp8((s8)dx,(s8)dz);near_px=near_px>125?250:near_px<<1;}
 else near_px=hyp8((s8)dx,(s8)dz);
 if(near_px>1)axis_=atan8(dz,dx);}
static void separate(void){
 u8 i;s16 r;
 bearings();
 if(near_px<22&&f[0].y<400&&f[1].y<400&&f[0].st!=DOWN&&f[1].st!=DOWN){r=(22-near_px)<<3;if(r>24)r=24;move(&f[0],-r,axis_);move(&f[1],r,axis_);}
 if(near_px>186){r=(near_px-186)<<3;if(r>40)r=40;move(&f[0],r,axis_);move(&f[1],-r,axis_);}
 i=fcount&1;{Fighter*p=&f[i];u8 q=hyp8(PX(p->x),PX(p->z));
  if(q>RING){q-=RING;r=q>7?127:q<<4;move(p,r,atan8(-p->z,-p->x));
   if((p->st==HIT||p->st==FALL)&&p->v>12&&!p->wall){p->wall=1;p->v=0;p->stun+=10;shake=6;sfx(SFX_BLOCK);if(p->st==FALL&&p->vy<24)p->vy=24;}}}
}

/* ---------- CPU opponent: plays through the same virtual pad as a human ---------- */
u8 ai_hold,ai_t,ai_seen,ai_q[4],ai_qn,ai_qt;
static void ai_push(u8 k){if(ai_qn<4)ai_q[ai_qn++]=k;}
u8 ai_circ;
static const u8 blk[3]={70,130,200},slowt[3]={34,20,9};
static void ai(void){
 Fighter*p=&f[1],*q=&f[0];u8 fw=p->face?L:R,bk=p->face?R:L,d=near_(),r,k,lv;
 lv=blk[skill]+ladder*8;if(lv<blk[skill])lv=250;
 p->press=0;
 /* react to an incoming attack once */
 if(q->st==ATTACK){
  if(!ai_seen){ai_seen=1;
   if(d<74&&rnd()<lv){u8 l=moves[q->mv].lvl;ai_qn=0;
    r=rnd();
    if(r<60&&l!=LOW&&!(moves[q->mv].fl&F_TRACK)){ai_push(r&1?D:U);ai_t=20;ai_hold=0;ai_circ=0;}
    else{ai_hold=bk|((l==LOW)||(l==HIGH&&r<80)?D:0);ai_t=26;}
   }}
 }else{if(ai_seen&&p->hitby==1&&rnd()<lv){ai_qn=0;ai_t=0;ai_push(rnd()&1?B1:D|B1);ai_push(B1);}ai_seen=0;p->hitby=0;}
 /* juggle follow-ups */
 if(q->st==FALL&&d<52&&q->jug<3&&p->st<=WALKB&&!ai_qn&&rnd()<(lv>>1)){ai_push(B1);ai_push(rnd()&1?B1:B2);ai_hold=0;ai_t=10;}
 if(ai_t)ai_t--;
 else{
  r=rnd();ai_hold=0;ai_t=slowt[skill]+(rnd()&15);
  if(ladder>3&&ai_t>8)ai_t-=6;
  if(q->st==DOWN||q->st==GETUP){ai_hold=r<120?bk:0;ai_t=14;}
  else if(d>90){ai_hold=fw;if(r<60){p->tapk=fw;p->tapt=14;ai_push(fw);}else if(r<80)ai_push(U|fw);}
  else if(d>50){
   if(r<34){ai_push(r&1?D:U);ai_circ=r<20?(r&1?D:U):0;ai_t=30+(r<<1);}else if(r<80)ai_hold=fw;else if(r<120)ai_push(fw|B2);else if(r<150)ai_push(B2);else if(r<172)ai_push(B1|B2);
   else if(r<196){ai_push(U|fw);ai_push(B2);}else if(r<225){ai_hold=bk;}else ai_push(D|B2);}
  else{
   if(r<70){ai_push(B1);ai_push(B1);if(r<40)ai_push(r&1?B1:B2);}
   else if(r<108)ai_push(D|B2);else if(r<140)ai_push(D|B1);else if(r<170)ai_push(fw|B1);
   else if(r<188)ai_push(B1|B2);else if(r<210)ai_push(B2);else ai_hold=bk;}
 }
 k=ai_hold;if(p->st==SIDE)k=ai_t>4?ai_circ:0;
 if(ai_qt)ai_qt--;
 else if(ai_qn){ /* send next queued press when it can matter */
  if(p->st<=CROUCH||p->st==ATTACK||p->st==JUMP){u8 i,c=ai_q[0];k=c|((c&(B1|B2))||c==U||c==D?0:ai_hold);p->press=c&(B1|B2|U|D|L|R);
   for(i=1;i<4;i++)ai_q[i-1]=ai_q[i];ai_qn--;ai_qt=(c&U)?22:7;}
 }
 p->held=k;
}

static void face_off(void){
 u8 i;for(i=0;i<2;i++){Fighter*p=&f[i];u8 w=p->wins,c=p->ch;s8 b=p->buf_on;
  memset(p,0,sizeof(Fighter));p->wins=w;p->ch=c;p->buf_on=b;p->shown=0xFF;
  p->x=i?46*16:-46*16;p->face=i;p->h=i?128:0;p->sx=i?174:82;p->sy=GROUND;p->hp=104;p->hpd=104;p->anim=i*13;}
 timer=60;ttick=0;hitstop=shake=0;axis_=0;near_px=92;cam_spin=0;cam_lock=0;focus=2;ban_n=0;pan=0;ai_circ=0;ai_qn=ai_t=ai_seen=ai_hold=0;
}
static void hud_tick(void){
 u8 i;for(i=0;i<2;i++)if(f[i].hpd>f[i].hp){f[i].hpd--;bar(i,f[i].hpd>>3);}
}
static void world(u8 live){
 u8 i;
 if(hitstop){hitstop--;
  /* buffer presses made during hit-stop so strings feel responsive */
  for(i=0;i<2;i++)if(live&&!(i&&cpu2)&&f[i].st==ATTACK){if(pp[i]&B1)f[i].buf=1;else if(pp[i]&B2)f[i].buf=2;}
  return;}
 for(i=0;i<2;i++){f[i].held=live?pk[i]:0;f[i].press=live?pp[i]:0;}
 if(live&&cpu2)ai();
 think_player(0);think_player(1);
 separate();
 if(fcount&1){check_hit(0);check_hit(1);}else{check_hit(1);check_hit(0);}
}
static void tick(u8 live){vsync();world(live);hud_tick();build();}
static void ticks(u8 n){while(n--)tick(0);}

/* every round opens a quarter turn away and the camera swings round to the fighters */
static void place_cam(u8 side){
 u8 j;u16 b;camA=1920*17+(side?-420:420);set_ang();b=camA-128;camcol=b>>3;bscroll=b;
 for(j=1;j<=32;j++){load_col(camcol+j,0);put_col(0);}
 floor_plan();memcpy(sh_now,sh_next,8);SMS_mapROMBank(fl_bank);floor_blit();cam_go=0;
}
static void go_live(u8 side){
 face_off();place_cam(side);game_state=3;stream_all();hud();build();stream_all();SMS_waitForVBlank();sat_copy();SMS_setBGScrollX((u8)(-(u8)bscroll));
 hs_now=-(u8)bscroll;SMS_setLineCounter(63);split_on=1;SMS_displayOn();SMS_enableLineInterrupt();vb=vcount_;
}
static void enter_stage(void){
 clear();stbank=arena_bank[stage_no];SMS_mapROMBank(stbank);
 SMS_loadBGPalette((const u8*)0x8000+13440);SMS_loadTiles((const u8*)0x8000+13456,STAGE_BASE,84*32);
 memset(cache,0xFF,sizeof(cache));
 SMS_mapROMBank(SPARK_BANK);SMS_loadTiles(SPARK_PTR,400,16*32);
 sprite_pal();go_live(0);
}
static void reset_round(void){SMS_displayOff();SMS_disableLineInterrupt();split_on=0;go_live(round_no&1);}
static void do_pause(void){
 mute=1;PSGSilenceChannels();banner("PAUSE");SMS_resetPauseRequest();
 while(!SMS_queryPauseRequested()){vsync();build();}
 SMS_resetPauseRequest();unbanner();PSGRestoreVolumes();mute=0;vb=vcount_;
}
static const char*const rtxt[3]={"ROUND 1","ROUND 2","ROUND 3"};
/* returns winning side */
static u8 fight(void){
 u8 i,w,perfect;static void*const tune[6]={MUS_FIGHT2,MUS_FIGHT3,MUS_FIGHT1,MUS_FIGHT2,MUS_FIGHT3,MUS_BOSS};
 f[0].wins=f[1].wins=0;round_no=0;
 enter_stage();music(tune[stage_no]);
 for(;;){
  game_state=3;ticks(76);banner(round_no<2?rtxt[round_no]:rtxt[2]);ticks(50);unbanner();banner("FIGHT!");sfx(SFX_BELL);ticks(28);unbanner();
  vb=vcount_;game_state=4;SMS_resetPauseRequest();
  while(f[0].hp&&f[1].hp&&timer){
   tick(1);
   if(++ttick>=60){ttick=0;timer--;hud_time();}
   if(SMS_queryPauseRequested())do_pause();
  }
  game_state=5;
  if(!f[0].hp||!f[1].hp){sfx(SFX_KO);shake=14;
   cam_spin=3;for(i=0;i<40;i++){tick(0);vsync();build();}cam_spin=0;       /* slow motion */
   banner("K.O.");}
  else banner("TIME UP");
  w=f[0].hp>f[1].hp?0:f[1].hp>f[0].hp?1:2;
  ticks(50);unbanner();
  if(w<2){perfect=f[w].hp==104;f[w].wins++;
   for(i=0;i<60&&(f[w].y||f[w].st>CROUCH);i++)tick(0);
   set(&f[w],WIN);for(i=0;i<2;i++)mq(w?18+i:13-i,1,BAR_TILE+10+(f[w].wins>i));
   if(perfect){banner("PERFECT");ticks(50);unbanner();}
   focus=w;cam_spin=w?-5:5;ticks(perfect?90:130);cam_spin=0;
   if(f[w].wins>=2)return w;
  }else{banner("DRAW");ticks(80);unbanner();if(round_no>=4)return 1;}
  round_no++;reset_round();
 }
}

/* ---------- screens ---------- */
static void on(void){SMS_displayOn();vb=vcount_;}
static void idle_vs(void){SMS_waitForVBlank();vb=vcount_;fcount++;pads();}
static const char*const sk[3]={"EASY  ","NORMAL","HARD  "};
static void moves_screen(void){
 clear();load_scene(&title_dir[0],1,0,0,0);
 ctext(1,"HOW TO FIGHT");
 text(2,3,"HOLD BACK");text(16,3,"GUARD");text(2,4,"DOWN-BACK");text(16,4,"LOW GUARD");
 text(2,5,"TAP UP/DOWN");text(16,5,"SIDESTEP");text(2,7,"KEEP HOLDING");text(16,7,"CIRCLE");text(2,6,"TAP DIR X2");text(16,6,"DASH");
 text(2,8,"1");text(16,8,"JAB");text(2,9,"FORWARD 1");text(16,9,"HEAVY");text(2,10,"DOWN 1");text(16,10,"LAUNCHER");
 text(2,11,"2");text(16,11,"HIGH KICK");text(2,12,"FORWARD 2");text(16,12,"THRUST KICK");text(2,13,"DOWN 2");text(16,13,"SWEEP");
 text(2,14,"JUMP THEN 1");text(16,14,"DIVE KICK");text(2,15,"1 AND 2");text(16,15,"SIGNATURE");
 text(2,17,"1.1.1");text(16,17,"HEAVY STRING");text(2,18,"1.1.2");text(16,18,"KICK STRING");text(2,19,"1.2");text(16,19,"THRUST STRING");
 text(2,20,"LAUNCH 1.1.2");text(16,20,"JUGGLE");ctext(22,"PUSH 1");
 on();do idle_vs();while(!((pp[0]|pp[1])&(B1|B2)));sfx(SFX_OK);
}
static void title(void){
 u8 sel=0,i,m=0;static const char*const it[4]={"ARCADE","VERSUS","SKILL","MOVES"};
redo:
 f[0].ch=f[1].ch=9;clear();game_state=0;load_scene(&title_dir[0],32,24,0,0);
 if(!m){m=1;music(MUS_TITLE);}
 on();
 for(i=0;;i++){idle_vs();rng+=fcount;if((i&63)==0)ctext(22," PUSH 1 ");if((i&63)==40)blank(12,22,8);if((pp[0]|pp[1])&B1)break;}
 sfx(SFX_OK);
 for(i=0;i<6;i++){blank(9,18+i,14);}
 for(;;){
  for(i=0;i<4;i++){text(10,19+i,sel==i?">":" ");text(11,19+i,it[i]);}text(17,21,sk[skill]);
  do{idle_vs();rng+=fcount+7;}while(!(pp[0]&(U|D|L|R|B1|B2)));
  if(pp[0]&U){sel=(sel-1)&3;sfx(SFX_MOVE);}else if(pp[0]&D){sel=(sel+1)&3;sfx(SFX_MOVE);}
  else if(sel==2){skill=pp[0]&L?(skill?skill-1:2):(skill<2?skill+1:0);sfx(SFX_MOVE);}
  else if(pp[0]&(B1|B2)){sfx(SFX_OK);if(sel==3){moves_screen();goto redo;}mode=sel;return;}
 }
}
static void sel_mark(u8 c0,u8 c1,u8 ok){
 u8 i;blank(1,11,30);blank(1,4,30);
 for(i=0;i<5;i++){SMS_setTileatXY(1+c0*5+i,11,0);}
 text(1+c0*5+1,11,ok&1?"OK!":"1P");
 if(mode)text(1+c1*5+1,4,ok&2?"OK!":"2P");
 blank(1,22,30);blank(1,23,30);text(3,22,names[c0]);text(3,23,homes[c0]);
 if(mode){text(29-slen(names[c1]),22,names[c1]);text(29-slen(homes[c1]),23,homes[c1]);}
}
static void select(void){
 u8 i,j,ok=0,ch,c,t;
 clear();game_state=1;
 SMS_mapROMBank(PORT_BANK);SMS_loadBGPalette(PORT_PTR);SMS_loadTiles(PORT_PTR+16,FONT_TILES,180*32);
 for(j=0;j<6;j++){SMS_setNextTileatXY(1,5+j);for(i=0;i<30;i++)SMS_setTile(FONT_TILES+j*30+i);}
 ctext(1,"CHOOSE YOUR FIGHTER");
 f[0].wins=f[1].wins=0;f[0].ch=2;f[1].ch=mode?3:9;
 face_off();f[0].sx=70;f[1].sx=190;
 sprite_pal();sel_mark(2,3,0);stream_all();build();SMS_waitForVBlank();sat_copy();on();music(MUS_MENU);
 for(t=0;;){
  vsync();ch=0;
  for(i=0;i<=mode;i++){
   if(!(ok&(1<<i))){c=f[i].ch;
    if(pp[i]&L)c=c?c-1:5;if(pp[i]&R)c=c<5?c+1:0;
    if(c!=f[i].ch){f[i].ch=c;f[i].shown=0xFF;ch=1;sfx(SFX_MOVE);f[i].st=IDLE;}
    if(pp[i]&(B1|B2)){ok|=1<<i;f[i].st=WIN;f[i].tm=0;ch=1;sfx(SFX_OK);}
   }
   f[i].anim++;f[i].tm++;f[i].want=f[i].st==WIN?44+(f[i].tm>20):(f[i].anim>>3)&3;if(f[i].tm>250)f[i].tm=250;
  }
  if(ch){for(i=1;i<8;i++){SMS_setSpritePaletteColor(i,fpal[f[0].ch][0][i-1]);if(mode)SMS_setSpritePaletteColor(8+i,fpal[f[1].ch][f[0].ch==f[1].ch][i-1]);}
   sel_mark(f[0].ch,f[1].ch,ok);}
  build();
  if(ok==(mode?3:1)&&++t>80)break;
 }
}
static void versus_card(void){
 clear();game_state=2;SMS_mapROMBank(PORT_BANK);SMS_loadBGPalette(PORT_PTR);SMS_loadTiles(PORT_PTR+16,FONT_TILES,180*32);
 {u8 i,j,k;for(k=0;k<2;k++)for(j=0;j<6;j++){SMS_setNextTileatXY(k?21:6,7+j);for(i=0;i<5;i++)SMS_setTile(FONT_TILES+j*30+f[k].ch*5+(i));}}
 if(!mode){static char s[]="STAGE 1";s[6]='1'+ladder;ctext(3,s);}
 ctext(4,places[stage_no]);ctext(10,"VS");text(6,14,names[f[0].ch]);text(21,14,names[f[1].ch]);
 text(6,17,signame[f[0].ch]);text(16,19,signame[f[1].ch]);
 on();{u8 t;for(t=0;t<130;t++)idle_vs();}
}
static void portrait(u8 c,const char*head,const char*const*l,u8 n){
 u8 i;clear();load_scene(&bust_dir[c],16,17,8,1);
 ctext(0,head);for(i=0;i<n;i++)ctext(19+i,l[i]);on();
 for(i=0;i<60;i++)idle_vs();
}
static u8 go_on(void){
 u8 n,t;clear();load_scene(&bust_dir[f[0].ch],16,17,8,1);ctext(20,"CONTINUE?");on();game_state=7;jingle(MUS_LOSE);
 for(n=9;n<10;n--){SMS_setTileatXY(16,22,27+n);for(t=0;t<60;t++){idle_vs();if(pp[0]&B1){sfx(SFX_OK);return 1;}if(pp[0]&B2)break;}if(!n)break;}
 return 0;
}
static void arcade(void){
 u8 me=f[0].ch,w,o;cpu2=1;ladder=0;
 while(ladder<6){
  o=ladder<5?(me+1+ladder)%6:5;
  if(me!=5){ /* five rivals, clock last */
   o=0;{u8 k=0,i;for(i=0;i<6;i++){u8 c=(me+1+i)%6;if(c==me||c==5)continue;if(k==ladder){o=c;break;}k++;}if(ladder>=4)o=5;}
  }
  f[0].ch=me;f[1].ch=o;stage_no=o;versus_card();w=fight();music_stop();
  if(w==0){jingle(MUS_WIN);portrait(me,"WINNER",quotes[me],2);game_state=6;do idle_vs();while(!(pp[0]&(B1|B2)));
   ladder++;if(me!=5&&ladder==5)ladder=6;}
  else{if(!go_on())return;}
 }
 music(MUS_TITLE);portrait(me,"CHAMPION OF THE MERIDIAN",ends[me],4);game_state=8;do idle_vs();while(!(pp[0]&B1));
 clear();SMS_mapROMBank(title_dir[0].bank);SMS_loadBGPalette(title_dir[0].p);ctext(6,"KNUCKLE MERIDIAN");ctext(10,"EVERY FIGHTER AND ARENA");ctext(11,"PRERENDERED FROM");ctext(12,"3D POLYGONS");ctext(16,"THANK YOU FOR PLAYING");ctext(20,"PUSH 1");on();
 do idle_vs();while(!(pp[0]&B1));
}
static void versus(void){
 u8 w;cpu2=0;ladder=0;stage_no=rnd()%6;versus_card();w=fight();music_stop();jingle(MUS_WIN);
 portrait(f[w].ch,w?"PLAYER 2 WINS":"PLAYER 1 WINS",quotes[f[w].ch],2);game_state=6;do idle_vs();while(!((pp[0]|pp[1])&(B1|B2)));
}
void main(void){
 SMS_displayOff();smul_init();skill=1;SMS_setFrameInterruptHandler(isr);SMS_setLineInterruptHandler(line_isr);
 SMS_useFirstHalfTilesforSprites(0);SMS_setSpriteMode(SPRITEMODE_TALL);
 SMS_VDPturnOnFeature(VDPFEATURE_LEFTCOLBLANK);SMS_VDPturnOnFeature(VDPFEATURE_LOCKHSCROLL);SMS_setBackdropColor(0);
 for(;;){title();select();if(mode)versus();else arcade();}
}
