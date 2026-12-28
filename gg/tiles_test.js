// scenery tiles in video memory must always match the ROM
const{boot}=require('../player/lib.js');(async()=>{for(let a=0;a<6;a++){const K=await boot(),{g,w,r,ram,sym}=K,V=new Uint8Array(K.e.memory.buffer,K.e.vrp(),16384);K.start(4,0,a-3);K.until(4);const bk=g('stbank');
let s=3+a;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return(s>>12)%n};let h=0,n=0,st=0,rep=0,now,last=new Set(),f=new Set();
for(let i=0;i<1500;i++){if(n--<=0){h=[0,2,1,2,1,16,32,8,34,0][R(10)];n=h<3&&h?40+R(80):4+R(14);st=i}const q=i-st;K.step(h&&h<3?(q<3?h:q<5?0:h):h);
 now=new Set();for(let t=0;t<120;t++)for(let k=0;k<32;k++)if(V[(79+t)*32+k]!=r[bk*16384+7232+t*32+k]){f.add('floor'+t);break}
 for(let t=0;t<128;t++){const c=ram[(sym.cache&8191)+t*2]|ram[(sym.cache&8191)+t*2+1]<<8;if(c>511)continue;const v=199+t<256?199+t:377+t-57;let b=0;for(let k=0;k<32;k++)if(V[v*32+k]!=r[(bk+1)*16384+c*32+k])b++;if(b){if(last.has(t))f.add('pano'+t);now.add(t)}}
 last=now;if(f.size>rep){rep=f.size;console.log('arena',a,'frame',i,[...f].slice(-4).join())}}
 console.log('arena',a,'bad',f.size)}})()
