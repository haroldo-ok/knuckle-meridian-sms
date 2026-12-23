import sys,glob
from PIL import Image
fs=sys.argv[2:];c=4;r=-(-len(fs)//c);s=Image.new('RGB',(c*512,r*384))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((508,381),0),(i%c*512,i//c*384))
s.save(sys.argv[1])
