/* KNUCKLE MERIDIAN - an original one-on-one fighter, Game Gear version.
   The picture chip still draws 256x192; the screen shows the 160x144 window at (48,24), name table cells 6-25, 3-20.
   World units are the Master System's; anything drawn is three quarters of that size. */

#include "SMSlib.h"
#include "PSGlib.h"
#include "../gen/assets.h"
#include "../../src/data.h"
#include "../../src/trig.h"
static const u8 kfloor[6]={22,29,37,44,51,59};
SMS_EMBED_SEGA_ROM_HEADER(9999,0);
SMS_EMBED_SDSC_HEADER(1,0,2026,12,27,"Claude","Knuckle Meridian","Prerendered 3D fighter");

#define U 1
#define D 2
#define L 4
#define R 8
#define B1 16
#define B2 32
#define GROUND 152
#define WX 6
#define WY 3
#define TURN 1440      /* panorama px in a full circle */
#define COLS 180
#define Q3(v) ((v)-((v)>>2))
enum{IDLE,WALKF,WALKB,CROUCH,JUMP,ATTACK,GUARD,HIT,FALL,DOWN,GETUP,SIDE,DASHF,DASHB,WIN,HELD,GRAB,TECH};
enum{ARCADE,EXHIB,SURVIVAL,TIMEATK,TRAINING};
typedef struct{
 s16 x,z,y,v,vy;                      /* ring position, height, speed: 1/16 px */
 u8 h,va;                             /* heading and direction of travel, 256 = full turn */
 u8 sx,sy,sdir,ut,dt,wall;
 u8 ch,face,st,step,tm,mv,done,hp,hpd,wins,inv,stun,buf,jug,combo,held,press,tapk,tapt,anim,want,low,hitby,str,tech,cshow,cdmg;
 /* tile streaming */
 u8 buf_on,loading,left,jbank,shown,next;const u8*jsrc;u16 jdst;
 u8 np[2];
}Fighter;
Fighter f[2];
/* The fighter being processed is worked on in this fixed copy: absolute addressing is far smaller and faster than
   going through a pointer. Only the fight state (the first HOT bytes) is copied, not the streaming state. */
Fighter me;
#define HOT 45
u8 offs[2][2][MAXSPR*2];
u8 saty[64],satxn[128],satn;
u8 game_state,mode,skill,stage_no,round_no,timer,ttick,cpu2,winner,fcount,paused,hitstop,shake;
u8 ladder;
u8 sktype,skt,skx,sky_;
u8 pk[2],pp[2],st_k,st_p;     /* st_p: START was just pressed */
u16 rng=0x1234;
/* --- orbit camera --- */
u16 camA,bscroll;                     /* heading in panorama px (1440 = full turn), left edge of the view */
u16 camcol;s16 pan;u8 ang,axis_,near_px,cam_go,cam_lock,vram_busy,stbank;
s16 cam_spin;u8 focus;
u16 cache[128];u16 colb[2][10];u8 coln[2],cbn;
const u8*fl_src[6];u8 fl_bank,fl_rev,sh_next[6],sh_now[6];
/* queued name-table writes: VRAM is only touched before the first floor interrupt */
u16 qa[64],qv[64];u8 qh,qt;
const u8*gl_src;u16 gl_dst;
const u8*up_src;u8 up_n;
u8 frames_total;   /* counts video frames in ISR for lag checks */
volatile u8 vcount_;u8 maxlag;u16 livef,lagn;

u8 best_surv,hp_carry;u16 ta_frames,ta_best;
u8 me_i;
static void copy_hot(void*d,const void*s) __naked{__asm
 ex de,hl
 .rept 45
 ldi
 .endm
 ret
__endasm;}
static void load_me(u8 i){me_i=i;if(i)copy_hot(&me,&f[1]);else copy_hot(&me,&f[0]);}
static void store_me(void){if(me_i)copy_hot(&f[1],&me);else copy_hot(&f[0],&me);}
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
 inc hl
 .endm
 dec d
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void up2_fast(void) __naked{__asm
 ld hl,(_up_src)
 ld a,(_up_n)
 ld c,#0xBE
1$:
 .rept 64
 outi
 .endm
 dec a
 jp nz,1$
 ld (_up_src),hl
 ret
__endasm;}
static void sat_copy(void) __naked{__asm
 di                       ; an interrupt between the two halves would lose the address
 ld a,#0x00
 out (0xBF),a
 ld a,#0x7F
 out (0xBF),a
 ei
 ld hl,#_saty
 ld c,#0xBE
 .rept 32
 outi
 .endm
 di                       ; an interrupt between the two halves would lose the address
 ld a,#0x80
 out (0xBF),a
 ld a,#0x7F
 out (0xBF),a
 ei
 ld hl,#_satxn
 .rept 58
 outi
 .endm
 ret
__endasm;}

