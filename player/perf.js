// drop rate in real CPU fights with a scripted player who circles, attacks and guards
const{boot}=require('./lib.js');boot().then(K=>{K.start(0,+process.argv[2]||0);let s=5;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%n};
let h=0,n=0,late=0,tot=0,st={},pf=K.g('fcount'),at=K.g('aud_ticks');const N=+process.argv[3]||9000;let bad=0;
const prof={};for(let i=0;i<N;i++){if(n--<=0){h=[0,8,1,2,2,17,18,16,32,34,40,48,36,56][R(14)];n=3+R(26)}if(K.g('game_state')==4){K.setF(0,'hp',104);if(K.F(1,'hp')<30)K.setF(1,'hp',104);K.ram[K.sym.timer&8191]=50}
 const gs=K.g('game_state'),t0=K.w('aud_ticks');K.step(h);const f=K.g('fcount'),l=f==pf;pf=f;if(((K.w('aud_ticks')-t0)&65535)!=1)bad++;if(gs==4){tot++;late+=l;if(l){const k=K.F(0,'st')+'/'+K.F(1,'st');st[k]=(st[k]||0)+1}}}
console.log('fight frames',tot,'dropped',late,(late/tot*100).toFixed(1)+'%','frames without a music tick',bad,Object.entries(st).sort((a,b)=>b[1]-a[1]).slice(0,8).map(x=>x.join(':')).join(' '))})
