"""Text pages for a 20x18 character window. Same format as the Master System pages."""
import textwrap,re,sys,os
C=255
def page(*l):
    o=bytearray()
    for x,y,s in l: assert len(s)<=20 and (x==255 or x+len(s)<=20) and y<18,s; o+=bytes([x,y])+s.encode()+b'\0'
    return bytes(o+b'\xfe')
def wrap(t,w=20): return textwrap.wrap(t,w)
def caps(t):
    L=wrap(t);L+=['']*(len(L)&1);o=bytearray()
    for s in L:o+=s.encode()+b'\0'
    return bytes(o+b'\xfe')
def quote(t): return page(*[(C,14+i,s) for i,s in enumerate(wrap(t))])
def two(*r): return [q for i,(a,b) in enumerate(r) for q in((0,2+i,a),(9,2+i,b))]
def strs(*g):
    o=[(C,0,'STRINGS')];y=2
    for n,*s in g:
        o.append((0,y,n));y+=1
        for q in s:o.append((1 if len(q)<20 else 0,y,q));y+=1
        y+=1
    return page(*o,(C,17,'PUSH 1'))
PAGES=dict(
 HOW=page((C,0,'HOW TO FIGHT'),*two(('BACK','GUARD'),('DN-BACK','LOW GUARD'),('TAP U/D','SIDESTEP'),('  HOLD','CIRCLE'),('HOLD UP','JUMP'),('TAP X2','DASH'),('1','JAB'),('FWD 1','HEAVY'),('DOWN 1','LAUNCHER'),('2','HIGH KICK'),('FWD 2','THRUST'),('DOWN 2','SWEEP')),(C,17,'PUSH 1 FOR MORE')),
 HOW2=page((C,0,'MORE MOVES'),*two(('BACK 2','GUARD BREAK'),('1 AND 2','SIGNATURE'),('FWD BOTH','THROW'),('JUMP 1','DIVE KICK')),(0,8,'HELD?'),(9,8,'PRESS 1'),(0,9,'LANDING?'),(9,9,'PRESS 1'),(0,12,'START'),(9,12,'PAUSE'),(C,17,'PUSH 1 FOR STRINGS')),
 STR=strs(('BRAM','1.1.1 HAMMER GATE','1.2.1 HEAVE HO','F2.1 TOW LINE'),('NAIRA','1.2.2 TWO PEAKS','1.1.2 THIN ICE','D2.2 AVALANCHE'),('OKORO','1.1.1.1 FOUR BEADS','1.1.2 GROUND WIRE','1.2 SPARK GAP')),
 STR2=strs(('SUNE','1.1.2.2 POLAR NIGHT','F2.1.2 LONG SHADOW','1.2 LOW LAMP'),('PIPER','1.1.2.1 FULL LAP','1.2.1 PACK SPLIT','D2.1 KNEE PAD'),('TOCK','1.1.2 QUARTER PAST','1.2.1.1 HALF PAST','D1.1 ALARM')),
 CREDITS=page((C,1,'KNUCKLE MERIDIAN'),(C,4,'ALL ART RENDERED'),(C,5,'FROM 3D POLYGONS'),(C,8,'NINE ORIGINAL TUNES'),(C,11,'ANNOUNCER'),(C,12,'A VERY SMALL ROBOT'),(C,15,'THANK YOU'),(C,17,'PUSH 1')),
 INTRO0=caps('ONE LINE RUNS POLE TO POLE. SIX PLACES STAND ON IT. AT DUSK LOCK A KEEPER SHUTS HIS GATE.'),
 INTRO1=caps('IN DRY DOCK NINE A WELDER PUTS OUT HIS TORCH. THEY HEARD A CLOCK STRIKING THIRTEEN.'),
 INTRO2=caps('IT WAITS AT THE LONG HOUR. WALK THE LINE. STOP THE CLOCK.'),
 END0=caps('BRAM TOOK THE PRIZE HOME AND BOUGHT NEW GATES. THE TOWN HAS NOT FLOODED SINCE. HE STILL CHECKS.'),
 END1=caps('NAIRA PLANTED HER FLAG AT BOTH ENDS OF THE LINE. THE ICE IS LISTENING NOW. SO IS EVERYBODY ELSE.'),
 END2=caps('OKORO WELDED THE TROPHY INTO THE HULL OF A SHIP. IT HAS HIS NAME ON IT. IT FLOATS JUST FINE.'),
 END3=caps('SUNE LIT EVERY LAMP FROM POLE TO POLE IN ONE NIGHT. AND THEN, AT LAST, SUNE SLEPT UNTIL SPRING.'),
 END4=caps('PIPER SKATED THE WHOLE LINE IN NINETY DAYS. SHE SAYS THE OCEAN PART WAS A LONG STORY.'),
 END5=caps('TOCK STRUCK MIDNIGHT ONCE MORE, AND THEN STOPPED. NOBODY COULD SAY WHY. IT LOOKED LIKE A SMILE.'),
 Q0=quote('THE GATE STAYS SHUT. GO HOME AND DRY OFF.'),Q1=quote('YOU LOOKED DOWN. NEVER LOOK DOWN.'),Q2=quote('GOOD STEEL BENDS ONCE. YOU BENT TWICE.'),
 Q3=quote('IT IS DARK HALF THE YEAR. I LEARNED TO AIM IN IT.'),Q4=quote('NO BRAKES. NO BRUISES. WELL... NOT ON ME.'),Q5=quote('TWELVE BLOWS. YOU LASTED FOUR.'))
