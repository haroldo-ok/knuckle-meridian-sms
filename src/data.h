#include <string.h>
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
/* attack height */
enum{HIGH,MID,LOW};
/* flags */
#define F_LAUNCH 1
#define F_KNOCK  2
#define F_TRACK  4   /* catches side-steps */
#define F_HEAVY  8
#define F_CHIP   16
#define F_CRUSH  32  /* breaks a guard */
typedef struct{u8 n;u8 fr[4];u8 du[4];u8 act;u8 reach;u8 lvl;u8 dmg;u8 stun;u8 push;u8 fl;s8 lunge;}Move;
enum{M_JAB,M_CROSS,M_HEAVY,M_UPPER,M_ROUND,M_THRUST,M_SWEEP,M_AKICK,M_BREAK,M_THROW,M_SIG};
static const Move moves[]={
 /*JAB   */{3,{13,14,13,0},{4,6,5,0},1,35,HIGH,5,17,14,0,8},
 /*CROSS */{3,{15,16,15,0},{4,7,7,0},1,36,HIGH,7,19,18,0,12},
 /*HEAVY */{4,{17,53,18,19},{6,4,7,11},2,33,MID,14,24,34,F_KNOCK|F_HEAVY,14},
 /*UPPER */{3,{20,21,21,0},{8,8,12,0},1,24,MID,10,20,6,F_LAUNCH|F_HEAVY,10},
 /*ROUND */{4,{22,50,23,24},{4,4,7,10},2,40,HIGH,13,24,30,F_KNOCK|F_TRACK|F_HEAVY,4},
 /*THRUST*/{4,{25,51,26,25},{4,4,7,9},2,43,MID,11,22,40,0,8},
 /*SWEEP */{4,{27,52,28,27},{4,4,7,12},2,39,LOW,8,22,10,F_KNOCK|F_TRACK,0},
 /*AKICK */{1,{29,0,0,0},{60,0,0,0},0,38,MID,10,22,24,F_HEAVY,0},
 /*BREAK */{3,{60,61,62,0},{15,8,13,0},1,38,MID,9,24,16,F_HEAVY|F_CRUSH,16},
 /*THROW */{3,{57,57,57,0},{7,6,13,0},1,24,MID,0,0,0,0,14},
 /*SIG BRAM  anchor drop   */{4,{40,41,42,43},{9,10,8,14},2,36,MID,24,30,30,F_KNOCK|F_HEAVY|F_CHIP,18},
 /*SIG NAIRA crevasse kick */{4,{40,41,42,43},{7,9,7,12},2,41,MID,19,28,8,F_LAUNCH|F_HEAVY|F_CHIP,16},
 /*SIG OKORO arc flash     */{4,{40,41,42,43},{8,13,8,14},2,43,MID,25,30,56,F_KNOCK|F_HEAVY|F_CHIP,30},
 /*SIG SUNE  long night    */{4,{40,41,42,43},{6,7,7,13},3,52,MID,20,28,44,F_KNOCK|F_TRACK|F_HEAVY|F_CHIP,20},
 /*SIG PIPER jam breaker   */{4,{40,41,42,43},{6,9,11,9},2,24,MID,18,28,40,F_KNOCK|F_HEAVY|F_CHIP,48},
 /*SIG TOCK  striking hour */{4,{40,41,42,43},{8,8,9,12},2,36,MID,22,30,20,F_LAUNCH|F_TRACK|F_HEAVY|F_CHIP,20},
};
typedef struct{u8 walk,back,power,reach,guts,jump;}Stat;   /* speeds 1/16px, power/guts in /16 */
static const Stat stats[6]={{15,12,19,2,13,58},{22,18,14,0,17,68},{18,14,17,0,15,62},{19,17,15,4,17,64},{25,20,13,0,16,66},{16,13,18,3,14,58}};
static const char*const names[6]={"BRAM","NAIRA","OKORO","SUNE","PIPER","TOCK"};
static const char*const homes[6]={"LOCK KEEPER","ICE GUIDE","WELDER","LAMPLIGHTER","SKATE JAMMER","OLD CLOCK"};
static const char*const places[6]={"DUSK LOCK","WHITE CAMP","DRY DOCK NINE","AURORA HALL","THUNDER RINK","THE LONG HOUR"};
static const char*const signame[6]={"ANCHOR DROP","CREVASSE KICK","ARC FLASH","LONG NIGHT","JAM BREAKER","STRIKING HOUR"};
/* strings: after move `from`, button `btn` flows into `to`. Every fighter has a private set. */
typedef struct{u8 from,btn,to;}Chain;
#define X {255,0,0}
static const Chain chains[6][6]={
 {{M_JAB,1,M_HEAVY},{M_HEAVY,1,M_BREAK},{M_JAB,2,M_THRUST},{M_THRUST,1,M_UPPER},X,X},
 {{M_JAB,2,M_ROUND},{M_ROUND,2,M_THRUST},{M_JAB,1,M_CROSS},{M_CROSS,2,M_SWEEP},{M_SWEEP,2,M_ROUND},X},
 {{M_JAB,1,M_CROSS},{M_CROSS,1,M_HEAVY},{M_HEAVY,1,M_UPPER},{M_CROSS,2,M_SWEEP},{M_JAB,2,M_THRUST},X},
 {{M_JAB,1,M_CROSS},{M_CROSS,2,M_THRUST},{M_THRUST,1,M_CROSS},{M_THRUST,2,M_ROUND},{M_JAB,2,M_SWEEP},X},
 {{M_JAB,1,M_CROSS},{M_CROSS,2,M_ROUND},{M_ROUND,1,M_CROSS},{M_JAB,2,M_SWEEP},{M_SWEEP,1,M_UPPER},X},
 {{M_JAB,1,M_HEAVY},{M_HEAVY,2,M_ROUND},{M_JAB,2,M_SWEEP},{M_SWEEP,1,M_UPPER},{M_UPPER,1,M_CROSS},X}};
#undef X
/* how each fighter behaves under CPU control. All 0-255 chances except pace (frames shaved off thinking time). */
typedef struct{u8 press,guard,side,grab,jump,crush,pace;}Style;
static const Style styles[6]={
 {60,210,20,120,10,70,0},    /* BRAM: patient wall, punishes and grabs */
 {150,120,70,30,90,30,4},    /* NAIRA: hops in and out behind kicks */
 {210,130,30,40,20,60,3},    /* OKORO: walks you down */
 {90,170,110,30,20,40,1},    /* SUNE: keeps her distance, circles */
 {240,70,130,50,60,20,7},    /* PIPER: never stops */
 {140,190,60,80,30,90,3}};   /* TOCK: does everything on time */
