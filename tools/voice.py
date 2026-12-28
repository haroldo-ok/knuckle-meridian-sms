"""Synthesised announcer (espeak-ng) -> two-channel PSG volume samples at 7867 Hz (one per two scanlines)"""
import numpy as np,ctypes,os
RATE=15734/2
def say(text,speed=150,pitch=28,voice=b'en-us'):
    import espeakng_loader as E
    L=ctypes.CDLL(E.get_library_path());buf=[]
    CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
    def cb(w,n,e):
        if w and n>0: buf.append(np.ctypeslib.as_array(w,(n,)).copy())
        return 0
    f=CB(cb);sr=L.espeak_Initialize(2,0,os.fsencode(os.path.dirname(E.get_data_path()) if os.path.basename(E.get_data_path())!='espeak-ng-data' else E.get_data_path()),0)
    L.espeak_SetSynthCallback(f);L.espeak_SetVoiceByName(voice);L.espeak_SetParameter(1,speed,0);L.espeak_SetParameter(3,pitch,0);L.espeak_SetParameter(2,140,0);L.espeak_SetParameter(4,70,0)
    t=text.encode();L.espeak_Synth(t,len(t)+1,ctypes.c_uint(0),ctypes.c_int(1),ctypes.c_uint(0),ctypes.c_uint(1),None,None);L.espeak_Synchronize()
    return np.concatenate(buf).astype(float)/32768,sr
VT=np.array([1,.794,.631,.501,.398,.316,.251,.2,.158,.126,.1,.079,.063,.05,.04,0])
def encode(x,sr):
    k=np.where(np.abs(x)>.015)[0];x=x[max(k[0]-50,0):k[-1]+200]
    # band-limit, brighten, resample
    n=len(x);X=np.fft.rfft(x);fr=np.fft.rfftfreq(n,1/sr);X*=(1/(1+(fr/3700)**12))*(1+np.clip(fr-700,0,2500)/1100)*(fr>120);x=np.fft.irfft(X,n)
    x=np.interp(np.arange(0,n/sr,1/RATE),np.arange(n)/sr,x)
    env=np.sqrt(np.convolve(x*x,np.ones(200)/200,'same'))+.02*np.abs(x).max();x=x/env**.55;x/=np.abs(x).max()
    fade=np.minimum(1,np.minimum(np.arange(len(x))/60,np.arange(len(x))[::-1]/300));y=(x*.98+1)*fade    # 0..2, rests at zero volume
    lv=(VT[:,None]+VT[None]).ravel();o=[];e=0
    for v in y: q=int(np.argmin(np.abs(lv-(v+e*.6))));e=np.clip(v+e*.6-lv[q],-.1,.1);o.append(q)
    return bytes(o)
V={}
for k,t,s,p in(('FIGHT','Fight!',130,22),('KO','K. O!',175,18)):
    try: V[k]=encode(*say(t,s,p))
    except Exception as ex: raise
if __name__=='__main__':
    import wave
    for k,v in V.items():
        a=np.frombuffer(v,np.uint8);y=VT[a>>4]+VT[a&15]-1;w=wave.open(f'/tmp/{k}.wav','wb');w.setparams((1,2,int(RATE),0,'NONE',''));w.writeframes((y*14000).astype('<i2').tobytes());w.close();print(k,len(v),'bytes %.2fs'%(len(v)/RATE))
