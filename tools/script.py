"""All long text, packed into a ROM bank. Page = [x][y][text][0]... [0xFE]; x=0xFF centres the line."""
def page(*l):
    o=bytearray()
    for x,y,s in l: assert len(s)<=30 and (x==255 or x+len(s)<=32),s; o+=bytes([x,y])+s.encode()+b'\0'
    return bytes(o+b'\xfe')
C=255
def caps(*p):
    """captions for the letterbox rows: pairs of centred lines"""
    o=bytearray()
    for a,b in p: assert len(a)<=30 and len(b)<=30,(a,b);o+=a.encode()+b'\0'+b.encode()+b'\0'
    return bytes(o+b'\xfe')
def two(*r): return [q for i,(a,b) in enumerate(r) if a for q in((2,3+i,a),(17,3+i,b))]
PAGES=dict(
 HOW=page((C,1,'HOW TO FIGHT'),*two(('BACK','GUARD'),('DOWN-BACK','LOW GUARD'),('TAP UP/DOWN','SIDESTEP'),('  THEN HOLD','CIRCLE'),('TAP DIR X2','DASH'),('1','JAB'),('FORWARD 1','HEAVY'),('DOWN 1','LAUNCHER'),('2','HIGH KICK'),('FORWARD 2','THRUST'),('DOWN 2','SWEEP'),('JUMP 1 OR 2','DIVE KICK'),('BACK 2','GUARD BREAK'),('1 AND 2','SIGNATURE'),('FORWARD 1+2','THROW'),('  HELD? 1','ESCAPE THROW'),('LANDING? 1','QUICK RECOVERY')),(C,22,'PUSH 1 FOR STRINGS')),
 STR=page((C,1,'FIGHTING STRINGS'),
  (1,3,'BRAM'),(8,3,'1.1.1    HAMMER THE GATE'),(8,4,'1.2.1    HAUL AND HEAVE'),(8,5,'F2.1     TOW LINE'),
  (1,6,'NAIRA'),(8,6,'1.2.2    TWO PEAKS'),(8,7,'1.1.2    THIN ICE'),(8,8,'D2.2     AVALANCHE'),
  (1,9,'OKORO'),(8,9,'1.1.1.1  FOUR BEADS'),(8,10,'1.1.2    GROUND WIRE'),(8,11,'1.2      SPARK GAP'),
  (1,12,'SUNE'),(8,12,'1.1.2.2  POLAR NIGHT'),(8,13,'F2.1.2   LONG SHADOW'),(8,14,'1.2      LOW LAMP'),
  (1,15,'PIPER'),(8,15,'1.1.2.1  FULL LAP'),(8,16,'1.2.1    PACK SPLIT'),(8,17,'D2.1     KNEE PAD'),
  (1,18,'TOCK'),(8,18,'1.1.2    QUARTER PAST'),(8,19,'1.2.1.1  HALF PAST'),(8,20,'D1.1     ALARM'),(C,22,'PUSH 1')),
 CREDITS=page((C,3,'KNUCKLE MERIDIAN'),(C,6,'FIGHTERS AND ARENAS'),(C,7,'PRERENDERED FROM 3D POLYGONS'),(C,10,'MUSIC'),(C,11,'NINE ORIGINAL TUNES'),(C,13,'ANNOUNCER'),(C,14,'A VERY SMALL ROBOT'),(C,17,'THANK YOU FOR PLAYING'),(C,21,'PUSH 1')),
 INTRO0=caps(('ONE LINE RUNS POLE TO POLE.','SIX PLACES STAND ON IT.'),('AT DUSK LOCK A KEEPER','SHUTS HIS GATE AND LEAVES.')),
 INTRO1=caps(('IN DRY DOCK NINE A WELDER','PUTS DOWN HER TORCH.' if 0 else 'PUTS OUT HIS TORCH.'),('EACH HEARD THE SAME THING.','A CLOCK, STRIKING THIRTEEN.')),
 INTRO2=caps(('IT WAITS AT THE LONG HOUR','FOR ANYONE STILL STANDING.'),('WALK THE LINE.','STOP THE CLOCK.')),
 END0=caps(('BRAM TOOK THE PRIZE HOME','AND BOUGHT NEW GATES.'),('THE TOWN HAS NOT FLOODED','SINCE. HE STILL CHECKS.')),
 END1=caps(('NAIRA PLANTED HER FLAG','AT BOTH ENDS OF THE LINE.'),('THE ICE IS LISTENING NOW.','SO IS EVERYBODY ELSE.')),
 END2=caps(('OKORO WELDED THE TROPHY','INTO THE HULL OF A SHIP.'),('IT HAS HIS NAME ON IT.','IT FLOATS JUST FINE.')),
 END3=caps(('SUNE LIT EVERY LAMP FROM','POLE TO POLE IN ONE NIGHT.'),('AND THEN, AT LAST, SUNE','SLEPT UNTIL SPRING.')),
 END4=caps(('PIPER SKATED THE WHOLE','LINE IN NINETY DAYS.'),('SHE SAYS THE OCEAN PART','WAS A LONG STORY.')),
 END5=caps(('TOCK STRUCK MIDNIGHT ONCE','MORE, AND THEN STOPPED.'),('NOBODY COULD SAY WHY.','IT LOOKED LIKE A SMILE.')),
 Q0=page((C,19,'THE GATE STAYS SHUT.'),(C,20,'GO HOME AND DRY OFF.')),Q1=page((C,19,'YOU LOOKED DOWN.'),(C,20,'NEVER LOOK DOWN.')),
 Q2=page((C,19,'GOOD STEEL BENDS ONCE.'),(C,20,'YOU BENT TWICE.')),Q3=page((C,19,'IT IS DARK HALF THE YEAR.'),(C,20,'I LEARNED TO AIM IN IT.')),
 Q4=page((C,19,'NO BRAKES. NO BRUISES.'),(C,20,'WELL... NOT ON ME.')),Q5=page((C,19,'TWELVE BLOWS.'),(C,20,'YOU LASTED FOUR.')))
