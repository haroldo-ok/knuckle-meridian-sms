from PIL import Image
import sys
N='BRAM NAIRA OKORO SUNE PIPER TOCK'.split()
fr=[int(x) for x in sys.argv[1].split(',')]
s=Image.new('RGB',(6*80*3,len(fr)*92*3))
for i,n in enumerate(N):
    a=Image.open(f'/home/claude/km/shots/sheet_{n}.png')
    for j,f in enumerate(fr):
        x,y=f%12*128,f//12*120
        s.paste(a.crop((x+28,y+22,x+108,y+114)).resize((240,276),0),(i*240,j*276))
s.save('/home/claude/km/shots/z.png')
