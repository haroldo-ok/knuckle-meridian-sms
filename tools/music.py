"""Original score + SFX -> PSGlib .psg streams"""
import math
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def per(m): # midi->period
    return max(1,min(1023,round(3579545/(32*440*2**((m-69)/12)))))
def note(s):
    if s in('.','-'):return s
    return 12*(int(s[-1])+1)+N[s[:-1]]
class Song:
    """ch: 3 tone tracks of (note string list per 16th), drums string"""
    def __init__(s,tick): s.tick=tick;s.fr=[]
def build(tick,tracks,drums,loop=True,vol=(3,5,4),env=(1,1,0),duty=None):
    L=max(len(t) for t in tracks);out=[];last=[None]*8
    if loop: out.append(0x01)
    st=[None]*3;age=[0]*3;dr=None;da=0;pend=0
    def flush():
        nonlocal pend
        while pend>0: k=min(pend,8);out.append(0x38+k-1);pend-=k
    for i in range(L*tick):
        k=i//tick
        if i%tick==0:
            for c,t in enumerate(tracks):
                n=t[k%len(t)]
                if n=='.':st[c]=None
                elif n!='-':st[c]=note(n);age[c]=0
            d=drums[k%len(drums)]
            if d!='-':dr=d;da=0
        W=[]
        for c in range(3):
            if st[c] is None: a=15;p=last[c]
            else:
                p=per(st[c]);
                if c==0 and age[c]>10: p+=[0,1,2,1,0,-1,-2,-1][(age[c]//2)%8]//1 if p>60 else 0
                a=min(15,vol[c]+(age[c]*env[c])//6+(0 if age[c]>0 else 0));a=min(a,vol[c]+7)
            if p is not None and p!=last[c]: W+= [0x80|c<<5|p&15,0x40|(p>>4)&63];last[c]=p
            if a!=last[4+c]: W.append(0x90|c<<5|a);last[4+c]=a
            age[c]+=1
        a=15
        if dr=='k': a=[2,3,6,10,15][min(da,4)];m=0xE6
        elif dr=='s': a=[1,2,4,6,8,10,12,15][min(da,7)];m=0xE5
        elif dr=='h': a=[6,10,15][min(da,2)];m=0xE4
        else: m=None
        if m and m!=last[3]: W.append(m);last[3]=m
        if a!=last[7]: W.append(0xF0|a);last[7]=a
        da+=1
        if W: flush();out+=W
        pend+=1
    flush();out.append(0);return bytes(out)
def T(s): return s.split()
def arp(ch,pat,n): # chord list -> 16ths
    o=[]
    for c in ch: o+= [c[p] if p!='.' else '-' for p in pat]*n
    return o
def bass(roots,pat):
    o=[]
    for r in roots:
        n=r[:-1];q=int(r[-1])
        for c in pat: o.append(r if c=='1' else f'{n}{q+1}' if c=='8' else c)
    return o
ch=lambda *a:a
S={}
# title: slow heroic in E minor
S['title']=build(7,[T('E5 - - - B4 - - - G5 - F#5 - E5 - D5 -  C5 - - - E5 - - - D5 - - - B4 - - -  A4 - - - C5 - E5 - G5 - - - F#5 - E5 -  D#5 - - - F#5 - - - B5 - - - - - - -'),
  arp([ch('E4','G4','B4'),ch('C4','E4','G4'),ch('A3','C4','E4'),ch('B3','D#4','F#4')],[0,1,2,1]*4,1),bass(['E2','C2','A2','B2'],'1--11-8-1--11-8-')],'k--h s--h k-kh s-hh'.replace(' ',''))
S['menu']=build(6,[T('A4 - . C5 - . E5 - D5 - C5 - A4 - . . G4 - . B4 - . D5 - C5 - B4 - G4 - . . F4 - . A4 - . C5 - E5 - D5 - C5 - . . E5 - - - D5 - - - B4 - - - G#4 - - -'),
  arp([ch('A3','C4','E4'),ch('G3','B3','D4'),ch('F3','A3','C4'),ch('E3','G#3','B3')],[2,'.',1,'.',0,'.',1,'.']*2,1),bass(['A2','G2','F2','E2'],'1-.11-.81-.11-8-')],'k-h-s-h-k-hks-hh')
# fight 1: driving D minor
S['fight1']=build(5,[T('D5 - - F5 - - E5 - D5 - C5 - A4 - C5 -  D5 - - F5 - - A5 - G5 - F5 - E5 - C5 -  A#4 - - D5 - - F5 - E5 - D5 - C5 - A#4 -  A4 - - C#5 - - E5 - G5 - E5 - C#5 - A4 -'
   ' D5 D5 - A5 - - G5 F5 E5 - F5 - D5 - . .  C5 C5 - G5 - - F5 E5 D5 - E5 - C5 - . .  A#4 A#4 - F5 - - E5 D5 C5 - D5 - A#4 - . .  A4 - C#5 - E5 - G5 - A5 - - - - - . .'),
  arp([ch('D4','F4','A4'),ch('D4','F4','A4'),ch('A#3','D4','F4'),ch('A3','C#4','E4'),ch('D4','F4','A4'),ch('C4','E4','G4'),ch('A#3','D4','F4'),ch('A3','C#4','E4')],[0,2,1,2]*4,1),
  bass(['D2','D2','A#2','A2','D2','C2','A#2','A2'],'11811181118111881'[:16])],'k-h-s-h-k-k-s-hh')
# fight 2: syncopated G minor / Bb
S['fight2']=build(6,[T('G4 - A#4 - D5 - . D5 - C5 - A#4 C5 - . .  D#5 - D5 - C5 - . A#4 - C5 - D5 G4 - . .  F5 - D#5 - D5 - . C5 - D5 - D#5 D5 - . .  C5 - - A4 - - F#4 - - A4 - C5 D5 - - -'),
  arp([ch('G3','A#3','D4'),ch('D#4','G4','A#4'),ch('A#3','D4','F4'),ch('D4','F#4','A4')],[0,'.',2,1,'.',2,1,'.']*2,1),bass(['G2','D#2','A#2','D2'],'1--1--8-1-1--18-')],'k--hs-hkk-khs-hh')
# fight 3: bright E dorian, quick
S['fight3']=build(5,[T('E5 - G5 - A5 - B5 - - - A5 - G5 - E5 -  F#5 - - - A5 - - - F#5 - D5 - . . . .  G5 - A5 - B5 - D6 - - - B5 - A5 - G5 -  A5 - - - F#5 - - - E5 - - - . . . .'),
  arp([ch('E4','G4','B4'),ch('D4','F#4','A4'),ch('G4','B4','D5'),ch('A3','C#4','E4')],[0,1,2,0,1,2,0,1]*2,1),bass(['E2','D2','G2','A2'],'1-81-81-1-81-88-')],'k-hhs-h-k-khs-hs')
# boss: ticking clock ostinato in C minor with diminished turns
S['boss']=build(6,[T('C5 - . . D#5 - . . D5 - . . B4 - . .  C5 - . . G5 - F#5 - F5 - D#5 - D5 - B4 -  G#4 - . . C5 - . . D#5 - . . F#5 - . .  G5 - - - - - F5 - D#5 - D5 - B4 - G4 -'),
  arp([ch('C4','G4','D#4'),ch('C4','G4','D#4'),ch('G#3','D#4','C4'),ch('G3','F4','B3')],[0,1,0,1,2,1,2,1]*2,1),bass(['C2','C2','G#2','G2'],'1-1-8-1-1-1-8-81')],'h-h-s-h-h-hkskhk')
# fight 4: open fifths and a long line, for the ice (B minor)
S['fight4']=build(6,[T('B4 - - - F#5 - - - E5 - D5 - C#5 - D5 -  E5 - - - . . D5 E5 F#5 - - - . . . .  G5 - F#5 - E5 - D5 - E5 - - - B4 - - -  C#5 - - - E5 - - - F#5 - - - A#4 - - -'
  ' D5 - B4 D5 F#5 - - - A5 - G5 F#5 E5 - - -  G5 - E5 G5 B5 - - - A5 - F#5 - D5 - - -  E5 - G5 - F#5 - E5 - D5 - C#5 - B4 - . .  C#5 - D5 - E5 - F#5 - A#5 - - - - - . .'),
  arp([ch('B3','F#4','D4'),ch('A3','E4','C#4'),ch('G3','D4','B3'),ch('F#3','C#4','A#3'),ch('B3','F#4','D4'),ch('G3','D4','B3'),ch('E4','G4','B4'),ch('F#3','C#4','E4')],[0,1,2,1,'.',1,2,1]*2,1),
  bass(['B2','A2','G2','F#2','B2','G2','E2','F#2'],'1---1-8-1--11-8-')],'k---s-h-k-khs-h-')
# fight 5: swaggering shuffle for the dry dock (C blues-ish)
S['fight5']=build(5,[T('C5 - D#5 F5 - F#5 G5 - . . G5 A#5 - G5 F5 -  D#5 - C5 - - . . . D#5 F5 D#5 C5 - A#4 C5 -  F5 - G5 A#5 - G5 F5 - . . D#5 F5 - D#5 C5 -  G5 - - F#5 - - F5 - D#5 - D5 - B4 - G4 -'
  ' C6 - - A#5 - G5 - - F5 - G5 - D#5 - - -  A#5 - - G5 - F5 - - D#5 - F5 - C5 - - -  G#5 - G5 - F5 - D#5 - D5 - D#5 - F5 - - -  G5 - G5 - . G5 - F5 D#5 - D5 - C5 - . .'),
  arp([ch('C4','D#4','G4'),ch('C4','D#4','G4'),ch('F3','G#3','C4'),ch('G3','B3','F4'),ch('C4','D#4','G4'),ch('A#3','D4','F4'),ch('G#3','C4','D#4'),ch('G3','B3','F4')],['.',0,1,'.',2,'.',1,0]*2,1),
  bass(['C2','C2','F2','G2','C2','A#2','G#2','G2'],'1-.18-1.1-.18-81')],'k-hks-h-kkh-s-hs')
# story: slow and wide, for the intro and ending
S['story']=build(8,[T('A4 - - - E5 - - - D5 - C5 - B4 - - -  C5 - - - G5 - - - F5 - E5 - D5 - - -  F5 - - - A5 - - - G5 - F5 - E5 - C5 -  B4 - - - D5 - - - G#4 - - - - - - -'
  ' A4 - B4 - C5 - E5 - A5 - - - G5 - - -  F5 - - - E5 - D5 - E5 - - - - - . .  D5 - E5 - F5 - A5 - C6 - - - B5 - - -  A5 - - - - - - - - - - - . . . .'),
  arp([ch('A3','C4','E4'),ch('C4','E4','G4'),ch('F3','A3','C4'),ch('E3','G#3','B3'),ch('A3','C4','E4'),ch('D4','F4','A4'),ch('F3','A3','C4'),ch('A3','C4','E4')],[0,1,2,1]*4,1),bass(['A2','C2','F2','E2','A2','D2','F2','A2'],'1-------8---1---')],'k-------s---h---')
S['win']=build(6,[T('G4 C5 E5 G5 - E5 G5 - C6 - - - - - - - - -'),T('E4 G4 C5 E5 - C5 E5 - G5 - - - - - - - - -'),T('C3 - - C3 - C3 C3 - C3 - - - - - - - - -')],'k--k-kk-s---------',loop=False)
S['lose']=build(9,[T('E5 D5 C5 B4 A4 - - - - - -'),T('C5 B4 A4 G#4 E4 - - - - - -'),T('A2 - E2 - A2 - - - - - -')],'k---k------',loop=False)
# SFX on tone channel 2 + noise (channels 2,3)
def sfx(fr): # list of (period|None, vol, noise|None, nvol)
    o=[]
    for p,v,n,nv in fr:
        if p is not None:o+= [0xC0|p&15,0x40|(p>>4)&63]
        o.append(0xD0|v)
        if n is not None:o.append(0xE0|n)
        o.append(0xF0|nv);o.append(0x38)
    o+= [0xDF,0xFF,0x38,0];return bytes(o)
X={}
X['swing']=sfx([(None,15,4,9),(None,15,4,6),(None,15,5,7),(None,15,5,10),(None,15,5,13)])
X['hit']=sfx([(300,2,5,0),(500,2,6,1),(700,4,6,3),(900,7,6,6),(1000,10,6,9),(1000,13,6,12)])
X['heavy']=sfx([(200,0,6,0),(400,0,6,0),(600,1,6,0),(750,2,6,2),(850,4,6,3),(950,5,6,5),(1000,7,6,7),(1020,9,6,9),(1020,11,6,11),(1020,13,6,13)])
X['block']=sfx([(110,3,4,3),(130,5,4,6),(110,8,4,9),(130,11,4,13)])
X['ko']=sfx([(80+i*28,min(15,i//3),6,min(15,i//3)) for i in range(32)])
X['move']=sfx([(200,5,None,15),(150,6,None,15)])
X['ok']=sfx([(214,4,None,15)]*3+[(143,4,None,15)]*3+[(107,5,None,15)]*4)
X['bell']=sfx([(p,min(15,2+i//3),None,15) for i in range(30) for p in((170,) if i%2 else (113,))])
X['charge']=sfx([(400-i*22,6,None,15) for i in range(12)])
X['grab']=sfx([(600,4,4,8),(500,3,4,6),(420,4,None,15),(360,6,None,15),(300,8,None,15)])
X['crush']=sfx([(150+i*60,min(15,i),5,min(15,i)) for i in range(14)])
X['tech']=sfx([(260-i*18,5,4,10) for i in range(9)])
if __name__=='__main__':
    for k,v in {**S,**X}.items(): print(k,len(v))