u8 hs_now,split_on,aud_done;volatile u8 mute;u16 aud_ticks;
void music_tick(void);
/* Frame interrupt. During a fight the frame starts at line 168 instead (see fast_isr), where the visible window ends. */
static void isr(void) __naked{__asm
 ld a,(_split_on)
 or a
 jr nz,1$
 ld hl,#_vcount_
 inc (hl)
1$:
 ld a,(_aud_done)
 or a
 call z,_music_tick
 xor a
 ld (_aud_done),a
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
/* sampled voice: two PSG channels held at a constant level, their volumes rewritten every second scanline (7867 Hz).
   Timing comes from the V counter, so the floor's interrupts keep running underneath. The game waits meanwhile. */
const u8*vx_p;u16 vx_n;
static void vox_play(void) __naked{__asm
 ld a,#0x81
 out (0x7F),a
 xor a
 out (0x7F),a
 ld a,#0xA1
 out (0x7F),a
 xor a
 out (0x7F),a
 ld hl,(_vx_p)
 ld de,(_vx_n)
 ld b,#0
1$:                       ; one sample per pair of scanlines, tied to the beam: a late one cannot delay the rest
 in a,(0x7E)
 and #0xFE
 cp b
 jr z,1$
 ld b,a
 ld a,(hl)
 rrca
 rrca
 rrca
 rrca
 and #15
 or #0x90
 out (0x7F),a
 ld a,(hl)
 and #15
 or #0xB0
 out (0x7F),a
 inc hl
 dec de
 ld a,d
 or e
 jr nz,1$
 ret
__endasm;}
static void vox(u8 bank,const u8*s,u16 n){mute=1;DI;PSGSFXStop();PSGSilenceChannels();EI;SMS_mapROMBank(bank);vx_p=s;vx_n=n;vox_play();PSGSilenceChannels();PSGRestoreVolumes();mute=0;}

/* ---------- streaming ---------- */
static void job(u8 i){
 static Fighter*p;static const Ref*r;static const u8*q;static u8 n,b,k,w,lc[2]={99,99};static u8*o;static const Ref*base[2];
 p=i?&f[1]:&f[0];
 if(p->loading)return;w=p->want|(p->face<<7);if(w==p->shown||p->ch>5)return;
 SMS_mapROMBank(FDIR_BANK);
 if(lc[i]!=p->ch){lc[i]=p->ch;base[i]=FDIR+(u16)p->ch*(NFRAMES*2);}
 {static u16 ix;ix=p->want;ix+=ix;ix+=p->face;r=base[i]+ix;}   /* 16-bit on purpose: SDCC sign-extends an 8-bit shift here */k=r->bank;q=r->p;SMS_mapROMBank(k);n=*q++;if(n>MAXSPR)return;b=p->buf_on^1;
 p->np[b]=n;o=offs[i][b];memcpy(o,q,n<<1);q+=n<<1;
 p->jsrc=q;p->jbank=k;p->left=n;p->next=w;p->loading=1;
 p->jdst=0x4000|((256+(i?MAXSPR*4:0)+(b?MAXSPR*2:0))<<5);
}
static void pump(u8 i,u8 n){
 Fighter*p=i?&f[1]:&f[0];
 if(!p->loading)return;
 if(n>p->left)n=p->left;
 SMS_mapROMBank(p->jbank);up_src=p->jsrc;up_n=n;
 SMS_setAddr(p->jdst);
 if(i)up2_fast();else up1_fast();
 p->jsrc=up_src;p->jdst+=(u16)n<<6;
 if(!(p->left-=n)){p->loading=0;p->buf_on^=1;p->shown=p->next;}
}
static void stream_all(void){ /* display off */
 u8 i;for(i=0;i<2;i++){if(f[i].ch>5)continue;f[i].loading=0;f[i].shown=0xFF;job(i);pump(i,MAXSPR);}
}
static const u8 ttab[4]={0,MAXSPR*2,MAXSPR*4,MAXSPR*6};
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
 if(!n)return;
 pf_o=(const u8*)offs+ttab[k];pf_t=ttab[k];pf_n=n;pf_x=p->sx;
 {u8 h=0;if(p->y){h=(u8)((u16)(p->y<<4)>>8);h=Q3(h);}pf_y=p->sy-1-h;}pf_yy=saty+satn;pf_xn=satxn+satn+satn;satn+=n;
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
 pj_p=&f[0];project1();f[0].sy=GROUND+Q3(pj_b);f[0].sx=(u8)Q3(pj_x)+128;
 pj_p=&f[1];project1();f[1].sy=GROUND+Q3(pj_b);f[1].sx=(u8)Q3(pj_x)+128;
}
static void build(void){
 u8 n;
 satn=0;if(game_state>=3)project();
 if(skt){
  if(skx>16&&skx<240){u8 t=MAXSPR*8+(sktype<<3)+(skt<5?4:0);saty[0]=saty[1]=sky_;satxn[0]=skx-8;satxn[1]=t;satxn[2]=skx;satxn[3]=t+2;satn=2;}
  skt--;}
 /* nearer fighter in front; share the 8-per-line limit by alternating now and then */
 n=f[1].sy>f[0].sy+2?1:f[0].sy>f[1].sy+2?0:fcount&1;if((fcount&3)==3)n^=1;
 put_fighter(n);put_fighter(n^1);
 saty[satn]=0xD0;
 job(0);job(1);
}
__sfr __at 0xDC PADPORT;__sfr __at 0x00 STARTPORT;
static void pads(void){
 static u8 n;n=~PADPORT&63;pp[0]=n&~pk[0];pk[0]=n;n=~STARTPORT&128;st_p=n&~st_k;st_k=n;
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
/* build.sh points the interrupt vector here. In a fight a line interrupt comes every 8 lines, two or three
   lines ahead of each row so the new scroll is in place when the row starts (the period is retuned on the way):
   6 set the pace | 13 display on | 37 backdrop scroll | 117-157 one scroll per floor row, music at 125 | 167 display off,
   new frame. The display is off outside the visible window, so uploads run at full speed from line 168 round to line 4. */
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
 jr nz,9$
 in a,(0x7E)
 sub #4
 jr c,9$
 and #0xF8
 cp #112
 jr nc,3$
 cp #72
 jr nc,9$
 cp #32
 jr c,2$
 ld a,#12                 ; the names above run down to line 38: wait for them
7$:
 dec a
 jr nz,7$
 ld a,(_hs_now)
 out (0xBF),a
 ld a,#0x88
 out (0xBF),a
 jr 4$
2$:
 or a
 jr nz,4$
 ld a,#7
 out (0xBF),a
 ld a,#0x8A
 out (0xBF),a
 jr 9$
4$:
 ld a,#0xE2
 out (0xBF),a
 ld a,#0x81
 out (0xBF),a
9$:
 pop af
 ei
 reti
3$:
 cp #160
 jr nc,5$
 push hl
 push af
 rrca
 rrca
 rrca
 sub #14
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
 cp #144
 jr z,6$
 cp #120
 jr nz,9$
 ld a,#1
 ld (_aud_done),a
 ei                       ; later rows may interrupt the music
 call _music_tick
 pop af
 ei
 reti
6$:                       ; the last floor row is followed by a 10-line gap, down to the end of the window
 ld a,#9
 out (0xBF),a
 ld a,#0x8A
 out (0xBF),a
 jr 9$
5$:
 cp #168
 jr nc,9$
 ld a,#0xA2
 out (0xBF),a
 ld a,#0x81
 out (0xBF),a
 xor a
 out (0xBF),a
 ld a,#0x88
 out (0xBF),a
 ld a,#6
 out (0xBF),a
 ld a,#0x8A
 out (0xBF),a
 ld a,(_vcount_)
 inc a
 ld (_vcount_),a
 pop af
 ei
 reti
__endasm;}
/* 6 rows x 21 cells of prerendered floor view */
static void floor_blit(void) __naked{__asm
 push ix
 ld ix,#_fl_src
 ld de,#0x7BCA
 ld b,#6
1$:
 ld a,e
 di                       ; an interrupt between the two halves would lose the address
 out (0xBF),a
 ld a,d
 out (0xBF),a
 ei
 ld l,0(ix)
 ld h,1(ix)
 inc ix
 inc ix
 ld a,b
 ld c,#0xBE
 .rept 42
 outi
 .endm
 ld b,a
 ld hl,#64
 add hl,de
 ex de,hl
 djnz 6$
 pop ix
 ret
6$:
 jp 1$
__endasm;}
const u8*wc_src;u16 wc_dst;
static void col_blit(void) __naked{__asm
 ld hl,(_wc_src)
 ld de,(_wc_dst)
 ld bc,#0x0ABE
1$:
 ld a,e
 di                       ; an interrupt between the two halves would lose the address
 out (0xBF),a
 ld a,d
 out (0xBF),a
 ei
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
/* same, reading each row backwards and flipping every tile: only half the angles are stored */
static void floor_blit_r(void) __naked{__asm
 push ix
 ld ix,#_fl_src
 ld de,#0x7BCA
 ld b,#6
1$:
 ld a,e
 di
 out (0xBF),a
 ld a,d
 out (0xBF),a
 ei
 ld l,0(ix)
 ld h,1(ix)
 inc ix
 inc ix
 .rept 21
 ld a,(hl)
 out (0xBE),a
 inc hl
 ld a,(hl)
 xor #2
 out (0xBE),a
 dec hl
 dec hl
 dec hl
 .endm
 ld hl,#64
 add hl,de
 ex de,hl
 dec b
 jp nz,1$
 pop ix
 ret
__endasm;}
static void floor_draw(void){SMS_mapROMBank(fl_bank);if(fl_rev)floor_blit_r();else floor_blit();}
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
/* scanlines of full-speed upload time left in this frame */
static u8 left(void){u8 v=SMS_getVCount();
 if(split_on){if(v<5)return 5-v;if(v<168)return 0;return (v<213?(u8)(265-256):(u8)(259-256))-v;}
 if(v<192)return 0;return (v<213?(u8)(260-256):0)-v;}
/* bring panorama column j (unwrapped) into the slot cache; its map cells go to colb[n] */
static u8 load_col(u16 j,u8 n){
 const u16*m;u8 r,s,k=0;u16 e,t;u16*o=colb[n];
 SMS_mapROMBank(stbank);m=(const u16*)(0x8000+(j%COLS)*40);coln[n]=(u8)j&31;
 for(r=10;r;r--){*o++=e=*m++;t=*m++;s=(u8)(t>>9);t&=511;
  if(cache[s]!=t){if(split_on&&left()<9)return 0xFF;cache[s]=t;up_src=(const u8*)(0x8000+(t<<5));SMS_setAddr(0x4000|((e&511)<<5));SMS_mapROMBank(stbank+1);tile_blit();SMS_mapROMBank(stbank);k++;}}
 return k;
}
static void put_col(u8 n){wc_src=(const u8*)colb[n];wc_dst=0x7940|(coln[n]<<1);col_blit();}
static void floor_plan(void){
 u8 a=ang&63,r;const u8*s;
 fl_rev=0;if(a>32){a=64-a;fl_rev=1;}
 fl_bank=stbank+2;s=(const u8*)(0x8000+(u16)a*384);
 {static s16 lp=999;static u8 cc[6];static u8*c;static const u8**d;
  if(lp!=pan){lp=pan;for(r=0;r<6;r++){u8 o=40+(s8)(smul((s8)pan,kfloor[r])>>6)+8,k=(u8)(o+7)>>3;sh_next[r]=(k<<3)-o;cc[r]=(k-1)<<1;}}
  c=cc;d=fl_src;
  if(fl_rev){s+=62;for(r=6;r;r--){*d++=s-*c++;s+=64;}}else for(r=6;r;r--){*d++=s+*c++;s+=64;}
 }
}
/* ang = (camA mod 1440) * 8/45, by shifts; the wrapped heading is tracked rather than divided out */
static void set_ang(void){
 static u16 last;static s16 w;
 w+=(s16)(camA-last);last=camA;while(w<0)w+=TURN;while(w>=TURN)w-=TURN;
 {u16 x=(u16)w*45;x+=(u16)w>>1;x+=(u8)(((u16)w<<1)>>8);ang=(u8)(x>>8);}
}
static u8 cam_plan(void){
 s16 d,p;u16 b,c;u8 k=0,go=0,n;
 static u16 oA,oc;static s16 op;
 cbn=0;oA=camA;oc=camcol;op=pan;
 if(cam_spin){camA+=cam_spin;go=1;}
 else{
  s8 e=axis_-ang;if(e>64||e<-64)e+=128;
  if(e>1||e<-1){d=(s16)e*6>>4;if(d>6)d=6;else if(d<-6)d=-6;if(!d)d=e>0?1:-1;camA+=d;go=1;}
 }
 {s16 x=focus<2?PX(f[focus].x):(PX(f[0].x)+PX(f[1].x))>>1,z=focus<2?PX(f[focus].z):(PX(f[0].z)+PX(f[1].z))>>1;
  p=P7(smul((s8)x,CS(ang))+smul((s8)z,SN(ang)));if(p>48)p=48;if(p<-48)p=-48;}
 if(p!=pan){d=p-pan;if(d>2)d=2;if(d<-2)d=-2;if(go||d>1||d<-1){pan+=d;go=1;}}
 if(!go)return 0;
 set_ang();
 b=camA-128+((pan*9)>>5);c=b>>3;
 while(camcol!=c&&cbn<2&&k<5){
  if((s16)(c-camcol)>0){camcol++;n=load_col(camcol+27,cbn++);}
  else{camcol--;n=load_col(camcol+5,cbn++);}
  if(n==0xFF){ /* out of time: undo the whole step and retry next frame (tiles already loaded stay cached) */
   camA=oA;camcol=oc;pan=op;cbn=0;set_ang();return 0xFF;}
  k+=n;
 }
 if(camcol!=c)b=(s16)(c-camcol)>0?(camcol<<3)+7:camcol<<3;
 bscroll=b;floor_plan();cam_go=1;return k;
}
static void mq(u8 x,u8 y,u16 v){qa[qt]=XYtoADDR(x,y);qv[qt]=v;qt=(qt+1)&63;}
static void flush(u8 n){while(n--&&qh!=qt){SMS_setAddr(qa[qh]);SMS_setTile(qv[qh]);qh=(qh+1)&63;}}
static u8 vb;
static void vsync(void){
 u8 a,n,moved=cam_go,lag=vcount_-vb;
 /* A little late is not a lost frame: if there is still upload time in this frame, carry on at once. */
 if(!lag||left()<(cam_go?64:24)){a=vcount_;while(vcount_==a);lag=lag&&1;}else lag=0;
 vb=vcount_;
 vram_busy=!split_on;
 sat_copy();
 if(split_on){
  if(cam_go)memcpy(sh_now,sh_next,6);
  a=0;if(shake){shake--;a=(shake&2)?2:0;}
  hs_now=a-(u8)bscroll;
 }
 if(game_state==4){livef++;if(lag){lagn++;maxlag=lag;}}
 fcount++;
 if(split_on){
  if(cam_go){cam_go=0;
   for(n=0;n<cbn;n++)put_col(n);
   floor_draw();flush(6);
  }else{
   if(gl_src){SMS_mapROMBank(GLYPH_BANK);up_src=gl_src;SMS_setAddr(gl_dst);tile_blit();tile_blit2();gl_src=0;}
   flush(12);
   if(!cam_lock)cam_plan();
  }
 }
 /* whatever time is left goes to the fighters' tiles: about 4.7 lines a sprite */
 a=(f[1].loading&&!f[0].loading)||(!f[0].loading&&f[1].st==ATTACK);
 for(n=0;n<2;n++,a^=1){u8 m=left();if(m<8)break;m=(u8)((u16)(u8)(m-3)*51>>8);if(m)pump(a,m);}
 if(split_on&&!cam_go&&!cam_lock&&moved&&left()>26)cam_plan();     /* time to spare: turn again next frame */
 vram_busy=0;
 pads();
}
#pragma save
#pragma opt_code_size
/* ---------- text ---------- */
static u8 chr(char c){
 if(c>='A'&&c<='Z')return c-'A'+1;if(c>='0'&&c<='9')return c-'0'+27;
 switch(c){case '.':return 37;case '!':return 38;case '-':return 39;case '?':return 40;case '>':return 41;case '/':return 42;case ',':return 37;}
 return 0;
}
static void at_(u8 x,u8 y){SMS_setNextTileatXY(x+WX,y+WY);}
static void mh(u8 x,u8 y,u16 v){mq(x+WX,y+WY,v);}
static void text(u8 x,u8 y,const char*s){at_(x,y);while(*s)SMS_setTile(chr(*s++));}
static u8 slen(const char*s){u8 n=0;while(*s++)n++;return n;}
static void ctext(u8 y,const char*s){text(10-(slen(s)>>1),y,s);}
static void page(const u8*q){u8 x,y;SMS_mapROMBank(TEXT_BANK);
 while((x=*q)!=0xFE){y=q[1];q+=2;if(x==0xFF)x=10-(slen((const char*)q)>>1);text(x,y,(const char*)q);while(*q++);}}
static void blank(u8 x,u8 y,u8 n){at_(x,y);while(n--)SMS_setTile(0);}

static void clear(void){
 SMS_disableLineInterrupt();split_on=0;SMS_displayOff();game_state=9;cam_go=0;qh=qt=0;gl_src=0;SMS_setBGScrollX(0);
 SMS_VRAMmemsetW(XYtoADDR(0,0),0,32*24*2);
 satn=0;saty[0]=0xD0;skt=0;SMS_waitForVBlank();sat_copy();
 SMS_mapROMBank(FONT_BANK);SMS_loadTiles(FONT_PTR,0,FONT_TILES*32);
}
static void load_scene(const Ref*r,u8 w,u8 h,u8 x,u8 y){
 const u8*p=r->p;u16 n;u8 i;
 SMS_mapROMBank(r->bank);GG_loadBGPalette(p);p+=32;n=*(const u16*)p;p+=2;
 for(i=0;i<h;i++){SMS_loadTileMap(x+WX,y+WY+i,p,(u16)w*2);p+=(u16)w*2;}
 SMS_loadTiles(p,FONT_TILES,n*32);
}
static u16 spal[16];
static void sprite_pal(void){
 u8 i;spal[0]=0;spal[8]=0xFFF;
 for(i=0;i<7;i++){spal[1+i]=f[0].ch<6?fpal[f[0].ch][0][i]:0;spal[9+i]=f[1].ch<6?fpal[f[1].ch][f[0].ch==f[1].ch][i]:0;}
 GG_loadSpritePalette(spal);
}

/* ---------- HUD ---------- */
static u8 hpx(u8 hp){hp=(u8)((u16)(hp*158)>>8);return hp;}
static void bar(u8 i,u8 cell){ /* cell 0 = innermost */
 u8 hp=f[i].hpd,k=cell<<3;if(cell>7)return;if(hp){hp=hpx(hp);if(!hp)hp=1;}k=hp>k?hp-k:0;if(k>8)k=8;
 if(i==0)mh(7-cell,0,BAR_TILE+k);
 else mh(12+cell,0,(BAR_TILE+k)|TILE_FLIPPED_X);
}
static void pips(void){u8 i,j;if(mode!=TRAINING)for(i=0;i<2;i++)for(j=0;j<2;j++)mh(i?12+j:7-j,1,BAR_TILE+10+(f[i].wins>j));}
static void hud_time(void){mh(9,0,27+timer/10);mh(10,0,27+timer%10);}
static void hud(void){
 u8 i,j;blank(0,0,20);blank(0,1,20);
 for(i=0;i<2;i++)for(j=0;j<8;j++)bar(i,j);pips();
 text(0,1,names[f[0].ch]);text(20-slen(names[f[1].ch]),1,names[f[1].ch]);hud_time();flush(63);
}
static u8 ban_x,ban_n;
static void banner(const char*s);
static void put_hud(const char*s){u8 i;for(i=0;i<20;i++)mh(i,1,*s?chr(*s++):0);}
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
  mq((ban_x+i)&31,8+k,((const u16*)(0x8000+(c%COLS)*40))[(3+k)*2]);}
 for(i=0;i<5;i++){vsync();build();}
 cam_lock=0;
}

