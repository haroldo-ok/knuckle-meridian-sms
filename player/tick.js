const fs=require('fs');const [rom,noi]=process.argv.slice(2);const sym={};for(const m of fs.readFileSync(noi,'utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
WebAssembly.instantiate(fs.readFileSync('player/sms.wasm'),{}).then(({instance:{exports:e}})=>{const r=fs.readFileSync(rom);new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=new Uint8Array(e.memory.buffer,e.ramp(),8192),g=n=>ram[sym[n]&8191],w=n=>g(n)|ram[(sym[n]+1)&8191]<<8;
// follow the song: count frames in which the PSGlib song pointer or wait counter moved
const ptr=sym.PSGMusicPointer!==undefined?'PSGMusicPointer':null,sk=sym.PSGMusicSkipFrames!==undefined?'PSGMusicSkipFrames':null;
const st={};let pt=sym.aud_ticks?w('aud_ticks'):0,pp=-1,ps=-1,s=5;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%n};
const name={0:'title',1:'select',2:'versus card',3:'round intro',4:'fighting',5:'KO',6:'win screen',7:'continue',9:'loading'};let pf=g('fcount');
const step=p=>{e.frame(p,0);const k=name[g('game_state')]||'other',o=st[k]=st[k]||{frames:0,ticks:0,moved:0,late:0,not1:0};o.frames++;
 if(sym.aud_ticks){const t=w('aud_ticks');const d=(t-pt)&65535;o.ticks+=d;if(d!=1)o.not1++;pt=t}
 if(ptr){const a=w(ptr),b=g(sk);if(a!=pp||b!=ps)o.moved++;pp=a;ps=b}
 const f=g('fcount');if(f==pf)o.late++;pf=f};
const run=(n,p=0)=>{for(let i=0;i<n;i++)step(p)};
run(150);run(3,16);run(20);run(3,16);run(60);run(3,16);
let held=0,n=0;for(let i=0;i<9000;i++){if(n--<=0){held=[0,8,1,2,2,17,18,16,32,34,40,48][R(12)];n=3+R(26)}step(held)}
console.log(rom);console.table(st)})
