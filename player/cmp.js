const{boot}=require('./lib.js');const old=process.argv[2]=='old';boot(old?'/tmp/v4.sms':undefined,old?'/tmp/v4.noi':undefined).then(K=>{
const SZ=old?53:57,ad=(i,o)=>(K.sym.f&8191)+i*SZ+o,mv=+process.argv[3];
if(old){K.run(150);K.tap(16,0,3,20);K.tap(16,0,3,60);for(let i=0;i<Math.abs(mv);i++)K.tap(mv<0?4:8);K.tap(16)}else K.start(0,mv);
let s=5;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%n};const V=new Uint8Array(K.e.memory.buffer,K.e.vrp(),16384);
let h=0,n=0,late=0,tot=0,pf=0,over=0,lines=0;for(let i=0;i<9000;i++){if(n--<=0){h=[0,8,1,2,2,17,18,16,32,34,40,48,36,56][R(14)];n=3+R(26)}if(K.g('game_state')==4){K.ram[ad(0,25)]=104;if(K.ram[ad(1,25)]<30)K.ram[ad(1,25)]=104;K.ram[K.sym.timer&8191]=50}
const gs=K.g('game_state');K.step(h);const f=K.g('fcount');if(gs==4){tot++;late+=f==pf;const c=new Uint8Array(300);for(let k=0;k<64;k++){const y=V[0x3F00+k];if(y==0xD0)break;for(let q=1;q<=16;q++)c[(y+q)&255]++}let o=0;for(let y=0;y<192;y++)if(c[y]>8)o+=c[y]-8;over+=o;lines+=o>0}pf=f}
console.log(old?'previous':'new     ','dropped',(late/tot*100).toFixed(1)+'%','| sprite-lines lost per frame',(over/tot).toFixed(2),'| frames with any flicker',(lines/tot*100).toFixed(0)+'%')})
