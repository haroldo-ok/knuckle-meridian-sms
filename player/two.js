const fs=require('fs');const sym={};for(const m of fs.readFileSync('build/game.noi','utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
WebAssembly.instantiate(fs.readFileSync('player/sms.wasm'),{}).then(({instance:{exports:e}})=>{const r=fs.readFileSync('build/KnuckleMeridian.sms');new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=()=>new Uint8Array(e.memory.buffer,e.ramp(),8192),rb=n=>ram()[sym[n]&8191];const run=(n,p=0,q=0)=>{for(let i=0;i<n;i++)e.frame(p,q)};
const until=(g,m)=>{let i=0;while(rb('game_state')!=g&&i++<m)run(1);return i<m?'ok '+i:'TIMEOUT'};
run(150);run(3,16);run(20);run(3,2);run(10);run(3,16);run(60);run(3,16,16);console.log('versus fight',until(4,1500));
let s=7;const R=()=>(s=(s*1103515245+12345)&0x7fffffff)>>16;let f=0,ax=new Set();while(rb('game_state')!=6&&f<30000){run(4+R()%12,R()&63,R()&63);f+=10;ax.add(rb('ang')>>4)}
console.log('versus result screen',rb('game_state')==6,'camera sectors visited of 16:',ax.size);
run(120);run(3,16);console.log('back to title',until(0,600));run(60);run(3,16);run(20);run(3,16);run(60);run(3,16);console.log('arcade fight',until(4,1500),'idle player loses',until(7,20000));run(60);run(3,16);console.log('continue',until(4,1500));e.nmi();run(40);e.nmi();run(60);console.log('after pause',rb('game_state'))})
