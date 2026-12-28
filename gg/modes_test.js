const{boot}=require('../player/lib.js');const fs=require('fs');let sn=0;const S2=K=>K.shot('/tmp/g'+String(sn++).padStart(2,'0')+'.ppm');
const play=(K,opt={})=>{ // quick decisive play: keep P1 alive, weaken the rival, let real moves finish
 let s=9,n=0,h=0;const R=k=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%k};return()=>{if(!opt.fair){if(K.F(0,'hp')<40)K.setF(0,'hp',60);if(K.F(1,'hp')>12)K.setF(1,'hp',12)}
 if(n--<=0){const fw=K.F(0,'face')?4:8;h=K.g('near_px')>40?fw:[16,32,18,fw|32,34,fw|48,0][R(7)];n=h==fw?8:4;if(h!=fw&&K.last){h=0;n=10}K.last=h!=0&&h!=fw}K.step(h)}};
(async()=>{
 const run=async(name,item,mv,end,max)=>{const K=await boot();const seen={};let shots=0;K.start(item,mv);const p=play(K);let i=0,prev=-1,lad=0;const S=t=>K.shot(`/tmp/g${String(sn++).padStart(2,'0')}.ppm`);
  while(i++<max){const gs=K.g('game_state');if(gs!=prev){seen[gs]=(seen[gs]||0)+1;prev=gs}lad=Math.max(lad,K.g('ladder'));
   if(gs==4)p();else if(gs==6){K.run(80);if(item!=0||lad==1)S();const l=lad;K.run(3,16);K.run(20);if(end=='six')break}else if(gs==8){S();K.run(100);S();if(end=='ending'){K.run(3,16);K.run(120);S();K.run(3,16);K.run(80);break}}
   else if(gs==5&&item==0&&K.g('stage_no')==2&&lad>=5&&shots++%180==90)S();else K.step();
   if(end=='lose'&&lad>=3){K.setF(0,'hp',1);K.setF(1,'hp',104);let c=0;while(K.g('game_state')!=6&&c++<9000)K.step();K.run(80);S();K.run(3,16);K.run(100);break}}
  console.log(name,i<max?'finished':'TIMED OUT','ladder',lad,'state now',K.g('game_state'),'states seen',JSON.stringify(seen))};
 await run('arcade',0,0,'ending',60000);await run('survival',2,0,'lose',40000);await run('time attack',3,1,'six',60000);
 // exhibition: both fighters picked on one pad
 {const K=await boot();K.start(1,1);K.run(20);K.tap(8);K.tap(16);const a=K.until(4,1500);S2(K);const p=play(K);let i=0;while(K.g('game_state')!=6&&i++<30000)K.g('game_state')==4?p():K.step();K.run(60);S2(K);console.log('exhibition fight',a,'P1',K.F(0,'ch'),'P2',K.F(1,'ch'),'result',K.g('game_state')==6)}
 // CPU personalities against a dummy player that walks forward and jabs sometimes
 const N=['BRAM','NAIRA','OKORO','SUNE','PIPER','TOCK'],M=['jab','cross','heavy','upper','round','thrust','sweep','dive','break','throw','sig'];
})()
