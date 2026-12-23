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
typedef struct{u8 n;u8 fr[4];u8 du[4];u8 act;u8 reach;u8 lvl;u8 dmg;u8 stun;u8 push;u8 fl;s8 lunge;}Move;
enum{M_JAB,M_CROSS,M_HEAVY,M_UPPER,M_ROUND,M_THRUST,M_SWEEP,M_AKICK,M_SIG};
static const Move moves[]={
 /*JAB   */{3,{13,14,13,0},{4,6,5,0},1,35,HIGH,5,17,14,0,8},
 /*CROSS */{3,{15,16,15,0},{4,7,7,0},1,36,HIGH,7,19,18,0,12},
 /*HEAVY */{3,{17,18,19,0},{10,7,11,0},1,33,MID,14,24,34,F_KNOCK|F_HEAVY,14},
 /*UPPER */{3,{20,21,21,0},{8,8,12,0},1,24,MID,10,20,6,F_LAUNCH|F_HEAVY,10},
 /*ROUND */{3,{22,23,24,0},{8,7,10,0},1,40,HIGH,13,24,30,F_KNOCK|F_TRACK|F_HEAVY,4},
 /*THRUST*/{3,{25,26,25,0},{8,7,9,0},1,43,MID,11,22,40,0,8},
 /*SWEEP */{3,{27,28,27,0},{8,7,12,0},1,39,LOW,8,22,10,F_KNOCK|F_TRACK,0},
 /*AKICK */{1,{29,0,0,0},{60,0,0,0},0,38,MID,10,22,24,F_HEAVY,0},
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
static const char*const quotes[6][2]={
 {"THE GATE STAYS SHUT.","GO HOME AND DRY OFF."},{"YOU LOOKED DOWN.","NEVER LOOK DOWN."},{"GOOD STEEL BENDS ONCE.","YOU BENT TWICE."},
 {"IT IS DARK HALF THE YEAR.","I LEARNED TO AIM IN IT."},{"NO BRAKES. NO BRUISES.","WELL... NOT ON ME."},{"TWELVE BLOWS.","YOU LASTED FOUR."}};
static const char*const ends[6][4]={
 {"BRAM TOOK THE PRIZE HOME","AND BOUGHT NEW GATES.","THE TOWN HAS NOT FLOODED","SINCE. HE STILL CHECKS."},
 {"NAIRA PLANTED HER FLAG","AT BOTH ENDS OF THE LINE.","THE ICE IS LISTENING NOW.","SO IS EVERYBODY ELSE."},
 {"OKORO WELDED THE TROPHY","INTO THE HULL OF A SHIP.","IT HAS HIS NAME ON IT.","IT FLOATS JUST FINE."},
 {"SUNE LIT EVERY LAMP FROM","POLE TO POLE IN ONE NIGHT","AND THEN, AT LAST,","SLEPT UNTIL SPRING."},
 {"PIPER SKATED THE WHOLE","LINE IN NINETY DAYS.","SHE SAYS THE OCEAN PART","WAS A LONG STORY."},
 {"TOCK STRUCK MIDNIGHT ONCE","MORE, AND THEN STOPPED.","NOBODY COULD SAY WHY.","IT LOOKED LIKE A SMILE."}};
