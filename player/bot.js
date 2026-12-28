// plays the ROM through the pad. node bot.js <seed> [segments.json out.raw out.pcm]
const fs=require('fs');const sym={};for(const m of fs.readFileSync('build/game.noi','utf8').matchAll(/DEF _(\w+) 0x([0-9A-F]+)/g))sym[m[1]]=parseInt(m[2],16);
const seed=+process.argv[2],segs=process.argv[3]?JSON.parse(fs.readFileSync(process.argv[3])):null;
let s=seed;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return (s>>12)%n};
WebAssembly.instantiate(fs.readFileSync('player/sms.wasm'),{}).then(({instance:{exports:e}})=>{const r=fs.readFileSync('build/KnuckleMeridian.sms');new Uint8Array(e.memory.buffer).set(r,e.romp());e.boot(r.length,44100);
const ram=new Uint8Array(e.memory.buffer,e.ramp(),8192),g=n=>ram[sym[n]&8191],F=(i,o)=>ram[(sym.f&8191)+i*53+o];
const [U,D,L,Rr,A,B]=[1,2,4,8,16,32];let fr=0,log=[],vo,ao,si=0,done=false;if(segs){vo=fs.openSync(process.argv[4],'w');ao=fs.openSync(process.argv[5],'w')}
const last=segs?segs[segs.length-1][1]:1e9;
const step=p=>{const n=e.frame(p,0);if(segs){while(si<segs.length&&fr>=segs[si][1])si++;if(si<segs.length&&fr>=segs[si][0]){fs.writeSync(vo,new Uint8Array(e.memory.buffer,e.pxp(),196608));fs.writeSync(ao,new Uint8Array(e.memory.buffer,e.aup(),n*4))}}fr++;if(fr>last)done=true};
const run=(n,p=0)=>{for(let i=0;i<n;i++)step(p)};const ev=(k,x='')=>log.push([fr,k,x]);
let nl=0,q=[],prev=-1,hold=0,ht=0,circ=0;
const fight=()=>{ // one frame of decisions
 const st=F(0,20),os=F(1,20),face=F(0,19),fw=face?L:Rr,bk=face?Rr:L,d=g('near_px');
 if(q.length){const [p,n]=q[0];if(n<=1)q.shift();else q[0][1]--;return p}
 if(ht>0){ht--;return hold}
 const go=(...a)=>{q=a;return 0};
 if(st>=6&&st<=10)return st==6?bk:0;
 if(os==5&&F(1,24)==0&&d<70&&st<=3){const k=R(10);if(k<4)return go([k&1?U:D,3],[0,12]);if(k<8){hold=bk;ht=14;return bk}}
 if(os==8&&d<50&&st<=3)return go([A,3],[0,5],[A,3],[0,6],[B,3],[0,14]);
 if(os==9||os==10){if(R(3)==0){hold=R(2)?U:D;q=[[hold,3],[0,2],[hold,30+R(40)],[0,3]];return 0}hold=bk;ht=10;return bk}
 if(d>62){if(R(5)==0){const h=R(2)?U:D;return go([h,3],[0,2],[h,24+R(50)],[0,3])}if(R(9)==0)return go([fw|U,4],[0,18],[B,3],[0,10]);hold=fw;ht=8+R(8);return fw}
 const k=R(12);
 if(k<3)return go([D|A,4],[0,16]);if(k<5)return go([A,3],[0,5],[A,3],[0,6],[B,3],[0,16]);if(k<6)return go([fw|B,4],[0,18]);if(k<7)return go([D|B,4],[0,20]);if(k<8)return go([A|B,4],[0,34]);if(k<9)return go([fw|A,4],[0,20]);
 const h=R(2)?U:D;return go([h,3],[0,2],[h,14+R(26)],[0,3])};
run(130);ev('title');run(150);run(3,A);run(24);run(3,D);run(12);run(3,D);run(20);run(3,L);run(24);run(3,U);run(10);run(3,U);run(24);run(3,A);
ev('select');run(70);for(let i=0;i<(+process.env.MOVE||0);i++){run(3,Rr);run(28)}for(let i=0;i>(+process.env.MOVE||0);i--){run(3,L);run(28)}run(20);run(3,A);
while(!done&&fr<60000){const gs=g('game_state');if(gs!=prev){ev('gs'+gs,`stage ${g('stage_no')} wins ${F(0,28)}-${F(1,28)} ladder ${g('ladder')}`);prev=gs;q=[];ht=0}
 if(gs==4){const a=F(1,25),b=F(0,25),j=F(1,34)||0;step(fight());if(F(1,20)==8&&F(1,31)>0&&log[log.length-1][1]!='jug')ev('jug')}
 else if(gs==6){run(110);run(3,A)}else if(gs==7){ev('LOST');if(!segs&&++nl>(+process.env.MAXL||0))break;run(70);run(3,A);run(10)}else if(gs==8){ev('end');run(200);break}else step(0)}
if(!segs)console.log(seed,JSON.stringify(log.filter(l=>l[1]!='jug')));else{fs.closeSync(vo);fs.closeSync(ao)}
})