#pragma restore
/* ---------- fight logic ---------- */
static void set(Fighter*p,u8 s){p->st=s;p->tm=0;p->step=0;p->done=0;p->buf=0;p->v=0;p->low=0;p->ut=p->dt=0;}
static void attack(Fighter*p,u8 m){
 set(p,ATTACK);p->mv=m==M_SIG?M_SIG+p->ch:m;p->low=(m==M_SWEEP||m==M_UPPER);
 sfx(m==M_SIG?SFX_CHARGE:m==M_THROW?SFX_MOVE:SFX_SWING);
}
static void spark(Fighter*q,s8 o,u8 h,u8 t){o=Q3(o);skx=q->sx+(q->face?-o:o);sky_=q->sy-Q3(h)-8;sktype=t;skt=10;}
#define near_() near_px
static void damage(Fighter*q,Fighter*p,u8 d){
 u16 v=((u16)d*stats[p->ch].power*stats[q->ch].guts)>>8;
 if(q->jug)v=(v+1)>>1;
 if(cpu2&&p==&f[1])v=skill==0?(v*3)>>2:v;
 if(!v)v=1;
 if(p->combo>1)p->cdmg+=(u8)v;else p->cdmg=(u8)v;
 q->hp=q->hp>v?q->hp-(u8)v:0;
 if(mode==TRAINING&&q->hp<12)q->hp=12;
}
/* a throw connects only on a standing, grounded, unguarded-or-not opponent right in front; crouching ducks it */
static void try_grab(Fighter*p,Fighter*q){
 if(near_px>36||q->y||q->low||q->inv||(q->st>GUARD&&q->st!=DASHF&&q->st!=DASHB)||q->st==JUMP)return;
 p->done=1;set(p,GRAB);set(q,HELD);q->tech=0;q->face=p->face^1;q->h=p->h+128;sfx(SFX_GRAB);
}
#pragma save
#pragma opt_code_size
#define p (&me)
static void hit_me(u8 i){
 static Fighter*q;static const Move*m;static s16 d,dx,dz,lat;static u8 back,h,g,fl;static s8 c,s;
 q=i?&f[0]:&f[1];m=&moves[p->mv];if(p->step!=m->act)return;
 if(p->tm<2&&p->mv!=M_AKICK)return;                   /* let the pose land on screen first */
 if(q->inv||q->st==DOWN||q->st==GETUP||q->st>=WIN)return;
 /* true 3D test: how far along my line of attack, and how far off it */
 if(near_px>100)return;dx=PX(q->x)-PX(p->x);dz=PX(q->z)-PX(p->z);c=CS(p->h);s=SN(p->h);
 d=P7(smul((s8)dx,c)+smul((s8)dz,s));lat=P7(smul((s8)dz,c)-smul((s8)dx,s));if(lat<0)lat=-lat;
 if(d<-6||d>m->reach+stats[p->ch].reach+9)return;
 if(lat>((m->fl&F_TRACK)?44:12))return;
 if(p->mv==M_THROW){if(lat<=14)try_grab(p,q);return;}
 h=(u8)(q->y>>4);
 if(q->st==FALL){if(h>58||q->jug>4)return;}
 else if(q->y>0){if(m->lvl==LOW||h>40)return;}
 if(p->mv==M_AKICK&&p->y>(44<<4))return;
 if(q->low&&m->lvl==HIGH&&q->y==0)return;
 p->done=1;
 {s8 e=q->h+128-p->h;fl=e>40||e<-40;}                 /* caught from the side or behind */
 back=!fl&&q->held&(q->face?R:L);
 g=back&&q->y==0&&(q->st<=CROUCH||q->st==GUARD)&&q->st!=JUMP&&!(q->low?m->lvl==MID:m->lvl==LOW);
 if(g&&m->fl&F_CRUSH){  /* guard break: no damage to speak of, but wide open */
  set(q,HIT);q->step=1;q->stun=38;q->v=20;q->va=p->h;if(q->hp>3)q->hp-=2;hitstop=8;shake=8;sfx(SFX_CRUSH);spark(q,10,44,1);p->combo=0;q->hitby=2;return;}
 if(g){ h=q->low;set(q,GUARD);q->low=h;q->stun=10+(m->fl&F_HEAVY?6:0);q->v=22;q->va=p->h;hitstop=4;sfx(SFX_BLOCK);
  spark(q,14,h?26:44,1);
  if(m->fl&F_CHIP&&q->hp>2)q->hp-=2;
  move(p,-48,p->h);q->hitby=1;return;}
 p->combo=(q->st==HIT||q->st==FALL)?p->combo+1:1;if(p->combo>1)p->cshow=70;
 damage(q,p,m->dmg+((fl||q->st==ATTACK)?m->dmg>>2:0));     /* counter hit bonus */
  spark(q,6,q->st==FALL?h+14:m->lvl==LOW?12:m->lvl==HIGH?56:42,0);
 sfx(m->fl&F_HEAVY?SFX_HEAVY:SFX_HIT);hitstop=m->fl&F_HEAVY?9:5;if(m->fl&F_HEAVY)shake=8;
 q->hitby=2;q->face=p->face^1;q->va=p->h;q->wall=0;q->h=p->h+128;
 if(q->st==FALL||q->y>0){u8 j=q->jug+1;set(q,FALL);q->jug=j;q->vy=m->fl&F_LAUNCH?46:44-j*5;q->v=14;}
 else if(q->hp==0||(m->fl&F_LAUNCH)){set(q,FALL);q->jug=0;q->vy=(m->fl&F_LAUNCH)?66:46;q->v=(m->fl&F_LAUNCH)?9:26;}
 else if(m->fl&F_KNOCK){set(q,FALL);q->jug=3;q->vy=m->lvl==LOW?26:38;q->v=(m->push>>1)+8;}
 else{set(q,HIT);q->step=m->lvl!=HIGH;q->stun=m->stun;q->v=m->push;}
}
#undef p
#pragma restore
static void check_hit(u8 i){if(i?f[1].st!=ATTACK||f[1].done:f[0].st!=ATTACK||f[0].done)return;load_me(i);hit_me(i);store_me();}
/* how far this fighter is turned towards the camera: 0 = side on, 64 = facing it, negative = away */
static s8 facing(Fighter*p){return p->face?ang+128-p->h:p->h-ang;}
static const u8 walk8[8]={4,46,5,47,6,48,7,49};
static u8 idle_view(Fighter*p){s8 t=facing(p);u8 k=(p->anim>>3)&3;
 if(t>13)return 65+(k>>1);if(t<-13)return 67+(k>>1);return k;}
