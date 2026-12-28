cd /home/claude/km; cp src/main.c /tmp/main.bak; sed -i 's/^static \(void\|u8\|s8\)/\1/' src/main.c; ALLOCS=6000 ./build.sh 2>&1 | grep -iE "error|undefined"; cp /tmp/main.bak src/main.c
smstest build/KnuckleMeridian.sms build/p4.txt | egrep "print|pace"
python3 - <<'P'
import re,bisect
s=sorted((int(a,16),n) for n,a in re.findall(r'DEF (\S+) 0x([0-9A-Fa-f]+)',open('build/game.noi').read()) if int(a,16)<0x8000 and not n.startswith(('l_','s_','.')))
A=[a for a,_ in s];d={}
for l in open('build/prof.out'):
    p=l.split()
    if len(p)==2:
        a,c=int(p[0],16),int(p[1]);i=bisect.bisect_right(A,a)-1;d[s[i][1]]=d.get(s[i][1],0)+c
T=sum(d.values())
for n,c in sorted(d.items(),key=lambda x:-x[1])[:24]: print(f'{n:26s}{c/T*100:6.1f}%  {c/3000:8.0f} cyc/frame')
P
