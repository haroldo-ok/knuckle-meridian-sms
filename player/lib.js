// headless driver: boots the ROM, names RAM symbols, helps scripts press buttons
const fs=require('fs');
const GG=!!process.env.GG;
exports.boot=async(rom=GG?'gg/build/KnuckleMeridian.gg':'build/KnuckleMeridian.sms',noi=GG?'gg/build/game.noi':'build/game.noi')=>{const sym={};for(const m of fs.readFileSync(noi,'utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
const{instance:{exports:e}}=await WebAssembly.instantiate(fs.readFileSync(GG?'player/gg.wasm':'player/sms.wasm'),{});const r=fs.readFileSync(rom);new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=new Uint8Array(e.memory.buffer,e.ramp(),8192),g=n=>ram[sym[n]&8191],w=n=>g(n)|ram[(sym[n]+1)&8191]<<8,SZ=57,O={x:0,z:2,y:4,h:10,sx:12,sy:13,ch:18,face:19,st:20,step:21,tm:22,mv:23,done:24,hp:25,hpd:26,wins:27,inv:28,combo:32,want:38,tech:42,cdmg:44};
const F=(i,k)=>ram[(sym.f&8191)+i*SZ+O[k]],setF=(i,k,v)=>ram[(sym.f&8191)+i*SZ+O[k]]=v;
const K={e,r,sym,ram,g,w,F,setF,frames:0,hook:null};
K.step=(p=0,q=0)=>{const n=e.frame(p,q);K.frames++;if(K.hook)K.hook(n,p,q)};K.run=(n,p=0,q=0)=>{for(let i=0;i<n;i++)K.step(p,q)};
K.tap=(p,q=0,n=3,rest=12)=>{K.run(n,p,q);K.run(rest)};K.until=(gs,m=4000)=>{let i=0;while(g('game_state')!=gs&&i++<m)K.step();return i<m};
// from power-on to the main menu, then menu item, then fighter (relative to Okoro)
K.start=(item=0,mv=0,foe=0)=>{K.run(200);K.tap(16,0,3,60);K.tap(16,0,3,24);for(let i=0;i<item;i++)K.tap(2);K.tap(16,0,3,60);for(let i=0;i<Math.abs(mv);i++)K.tap(mv<0?4:8);K.tap(16);if(item==4){K.run(20);for(let i=0;i<Math.abs(foe);i++)K.tap(foe<0?4:8);K.tap(16)}};
K.pause=()=>{if(GG){K.run(3,64);K.run(3)}else e.nmi()};
K.shot=f=>{if(GG){const p=new Uint8Array(e.memory.buffer,e.pxp(),196608),o=Buffer.alloc(69120);for(let y=0;y<144;y++)for(let x=0;x<160;x++)for(let j=0;j<3;j++)o[(y*160+x)*3+j]=p[((y+24)*256+x+48)*4+j];fs.writeFileSync(f,Buffer.concat([Buffer.from('P6 160 144 255\n'),o]));return}const p=new Uint8Array(e.memory.buffer,e.pxp(),196608),o=Buffer.alloc(147456);for(let i=0;i<49152;i++)for(let j=0;j<3;j++)o[i*3+j]=p[i*4+j];fs.writeFileSync(f,Buffer.concat([Buffer.from('P6 256 192 255\n'),o]))};
return K};