static u8 win_view(Fighter*p){s8 t=facing(p);if(p->tm<25)return 44;if(t<8)return 45;t=(t+8)>>4;return 68+(t>6?6:t);}
#define p (&me)
static void think_me(u8 i){
 static Fighter*q;static u8 k,e,fw,bk,tap;static const Stat*s;static const Move*m;
 q=i?&f[0]:&f[1];k=p->held;e=p->press;tap=0;s=&stats[p->ch];if(p->face){fw=L;bk=R;}else{fw=R;bk=L;}
 if(p->tapt)p->tapt--;
 if(e&(L|R)){u8 t=e&(L|R);if(p->tapt&&p->tapk==t){tap=t;p->tapt=0;}else{p->tapk=t;p->tapt=14;}}
 p->tm++;p->anim++;
 if(p->inv)p->inv--;if(p->tech)p->tech--;
 switch(p->st){
 case GUARD:
  p->want=p->low?12:11;move(p,p->v,p->va);p->v-=(p->v+7)>>3;
  if(p->tm>=p->stun)set(p,IDLE);break;
 case HIT:
  p->want=30+p->step;move(p,p->v,p->va);p->v-=(p->v+7)>>3;
  if(p->tm>=p->stun)set(p,IDLE);break;
 case FALL:
  move(p,p->v,p->va);p->y+=p->vy;p->vy-=3;p->want=p->step?55:p->vy>14?32:p->vy>-18?54:33;
  if(e&(B1|B2)&&!p->tech)p->tech=26;      /* one try per fall: 26..14 counts, then a lockout */
  if(p->y<=0){p->y=0;if(p->vy<-40&&p->step==0&&p->jug<3){p->step=1;p->vy=20;shake=4;sfx(SFX_BLOCK);p->jug=5;}else if(p->hp&&p->tech>13){set(p,TECH);p->jug=0;p->inv=22;sfx(SFX_TECH);}
  else{set(p,DOWN);p->jug=0;}}break;
 case TECH:   /* quick recovery: roll back out of trouble */
  p->want=p->tm<7?63:p->tm<14?64:8;if(p->tm<15)move(p,-44,p->h);if(p->tm>18)set(p,IDLE);break;
 case GRAB:
  p->want=p->tm<14?57:p->tm<26?58:59;
  if(p->tm==26){u8 b=p->ch==0||p->ch==2||p->ch==5;  /* the big ones throw over the shoulder */
   q->face=b?p->face:p->face^1;set(q,FALL);q->va=b?p->h+128:p->h;q->v=b?34:30;q->vy=34;q->y=16*16;q->wall=0;q->tech=0;q->h=q->va+128;
   p->combo=1;damage(q,p,17);q->jug=3;sfx(SFX_HEAVY);shake=10;hitstop=6;}
  if(p->tm>46)set(p,IDLE);break;
 case HELD:
  p->want=31;move(p,near_px>24?12:near_px<20?-12:0,q->h+128);
  if(p->tm>14)p->y=p->tm<27?(p->tm-14)<<4:p->y;
  if(p->tm<15&&e&(B1|B2)){  /* escape */
   set(p,HIT);p->stun=12;p->v=30;p->va=q->h;set(q,HIT);q->stun=12;q->v=30;q->va=q->h+128;p->y=0;sfx(SFX_BLOCK);spark(p,12,46,1);break;}
  if(q->st!=GRAB){p->y=0;set(p,IDLE);}break;
 case DOWN:
  p->want=34;if(p->hp&&(p->tm>38||(p->tm>14&&(e&(U|B1|B2))))){set(p,GETUP);}break;
 case GETUP:
  p->want=p->tm<6?56:p->tm<13?35:8;if(p->tm>18){set(p,IDLE);p->inv=10;}break;
 case SIDE:   /* circle the opponent, always turning to face them; keep holding to keep walking */
  p->h=axis_+(i?128:0);p->face=p->sx>q->sx;
  move(p,p->tm<14?36:24,p->h+p->sdir);
  p->want=(p->anim&8?36:37)+((p->sdir==64)==(p->face==0)?2:0);
  if(e&(B1|B2)&&p->tm>5)goto neutral;
  if(p->tm>=15&&!(k&(U|D)))set(p,IDLE);
  if(p->tm>200)p->tm=20;break;
 case DASHF:case DASHB:
  p->h=axis_+(i?128:0);move(p,p->st==DASHF?44:-44,p->h);p->want=walk8[(p->tm>>1)&7];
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
  else if((k&(B1|B2))==(B1|B2)&&p->mv<M_THROW){attack(p,k&fw&&!(k&D)?M_THROW:M_SIG);p->str=3;break;}
  p->want=m->fr[p->step];
  if(p->step<=m->act&&p->step+1>=m->act&&!p->done)move(p,m->lunge,p->h);
  if(p->tm>=m->du[p->step]){
   p->tm=0;p->step++;
   if(p->step==m->act&&p->mv>=M_SIG)sfx(SFX_SWING);
   if(p->step>m->act&&p->buf&&p->str<3){const Chain*c=chains[p->ch];u8 n=6;
    for(;n;n--,c++)if(c->from==p->mv&&c->btn==p->buf){u8 s=p->str+1;attack(p,c->to);p->str=s;break;}
    if(n)break;}
   if(p->step>=m->n){set(p,IDLE);}
  }break;
 case WIN:p->want=win_view(p);if(p->tm>60)p->tm=60;break;
 default:
 neutral:
  p->jug=0;p->str=0;
  p->h=axis_+(i?128:0);p->face=p->sx==q->sx?i:p->sx>q->sx;fw=p->face?L:R;bk=p->face?R:L;
  if((k&(B1|B2))==(B1|B2)&&e&(B1|B2)){attack(p,k&fw&&!(k&D)?M_THROW:M_SIG);p->str=3;break;}
  if(e&B1){attack(p,k&D?M_UPPER:k&fw?M_HEAVY:M_JAB);break;}
  if(e&B2){attack(p,k&D?M_SWEEP:k&fw?M_THRUST:k&bk?M_BREAK:M_ROUND);break;}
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
   p->st=WALKB;move(p,-s->back,p->h);p->want=walk8[7-((p->anim>>2)&7)];}
  else if(k&fw){p->st=WALKF;move(p,s->walk,p->h);p->want=walk8[(p->anim>>2)&7];}
  else{p->st=IDLE;p->want=idle_view(p);}
 }
}
#undef p
static void think_player(u8 i){load_me(i);think_me(i);store_me();}
#define RING 112
static void bearings(void){static s16 dx,dz,ox,oz;dx=PX(f[1].x)-PX(f[0].x);dz=PX(f[1].z)-PX(f[0].z);
 if(dx==ox&&dz==oz)return;ox=dx;oz=dz;
 if(dx>127||dx<-127||dz>127||dz<-127){dx>>=1;dz>>=1;near_px=hyp8((s8)dx,(s8)dz);near_px=near_px>125?250:near_px<<1;}
 else near_px=hyp8((s8)dx,(s8)dz);
 if(near_px>1)axis_=atan8(dz,dx);}
