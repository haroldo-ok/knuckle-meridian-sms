const fs=require('fs');const sym={};for(const m of fs.readFileSync('build/game.noi','utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
WebAssembly.instantiate(fs.readFileSync('player/sms.wasm'),{}).then(({instance:{exports:e}})=>{const r=fs.readFileSync('build/KnuckleMeridian.sms');new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=()=>new Uint8Array(e.memory.buffer,e.ramp(),8192),rb=n=>ram()[sym[n]&8191],rw=n=>rb(n)|ram()[(sym[n]+1)&8191]<<8,V=()=>new Uint8Array(e.memory.buffer,e.vrp(),16384);
const run=(n,p=0)=>{for(let i=0;i<n;i++)e.frame(p,0)};
run(150);run(3,16);run(20);run(3,16);run(60);run(3,4);run(10);run(3,16);while(rb('game_state')!=3)run(1);
const stage=rb('stage_no'),bk=rb('stbank');let bad=0,tb=0,N=900;
for(let i=0;i<N;i++){run(1,(i>80&&i%50<44)?2:0);const c=rw('camcol'),v=V();let miss=[];
 for(let q=3;q<=30;q++){const j=c+q,o=bk*16384+(j%240)*56;for(let y=0;y<14;y++){const w=r[o+y*4]|r[o+y*4+1]<<8,s=r[o+y*4+2]|r[o+y*4+3]<<8,a=0x3800+(y+2)*64+(j&31)*2;if((v[a]|v[a+1]<<8)!=w){miss.push(q);break}
  const t=(s&511)*32+(bk+1)*16384,d=(w&511)*32;let k=0;for(;k<32&&r[t+k]==v[d+k];k++);if(k<32){tb++;break}}}
 if(miss.length&&rb('ban_n')==0||miss.length>12){bad++;if(bad<14)console.log(i,'cc',c,'b',rw('bscroll'),'go',rb('cam_go'),'cbn',rb('cbn'),'miss',miss.join())}}
console.log('frames with wrong columns',bad,'cells with wrong tiles',tb,'of',N)})
