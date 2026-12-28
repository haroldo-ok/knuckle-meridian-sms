#!/bin/bash
# builds the ROM: needs SDCC 4.2+ and devkitSMS (SMSlib, PSGlib, crt0, ihx2sms)
set -e
cd "$(dirname "$0")"; DK=${DEVKIT:-$HOME/.devkitsms}; export PATH=$DK/bin:$PATH
mkdir -p build
O="-mz80 -DTARGET_GG -I$DK/include --peep-file $DK/include/peep-rules.txt --opt-code-speed --max-allocs-per-node ${ALLOCS:-20000}"
sdcc -c $O gen/assets.c -o build/assets.rel; sdcc -c $O src/main.c -o build/main.rel
sdcc -o build/game.ihx -mz80 --no-std-crt0 --data-loc 0xC000 $DK/lib/crt0_sms.rel build/main.rel build/assets.rel $DK/lib/SMSlib_GG.lib $DK/lib/PSGlib.lib
ihx2sms build/game.ihx build/code.sms
python3 - <<'P'
import re
c=open('build/code.sms','rb').read();assert len(c)==32768,len(c)
m=open('build/game.map').read()
def s(n): return int(re.search(r'([0-9A-F]{8})\s+'+n+r'\b',m).group(1),16)
end=max(int(a,16) for a in re.findall(r'^\s+0000([0-7][0-9A-F]{3})\s+_(?!_SMS)',m,re.M));print('last fixed symbol %04X'%end)
print('RAM end',re.findall(r'_(?:DATA|INITIALIZED)\s+([0-9A-F]{8})\s+([0-9A-F]{8})',m))
c=bytearray(c);v=s('_SMS_isr');assert c[0x38]==0xC3 and c[0x39]|c[0x3A]<<8==v,c[0x38:0x3b].hex()
f=s('_fast_isr');c[0x39]=f&255;c[0x3A]=f>>8
c[0x7FFF]=0x70|c[0x7FFF]&15   # region: Game Gear international
k=(sum(c[:0x7FF0]))&0xFFFF;c[0x7FFA]=k&255;c[0x7FFB]=k>>8;c=bytes(c)
r=c+open('build/banks.bin','rb').read();n=1
while n<len(r): n*=2
r=r.ljust(n,b'\xff');open('build/KnuckleMeridian.gg','wb').write(r);print('ROM',n//1024,'KB')
P