static void separate(void){
 u8 i;s16 r;
 bearings();
 if(near_px<22&&f[0].st<HELD&&f[1].st<HELD&&f[0].y<400&&f[1].y<400&&f[0].st!=DOWN&&f[1].st!=DOWN){r=(22-near_px)<<3;if(r>24)r=24;move(&f[0],-r,axis_);move(&f[1],r,axis_);}
 if(near_px>150){r=(near_px-150)<<3;if(r>40)r=40;move(&f[0],r,axis_);move(&f[1],-r,axis_);}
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
 const Style*z=&styles[p->ch];
 lv=((u16)blk[skill]*(128+(z->guard>>1)))>>8;lv+=ladder*8;if(lv>250)lv=250;
 p->press=0;
 if(p->st==HELD){if(p->tm==9&&rnd()<(lv>>1))p->press=B1;p->held=0;return;}
 if(p->st==FALL){if(p->y<400&&p->vy<0&&!p->tech&&(rnd()&15)==0&&rnd()<lv)p->press=B1;p->held=0;return;}
 /* react to an incoming attack once */
 if(q->st==ATTACK){
  if(!ai_seen){ai_seen=1;
   if(d<74&&rnd()<lv){u8 l=moves[q->mv].lvl;ai_qn=0;
    r=rnd();
    if(r<z->side&&l!=LOW&&!(moves[q->mv].fl&F_TRACK)){ai_push(r&1?D:U);ai_t=20;ai_hold=0;ai_circ=0;}
    else{ai_hold=bk|((l==LOW)||(l==HIGH&&r<80)?D:0);ai_t=26;}
   }}
 }else{if(ai_seen&&p->hitby==1&&rnd()<lv){ai_qn=0;ai_t=0;ai_push(rnd()&1?B1:D|B1);ai_push(B1);}ai_seen=0;p->hitby=0;}
 /* juggle follow-ups */
 if(q->st==FALL&&d<52&&q->jug<3&&p->st<=WALKB&&!ai_qn&&(fcount&3)==0&&rnd()<lv){ai_push(B1);ai_push(rnd()&1?B1:B2);ai_hold=0;ai_t=10;}
 if(ai_t)ai_t--;
 else{
  r=rnd();ai_hold=0;ai_t=slowt[skill]+(rnd()&15);
  if(ai_t>z->pace)ai_t-=z->pace;if(ladder>3&&ai_t>8)ai_t-=6;
  if(q->st==DOWN||q->st==GETUP){ai_hold=r<120?bk:0;ai_t=14;}
  else if(d>90){if(rnd()<z->press||r<90)ai_hold=fw;else if(r<150)ai_hold=0;
   if(r<60){p->tapk=fw;p->tapt=14;ai_push(fw);}else if(rnd()<z->jump>>1)ai_push(U|fw);}
  else if(rnd()<z->side>>1){ai_push(r&1?D:U);ai_circ=r<150?(r&1?D:U):0;ai_t=24+(r>>3);}
  else if(d>50){
   if(rnd()<z->jump>>1){ai_push(U|fw);ai_push(B2);}
   else if(rnd()<z->press>>1)ai_hold=fw;
   else if(r<60)ai_push(fw|B2);else if(r<100)ai_push(B2);else if(r<130)ai_push(B1|B2);else if(r<160)ai_push(D|B2);else if(r<205)ai_hold=bk;else ai_hold=fw;}
  else{u8 g=q->st==GUARD||(q->held&(q->face?R:L));   /* a turtle gets grabbed or cracked open */
   if(rnd()<(g?z->grab:z->grab>>2)&&d<38)ai_push(fw|B1|B2);
   else if(g&&rnd()<z->crush)ai_push(bk|B2);
   else if(rnd()<z->press||r<80){ /* one of this fighter's own strings */
    ai_push(r&64?D|B2:B1);ai_push(r&1?B1:B2);if(r&2)ai_push(r&4?B1:B2);if(r&8)ai_push(r&16?B1:B2);}
   else if(r<120)ai_push(D|B1);else if(r<150)ai_push(fw|B1);else if(r<166)ai_push(B1|B2);else ai_hold=bk;}
 }
 k=ai_hold;if(p->st==SIDE)k=ai_t>4?ai_circ:0;
 if(ai_qt)ai_qt--;
 else if(ai_qn){ /* send next queued press when it can matter */
  if(p->st<=CROUCH||p->st==ATTACK||p->st==JUMP){u8 i,c=ai_q[0];k=c|((c&(B1|B2))||c==U||c==D?0:ai_hold);p->press=c&(B1|B2|U|D|L|R);
   for(i=1;i<4;i++)ai_q[i-1]=ai_q[i];ai_qn--;ai_qt=(c&U)?22:7;}
 }
 p->held=k;
}

