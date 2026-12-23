cp src/main.c /tmp/keep.c
python3 - <<'E'
p='/home/claude/km/src/main.c';t=open(p).read()
t=t.replace("volatile u8 vcount_;","volatile u8 vcount_;u8 T0,T1,T2,T3,T4,TC;",1)
t=t.replace(" vram_busy=0;\n if(!mute)audio();\n pads();"," vram_busy=0;T1=SMS_getVCount();TC=c;\n if(!mute)audio();\n pads();T2=SMS_getVCount();")
t=t.replace("static void tick(u8 live){vsync();world(live);hud_tick();build();}","static void tick(u8 live){vsync();world(live);T3=SMS_getVCount();hud_tick();build();T4=SMS_getVCount();}")
t=t.replace(" fcount++;\n"," fcount++;T0=SMS_getVCount();\n",1)
open(p,'w').write(t)
E
ALLOCS=${ALLOCS:-1000} ./build.sh 2>&1 | grep -iE "error|bytes"
smstest build/KnuckleMeridian.sms build/tm.txt | python3 -c "
import re,sys
v=re.findall(r'(T[0-4C]) = (\d+)',sys.stdin.read());r=[v[i:i+6] for i in range(0,len(v),6)]
for q in r[::1][:80]: print(' '.join(x[1].rjust(3) for x in q),end=' | ')
"; cp /tmp/keep.c src/main.c
