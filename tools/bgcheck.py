"""compare emulator screenshots with the panorama they should show"""
import numpy as np,subprocess,re,sys
from PIL import Image
sys.path.insert(0,'tools')
from quant import SMS
z=np.load('build/qa_HALL.npz');T=z['PT'];m=z['pid'];g=z['pfl'];pal=z['pal']
P=np.zeros((112,1920),int)
for r in range(14):
    for c in range(240):
        t=T[m[r,c]];t=t[:,::-1] if g[r,c]&1 else t;t=t[::-1] if g[r,c]&2 else t;P[r*8:r*8+8,c*8:c*8+8]=t
P=SMS[pal][P]
s=open('build/g1.txt').read().split('waituntil game_state == 3 900 w1')[0]+'waituntil game_state == 3 900 w1\n'
for i in range(40): s+=f'run {3+i%4}\nscreenshot shots/h{i:02d}.ppm\nprint bscroll\nprint cam_go w1\n'
open('build/h.txt','w').write(s)
o=subprocess.run('smstest build/KnuckleMeridian.sms build/h.txt',shell=True,capture_output=True,text=True).stdout
b=[int(x) for x in re.findall(r'bscroll = (\d+)',o)]
for i,B in enumerate(b):
    a=np.array(Image.open(f'shots/h{i:02d}.ppm').convert('RGB')).astype(int)[16:72]
    best=min(range(-20,21),key=lambda d:np.abs(a[:,8:]-P[:56,(B+d+np.arange(8,256))%1920]).sum());e=np.abs(a-P[:56,(B+best+np.arange(256))%1920]).sum((0,2));bad=np.where(e[8:]>0)[0]+8
    print(i,B%8,B//8%240,'off',best,'bad',(bad.min(),bad.max(),len(bad)) if len(bad) else '-')