#pragma save
#pragma opt_code_size
u8 dummy;   /* training partner: stand, crouch, guard, fight */
static void train(void){Fighter*p=&f[1];
 if(dummy==3){ai();return;}
 p->press=0;p->held=dummy==1?D:dummy==2?(p->face?R:L)|(f[0].st==ATTACK&&moves[f[0].mv].lvl==LOW?D:0):0;
}
static void bearings(void);
static void face_off(void){
 u8 i;for(i=0;i<2;i++){Fighter*p=&f[i];u8 w=p->wins,c=p->ch;s8 b=p->buf_on;
  memset(p,0,sizeof(Fighter));p->wins=w;p->ch=c;p->buf_on=b;p->shown=0xFF;
  p->x=i?46*16:-46*16;p->face=i;p->h=i?128:0;p->sx=i?174:82;p->sy=GROUND;p->hp=104;p->hpd=104;p->anim=i*13;}
 timer=60;ttick=0;hitstop=shake=0;axis_=0;near_px=92;cam_spin=0;cam_lock=0;focus=2;ban_n=0;pan=0;ai_circ=0;ai_qn=ai_t=ai_seen=ai_hold=0;
}
#pragma restore
static void num(u8 x,u8 y,u8 v){if(v>99){mh(x,y,28);v-=100;if(v>99)v=99;}else mh(x,y,0);mh(x+1,y,27+v/10);mh(x+2,y,27+v%10);}
static void hud_tick(void){
 static u8 i;static Fighter*p;i=fcount&1;p=&f[i];
 if(p->hpd!=p->hp){if(p->hpd>p->hp){p->hpd--;bar(i,hpx(p->hpd)>>3);if(p->hpd>p->hp){p->hpd--;bar(i,hpx(p->hpd)>>3);}}
  else{p->hpd++;bar(i,(u8)(hpx(p->hpd)-1)>>3);}}
 if(p->cshow){u8 x=8;
  if(p->cshow==70){mh(x,1,27+(p->combo>9?9:p->combo));mh(x+1,1,8);mh(x+2,1,9);mh(x+3,1,20);}
  if(p->cshow<4){mh(x,1,0);mh(x+1,1,0);mh(x+2,1,0);mh(x+3,1,0);p->cshow=1;}
  p->cshow=p->cshow>2?p->cshow-2:0;}
 if(mode==TRAINING&&!i){ /* total damage of the last string, and health creeps back */
  static u8 sd,rest;if(sd!=p->cdmg){sd=p->cdmg;num(12,1,sd);}
  if(f[1].st==HIT||f[1].st==FALL||f[1].st==DOWN||f[0].st==HIT||f[0].st==FALL)rest=0;else if(rest<30)rest++;
  if(rest>=30){for(i=0;i<2;i++)if(f[i].hp<104)f[i].hp++;}
 }
}
static void world(u8 live){
 u8 i;
 if(hitstop){hitstop--;
  /* buffer presses made during hit-stop so strings feel responsive */
  for(i=0;i<2;i++)if(live&&!(i&&cpu2)&&f[i].st==ATTACK){if(pp[i]&B1)f[i].buf=1;else if(pp[i]&B2)f[i].buf=2;}
  return;}
 if(live){f[0].held=pk[0];f[0].press=pp[0];f[1].held=pk[1];f[1].press=pp[1];}else f[0].held=f[0].press=f[1].held=f[1].press=0;
 if(live&&cpu2){if(mode==TRAINING)train();else ai();}
 think_player(0);think_player(1);
 separate();
 if(fcount&1){check_hit(0);check_hit(1);}else{check_hit(1);check_hit(0);}
}
static void tick(u8 live){vsync();world(live);hud_tick();build();}
static void ticks(u8 n){while(n--)tick(0);}

