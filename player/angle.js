// circle constantly and dump every displayed frame's pixels plus the camera state
const fs=require('fs');const{boot}=require('./lib.js');const mv=+process.argv[2],N=+process.argv[3];boot().then(K=>{const{g,w}=K;K.start(0,mv);K.until(3);
let s=3;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%n};let h=0,n=0,v=fs.openSync('/tmp/ang.raw','w'),L=[];
for(let i=0;i<N;i++){if(n--<=0){h=[0,2,1,2,1,16,32,8,34,0][R(10)];n=h==1||h==2?40+R(80):4+R(14)}
 let p=h;if(h==1||h==2){if(L.h!==h||L.n!==1){L.st=i;L.h=h;L.n=1}const q=i-L.st;p=q<3?h:q<5?0:h}else L.n=0;
 K.setF(0,'hp',104);K.setF(1,'hp',104);K.ram[K.sym.timer&8191]=50;const f0=g('fcount');K.step(p);fs.writeSync(v,new Uint8Array(K.e.memory.buffer,K.e.pxp(),196608));
 L.push([i,g('game_state'),w('camA'),w('bscroll'),g('ang'),(w('pan')<<16>>16),g('axis_'),g('fcount')==f0?1:0,g('hs_now'),g('ban_n'),g('stage_no'),g('cam_go'),K.F(0,'st')])}
fs.writeFileSync('/tmp/ang.json',JSON.stringify([...L]))})
