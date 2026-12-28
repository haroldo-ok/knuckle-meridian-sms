const fs=require('fs');const sym={};for(const m of fs.readFileSync('build/game.noi','utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
WebAssembly.instantiate(fs.readFileSync('player/sms.wasm'),{}).then(({instance:{exports:e}})=>{const r=fs.readFileSync('build/KnuckleMeridian.sms');new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=()=>new Uint8Array(e.memory.buffer,e.ramp(),8192),rb=n=>ram()[sym[n]&8191],rw=n=>rb(n)|ram()[(sym[n]+1)&8191]<<8;
const run=(n,p=0)=>{for(let i=0;i<n;i++)e.frame(p,0)};let k=0;
const shot=()=>{const p=new Uint8Array(e.memory.buffer,e.pxp(),196608),o=Buffer.alloc(147456);for(let i=0;i<49152;i++)for(let j=0;j<3;j++)o[i*3+j]=p[i*4+j];const f='shots/m'+String(k++).padStart(2,'0')+'.ppm';fs.writeFileSync(f,Buffer.concat([Buffer.from('P6 256 192 255\n'),o]));
 const F=i=>{const q=(sym.f&8191)+i*53,a=ram();return [a[q+20],a[q+12],a[q+13],a[q+19]]};console.log(f,'gs',rb('game_state'),'axis',rb('axis_'),'ang',rb('ang'),'b',rw('bscroll')>>3,'cc',rw('camcol'),'near',rb('near_px'),F(0),F(1))};
run(150);run(3,16);run(20);run(3,16);run(60);run(3,4);run(10);run(3,16);
while(rb('game_state')!=3)run(1);run(4);shot();run(16);shot();run(20);shot();while(rb('game_state')!=4)run(1);shot();run(4,2);run(2);for(let i=0;i<9;i++){run(9,2);shot()}run(20);shot();run(30);shot()})