#pragma save
#pragma opt_code_size
/* every round opens a quarter turn away and the camera swings round to the fighters */
static void place_cam(u8 side){
 u8 j;u16 b;camA=TURN*22+(side?-315:315);set_ang();b=camA-128;camcol=b>>3;bscroll=b;
 for(j=5;j<=27;j++){while(load_col(camcol+j,0)==0xFF);put_col(0);}
 floor_plan();memcpy(sh_now,sh_next,8);floor_draw();cam_go=0;
}
static void go_live(u8 side){
 face_off();place_cam(side);game_state=3;stream_all();hud();build();stream_all();SMS_waitForVBlank();sat_copy();
 hs_now=-(u8)bscroll;SMS_setLineCounter(6);SMS_displayOn();SMS_waitForVBlank();split_on=1;SMS_enableLineInterrupt();vb=vcount_;
}
static void enter_stage(void){
 clear();stbank=arena_bank[stage_no];SMS_mapROMBank(stbank);
 GG_loadBGPalette((const u8*)0x8000+7200);SMS_loadTiles((const u8*)0x8000+7232,STAGE_BASE,FLOOR_TILES*32);
 memset(cache,0xFF,sizeof(cache));
 SMS_mapROMBank(SPARK_BANK);SMS_loadTiles(SPARK_PTR,256+MAXSPR*8,16*32);
 sprite_pal();go_live(0);
}
static void reset_round(void){SMS_disableLineInterrupt();split_on=0;SMS_displayOff();go_live(round_no&1);}
#pragma restore
#pragma save
#pragma opt_code_size
static const char*const dtxt[4]={"DUMMY- STANDS","DUMMY- CROUCHES","DUMMY- GUARDS","DUMMY- FIGHTS"};
static void hud_names(void){
 u8 i,j;const char*s;put_hud("");
 for(i=0;i<2;i++){s=names[f[i].ch];j=i?20-slen(s):0;while(*s)mh(j++,1,chr(*s++));}
 pips();
}
/* 1 carries on, up leaves the match; in training 2 changes what the partner does. Returns 1 to quit. */
static u8 do_pause(void){
 u8 q=0;
 mute=1;PSGSilenceChannels();banner("PAUSE");put_hud(mode==TRAINING?"1 GO  2 CPU  UP QUIT":"1 GO         UP QUIT");
 for(;;){vsync();build();
  if(st_p||(pp[0]&B1))break;
  if(pp[0]&U){q=1;break;}
  if(mode==TRAINING&&pp[0]&B2){dummy=(dummy+1)&3;put_hud(dtxt[dummy]);}}
 for(;qh!=qt;){vsync();build();}
 unbanner();hud_names();PSGRestoreVolumes();mute=0;vb=vcount_;return q;
}
static const char*const rtxt[3]={"ROUND 1","ROUND 2","ROUND 3"};
/* one match to `goal` rounds. returns winning side, 255 if abandoned */
static u8 fight(u8 goal){
 u8 i,w,perfect;static void*const tune[6]={MUS_FIGHT2,MUS_FIGHT4,MUS_FIGHT5,MUS_FIGHT1,MUS_FIGHT3,MUS_BOSS};
 f[0].wins=f[1].wins=0;round_no=0;
 enter_stage();music(tune[stage_no]);
 for(;;){
  game_state=3;
  if(mode==SURVIVAL&&hp_carry<104){f[0].hp=hp_carry;}
  if(!round_no)for(i=0;i<2;i++)set(&f[i],WIN);            /* both show off while the camera swings in */
  ticks(76);for(i=0;i<2;i++)set(&f[i],IDLE);
  if(mode!=TRAINING){banner(goal<2?"READY":round_no<2?rtxt[round_no]:rtxt[2]);ticks(40);unbanner();banner("FIGHT!");for(;qh!=qt;){vsync();build();}
   vox(VOX_FIGHT_BANK,VOX_FIGHT,VOX_FIGHT_N);vb=vcount_;ticks(8);unbanner();}
  vb=vcount_;game_state=4;
  while(f[0].hp&&f[1].hp&&timer){
   tick(1);
   if(mode==TIMEATK)ta_frames++;
   if(mode!=TRAINING&&++ttick>=60){ttick=0;timer--;hud_time();}
   if(st_p&&do_pause())return 255;
  }
  game_state=5;
  if(!f[0].hp||!f[1].hp){sfx(SFX_KO);shake=14;
   cam_spin=2;for(i=0;i<40;i++){tick(0);vsync();build();}cam_spin=0;       /* slow motion */
   banner("K.O.");for(;qh!=qt;){vsync();build();}
   vox(VOX_KO_BANK,VOX_KO,VOX_KO_N);vb=vcount_;}
  else banner("TIME UP");
  w=f[0].hp>f[1].hp?0:f[1].hp>f[0].hp?1:2;
  ticks(40);unbanner();
  if(w<2){perfect=f[w].hp==104;f[w].wins++;hp_carry=f[0].hp;
   for(i=0;i<60&&(f[w].y||f[w].st>CROUCH);i++)tick(0);
   set(&f[w],WIN);for(i=0;i<2;i++)mh(w?12+i:7-i,1,BAR_TILE+10+(f[w].wins>i));
   if(perfect&&mode!=SURVIVAL){banner("PERFECT");ticks(50);unbanner();}
   focus=w;cam_spin=w?4:-4;ticks(goal<2?70:120);cam_spin=0;      /* the camera walks round to face the winner */
   if(f[w].wins>=goal)return w;
  }else{banner("DRAW");ticks(80);unbanner();if(goal<2||round_no>=4)return 1;}
  round_no++;reset_round();
 }
}

#pragma restore
/* ---------- screens ---------- */
#pragma save
#pragma opt_code_size
static void on(void){SMS_displayOn();vb=vcount_;}
static void idle_vs(void){SMS_waitForVBlank();vb=vcount_;fcount++;pads();}
#define GO (B1|B2)
static void wait1(void){do idle_vs();while(!(pp[0]&GO||st_p));sfx(SFX_OK);}
/* a scene in one of the arenas: the camera circles while captions run in the two fixed rows. 1 = skipped */
static u8 cinema(u8 st,u8 c0,u8 c1,const u8*cap){
 u8 i,j,n,t,x,turn=0;char ln[24];
 stage_no=st;f[0].ch=c0;f[1].ch=c1;f[0].wins=f[1].wins=0;enter_stage();game_state=5;
 for(i=0;i<20;i++){mh(i,0,0);mh(i,1,0);if(i%6==5){vsync();build();}}while(qh!=qt){vsync();build();}
 if(c1>5){f[0].x=0;axis_=0;}
 for(i=0;i<2;i++)set(&f[i],c1>5?WIN:IDLE);
 cam_spin=-1;
 for(;;){
  SMS_mapROMBank(TEXT_BANK);if(*cap==0xFE)return 0;
  for(j=0;j<2;j++){
   SMS_mapROMBank(TEXT_BANK);for(n=0;(ln[n]=*cap++)!=0;n++);x=10-(n>>1);
   for(i=0;i<20;i++)mh(i,j,i>=x&&i<x+n?chr(ln[i-x]):0);
   for(;qh!=qt;){vsync();build();if(pp[0]&GO||st_p)return 1;}
  }
  for(t=0;t<150;t++){
   for(i=0;i<2;i++){Fighter*p=&f[i];p->anim++;p->tm=60;p->want=p->st==WIN?win_view(p):idle_view(p);}
   vsync();build();
   if(++turn==(c1>5?150:120)){turn=0;cam_spin=-cam_spin;}
   if(pp[0]&GO||st_p)return 1;}
 }
}
static void intro(void){
 music(MUS_STORY);
 if(cinema(0,0,1,PG_INTRO0))return;if(cinema(2,2,4,PG_INTRO1))return;cinema(5,5,9,PG_INTRO2);
}
static const char*const sk[3]={"EASY  ","NORMAL","HARD  "};
static void info(const u8*pg){clear();SMS_mapROMBank(title_dir[0].bank);GG_loadBGPalette(title_dir[0].p);page(pg);on();wait1();}
static void clock_txt(u8 x,u8 y,u16 fr){u16 s=fr/60;u8 m=(u8)(s/60),z=(u8)(s%60);
 at_(x,y);SMS_setTile(27+m/10);SMS_setTile(27+m%10);SMS_setTile(39);SMS_setTile(27+z/10);SMS_setTile(27+z%10);}
