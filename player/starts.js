// every scenery cell and tile right at the start of each round
require('./lib.js').boot().then(K=>{const{g,w,r,ram}=K,V=new Uint8Array(K.e.memory.buffer,K.e.vrp(),16384);K.start(0,0);let prev=0,rounds=0,bad=0,f=0;const seen=new Set();
while(rounds<10&&f++<40000){K.step();const s=g('game_state');if(s==3&&prev!=3){K.run(2);rounds++;seen.add(g('stage_no'));const c=w('camcol'),bk=g('stbank');
 for(let q=1;q<=32;q++){const j=c+q,o=bk*16384+(j%240)*56;for(let y=0;y<14;y++){const x=r[o+y*4]|r[o+y*4+1]<<8,t=((r[o+y*4+2]|r[o+y*4+3]<<8)&511)*32+(bk+1)*16384,a=0x3800+(y+2)*64+(j&31)*2,d=(x&511)*32;let ok=(V[a]|V[a+1]<<8)==x;for(let k=0;k<32;k++)ok=ok&&V[d+k]==r[t+k];if(!ok)bad++}}}
 if(s==4&&g('timer')<59)K.setF(1,'hp',0);if(s==6)K.run(3,16);prev=s}
console.log('round starts',rounds,'arenas',[...seen].join(),'bad cells',bad)})
