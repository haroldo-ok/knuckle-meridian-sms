// training mode: exercise every new mechanic and check the outcome
require('../player/lib.js').boot().then(K=>{const ok=(n,c,x='')=>console.log(c?'PASS':'FAIL',n,x);let n=0;const S=()=>K.shot('shots/o'+String(n++).padStart(2,'0')+'.ppm');
const near=d=>{let c=0;while(K.g('near_px')>d&&c++<150)K.run(1,K.F(0,'face')?4:8);K.run(4)};const calm=()=>{let c=0;while((K.F(0,'st')>3||K.F(1,'st')>3)&&c++<300)K.run(1);K.run(12)};
const watch=(f,p,q=0)=>{const s=new Set();let mx=0;for(let i=0;i<f;i++){K.run(1,p,q);s.add(K.F(1,'st'));mx=Math.max(mx,K.F(1,'y'))}return s};
K.start(4,0,-1);K.until(4);ok('training reached',K.g('mode')==4&&K.g('game_state')==4,`P1 ${K.F(0,'ch')} P2 ${K.F(1,'ch')}`);const Fw=()=>K.F(0,'face')?4:8,Bk=()=>K.F(0,'face')?8:4;
near(28);let h=K.F(1,'hp');K.run(3,Fw()|48);let s=watch(12,0);S();s=watch(16,0);S();s=watch(12,0);S();ok('throw connects',s.has(8)||s.has(17)||K.F(1,'hp')<h,`hp ${h}->${K.F(1,'hp')}`);calm();S();
const dum=k=>{K.pause();K.run(40);while(K.g('dummy')!=k)K.tap(32,0,3,14);K.tap(16,0,3,30)};
dum(1);near(28);h=K.F(1,'hp');K.run(3,Fw()|48);watch(40,0);ok('crouch ducks throw',K.F(1,'hp')>=h);calm();
dum(2);near(32);h=K.F(1,'hp');K.run(3,Fw()|16);s=watch(30,0);ok('guard blocks heavy',s.has(6)&&!s.has(7));calm();near(32);K.run(3,Bk()|32);let st=0;for(let i=0;i<40;i++){K.run(1);if(K.F(1,'st')==7)st++;if(i==22)S()}ok('guard break opens a guard',st>15,`stunned ${st}+ frames`);calm();
near(28);K.run(3,Fw()|48);s=watch(20,0);ok('guard does not stop throw',s.has(15)||s.has(17)||[...s].some(x=>x>=15),[...s].join());calm();
dum(0);
// every fighter's strings, read from the ROM table
const M=['JAB','CROSS','HEAVY','UPPER','ROUND','THRUST','SWEEP','AKICK','BREAK','THROW'];
near(30);const seq=[];for(const[b,w]of[[16,9],[16,11],[16,13],[16,30]]){K.run(3,b);for(let i=0;i<w;i++){K.run(1);const m=K.F(0,'mv');if(K.F(0,'st')==5&&seq[seq.length-1]!=M[m])seq.push(M[m])}}ok('Okoro 1.1.1.1',seq.join()=='JAB,CROSS,HEAVY,UPPER',seq.join());ok('combo damage shown',K.F(0,'cdmg')>0,K.F(0,'cdmg'));S();calm();
K.run(120);ok('health refills',K.F(1,'hp')>90,K.F(1,'hp'));
// quick recovery: launch, then dummy presses on landing (dummy pad is virtual, so poke tech)
near(30);K.run(3,2|16);let tech=0;for(let i=0;i<120;i++){if(K.F(1,'st')==8)K.setF(1,'tech',20);K.run(1);if(K.F(1,'st')==17)tech++}ok('quick recovery',tech>5,tech);calm();
dum(3);K.run(600);S();K.pause();K.run(40);K.run(3,1);K.run(60);ok('quit to title',K.g('game_state')==0,K.g('game_state'))})