static void title(void){
 u8 i,m=0;u16 w;static u8 sel=0;static const char*const it[7]={"ARCADE","EXHIBITION","SURVIVAL","TIME ATTACK","TRAINING","SKILL","HOW TO"};
redo:
 f[0].ch=f[1].ch=9;clear();game_state=0;load_scene(&title_dir[0],20,18,0,0);
 if(!m){m=1;music(MUS_TITLE);}
 on();
 for(i=0,w=0;;i++){idle_vs();rng+=fcount;if((i&63)==0)ctext(16," PUSH START ");if((i&63)==40)blank(4,16,12);if(pp[0]&GO||st_p)break;
  if(++w>900){intro();m=0;goto redo;}}
 sfx(SFX_OK);
 for(i=0;i<9;i++)blank(2,9+i,16);
 for(;;){
  for(i=0;i<7;i++){text(3,10+i,sel==i?">":" ");text(5,10+i,it[i]);}text(11,15,sk[skill]);
  do{idle_vs();rng+=fcount+7;}while(!(pp[0]||st_p));
  if(pp[0]&U){sel=sel?sel-1:6;sfx(SFX_MOVE);}else if(pp[0]&D){sel=sel<6?sel+1:0;sfx(SFX_MOVE);}
  else if(sel==5){skill=pp[0]&L?(skill?skill-1:2):(skill<2?skill+1:0);sfx(SFX_MOVE);}
  else if(pp[0]&GO||st_p){sfx(SFX_OK);if(sel==6){info(PG_HOW);info(PG_HOW2);info(PG_STR);info(PG_STR2);goto redo;}mode=sel;return;}
 }
}
static void sel_mark(u8 c0,u8 c1,u8 ok,u8 two){
 blank(0,6,20);blank(0,1,20);blank(0,17,20);
 text(1+c0*3,6,ok&1?"OK!":"YOU");text(0,17,names[c0]);
 if(two){text(1+c1*3,1,ok&2?"OK!":"FOE");text(20-slen(names[c1]),17,names[c1]);}
 else text(20-slen(homes[c0]),17,homes[c0]);
}
static void portraits(void){SMS_mapROMBank(PORT_BANK);GG_loadBGPalette(PORT_PTR);SMS_loadTiles(PORT_PTR+32,FONT_TILES,72*32);}
/* exhibition and training pick both fighters, one after the other */
static void select(void){
 u8 i,j,ok=0,ch,c,t,e,two=mode==EXHIB||mode==TRAINING;
 clear();game_state=1;portraits();
 for(j=0;j<4;j++){at_(1,2+j);for(i=0;i<18;i++)SMS_setTile(FONT_TILES+j*18+i);}
 ctext(0,"PICK YOUR FIGHTER");
 f[0].wins=f[1].wins=0;f[0].ch=2;f[1].ch=two?3:9;
 face_off();f[0].sx=two?88:128;f[1].sx=168;
 sprite_pal();sel_mark(2,3,0,two);stream_all();build();SMS_waitForVBlank();sat_copy();on();music(MUS_MENU);
 for(t=0;;){
  vsync();ch=0;if(st_p)pp[0]|=B1;
  for(i=0;i<=two;i++){
   e=i?((ok&1)&&t?pp[0]:0):pp[0];
   if(!(ok&(1<<i))){c=f[i].ch;
    if(e&L)c=c?c-1:5;if(e&R)c=c<5?c+1:0;
    if(c!=f[i].ch){f[i].ch=c;f[i].shown=0xFF;ch=1;sfx(SFX_MOVE);f[i].st=IDLE;}
    if(e&GO){ok|=1<<i;f[i].st=WIN;f[i].tm=0;ch=1;sfx(SFX_OK);t=0;}
   }
   f[i].anim++;f[i].tm++;f[i].want=f[i].st==WIN?44+(f[i].tm>20):(f[i].anim>>3)&3;if(f[i].tm>250)f[i].tm=250;
  }
  if(ch){for(i=1;i<8;i++){GG_setSpritePaletteColor(i,fpal[f[0].ch][0][i-1]);if(two)GG_setSpritePaletteColor(8+i,fpal[f[1].ch][f[0].ch==f[1].ch][i-1]);}
   sel_mark(f[0].ch,f[1].ch,ok,two);}
  build();
  if(ok&&t<250)t++;
  if(ok==(two?3:1)&&t>70)break;
 }
}
static void versus_card(void){
 clear();game_state=2;portraits();
 {u8 i,j,k;for(k=0;k<2;k++)for(j=0;j<4;j++){at_(k?14:3,5+j);for(i=0;i<3;i++)SMS_setTile(FONT_TILES+j*18+f[k].ch*3+i);}}
 if(mode!=EXHIB&&mode!=TRAINING){ctext(1,mode==SURVIVAL?"FOE   ":"STAGE   ");at_(mode==SURVIVAL?11:12,1);SMS_setTile(27+(ladder+1)/10);SMS_setTile(27+(ladder+1)%10);}
 ctext(2,places[stage_no]);ctext(7,"VS");text(2,10,names[f[0].ch]);text(18-slen(names[f[1].ch]),10,names[f[1].ch]);
 text(0,13,signame[f[0].ch]);text(20-slen(signame[f[1].ch]),15,signame[f[1].ch]);
 on();{u8 t;for(t=0;t<130&&!(t>20&&(pp[0]&GO||st_p));t++)idle_vs();}
}
static const u8*const qpg[6]={PG_Q0,PG_Q1,PG_Q2,PG_Q3,PG_Q4,PG_Q5};
static const u8*const epg[6]={PG_END0,PG_END1,PG_END2,PG_END3,PG_END4,PG_END5};
static void portrait(u8 c,const char*head,u8 q){
 u8 i;clear();load_scene(&bust_dir[c],12,13,4,1);
 ctext(0,head);if(q)page(qpg[c]);on();
 for(i=0;i<60;i++)idle_vs();
}
static u8 go_on(void){
 u8 n,t;clear();load_scene(&bust_dir[f[0].ch],12,13,4,1);ctext(15,"CONTINUE?");on();game_state=7;jingle(MUS_LOSE);
 for(n=9;n<10;n--){SMS_setTileatXY(10+WX,16+WY,27+n);for(t=0;t<60;t++){idle_vs();if(pp[0]&B1||st_p){sfx(SFX_OK);return 1;}if(pp[0]&B2)break;}if(!n)break;}
 return 0;
}
/* n-th opponent: four rivals in order, the clock last. (Tock himself meets all five, then his double.) */
static u8 foe(u8 me,u8 n){
 u8 i,c;if(me==5)return n<5?n:5;if(n>=4)return 5;
 for(i=1;;i++){c=(me+i)%6;if(c!=5&&n--==0)return c;}
}
static void finale(u8 me){
 music(MUS_STORY);cinema(me,me,9,epg[me]);
 jingle(MUS_WIN);portrait(me,"MERIDIAN CHAMPION",0);game_state=8;wait1();
 music(MUS_TITLE);info(PG_CREDITS);
}
static void arcade(void){
 u8 me=f[0].ch,w,n=me==5?6:5;cpu2=1;ladder=0;ta_frames=0;
 while(ladder<n){
  f[0].ch=me;f[1].ch=stage_no=foe(me,ladder);versus_card();w=fight(mode==TIMEATK?1:2);music_stop();
  if(w==255)return;
  if(w==0){ladder++;if(mode==ARCADE){jingle(MUS_WIN);portrait(me,"WINNER",1);game_state=6;wait1();}}
  else if(!go_on())return;
 }
 if(mode==TIMEATK){
  if(!ta_best||ta_frames<ta_best)ta_best=ta_frames;
  jingle(MUS_WIN);portrait(me,"THE LINE IS WALKED",0);text(4,15,"TIME");clock_txt(11,15,ta_frames);text(4,16,"BEST");clock_txt(11,16,ta_best);game_state=6;wait1();
 }else finale(me);
}
static void survival(void){
 u8 me=f[0].ch,w,c;cpu2=1;ladder=0;hp_carry=104;
 for(;;){
  do c=rnd()%6;while(c==me||c==f[1].ch);
  f[0].ch=me;f[1].ch=stage_no=c;versus_card();w=fight(1);music_stop();
  if(w)break;
  if(ladder<98)ladder++;hp_carry=hp_carry>84?104:hp_carry+20;    /* a breather between bouts */
 }
 if(ladder>best_surv)best_surv=ladder;
 jingle(MUS_LOSE);portrait(me,"LAST ONE STANDING",0);
 text(4,15,"BEATEN");at_(14,15);SMS_setTile(27+ladder/10);SMS_setTile(27+ladder%10);
 text(4,16,"BEST");at_(14,16);SMS_setTile(27+best_surv/10);SMS_setTile(27+best_surv%10);game_state=6;wait1();
}
static void exhibition(void){
 u8 w;cpu2=1;ladder=0;stage_no=rnd()%6;versus_card();w=fight(2);music_stop();if(w==255)return;jingle(w?MUS_LOSE:MUS_WIN);
 portrait(f[w].ch,w?"CPU WINS":"YOU WIN",1);game_state=6;wait1();
}
static void training(void){cpu2=1;ladder=0;dummy=0;stage_no=f[1].ch;versus_card();fight(1);music_stop();}
#pragma restore
void main(void){
 SMS_displayOff();smul_init();skill=1;SMS_setFrameInterruptHandler(isr);SMS_setLineInterruptHandler(line_isr);
 SMS_useFirstHalfTilesforSprites(0);SMS_setSpriteMode(SPRITEMODE_TALL);
 SMS_VDPturnOffFeature(VDPFEATURE_LEFTCOLBLANK);SMS_VDPturnOffFeature(VDPFEATURE_LOCKHSCROLL);SMS_setBackdropColor(0);
 f[0].ch=f[1].ch=9;intro();
 for(;;){title();select();switch(mode){case EXHIB:exhibition();break;case SURVIVAL:survival();break;case TRAINING:training();break;default:arcade();}music_stop();}
}
