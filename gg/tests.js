// Game Gear checks: every shown frame against the art it should show, uploads, round starts, music ticks, speed
const fs=require('fs');const{boot}=require('../player/lib.js');
const col=v=>[(v&15)*17,(v>>4&15)*17,(v>>8&15)*17];
(async()=>{let tot=0,bp=0,bf=0,late=0,mus=0,bad=0,live=0,lag=0,hud=0,steps=0,cam=0;
for(let fgt=0;fgt<6;fgt++){const K=await boot();const{g,w,r}=K,P=new Uint8Array(K.e.memory.buffer,K.e.pxp(),196608),V=new Uint8Array(K.e.memory.buffer,K.e.vrp(),16384);
 const reg=new Uint8Array(K.e.memory.buffer,K.e.regp(),16);
 K.start(4,0,fgt-3>=0?fgt-3:fgt-3);K.until(3);K.run(6);{const x=()=>K.w('camcol');for(let c=x(),q=0;q<3;){K.step();if(x()==c)q++;else{c=x();q=0}}}
 {const c=w('camcol'),b=g('stbank');for(let q=6;q<=26;q++){const o=b*16384+((c+q)%180)*40;for(let y=0;y<10;y++){const x=r[o+y*4]|r[o+y*4+1]<<8,t=((r[o+y*4+2]|r[o+y*4+3]<<8)&511)*32+(b+1)*16384,a=0x3800+(y+5)*64+((c+q)&31)*2,d=(x&511)*32;let ok=(V[a]|V[a+1]<<8)==x;for(let k=0;k<32;k++)ok=ok&&V[d+k]==r[t+k];if(!ok)bad++}}}
 K.until(4);const bk=g('stbank'),pal=[...Array(16).keys()].map(i=>col(r[bk*16384+7200+i*2]|r[bk*16384+7201+i*2]<<8));
 const tilepx=(base,x,y,fl)=>{if(fl&1)x=7-x;if(fl&2)y=7-y;let v=0;for(let p=0;p<4;p++)v|=(r[base+y*4+p]>>(7-x)&1)<<p;return pal[v]};
 let s=3+fgt;const R=n=>{s=(Math.imul(s,1103515245)+12345)&0x7fffffff;return(s>>12)%n};let h=0,n=0,st=0,prev=null;const L0=w('livef'),G0=w('lagn');
 for(let i=0;i<1500;i++){if(n--<=0){h=[0,2,1,2,1,16,32,8,34,0][R(10)];n=h==1||h==2?40+R(80):4+R(14);st=i}
  const q=i-st,p=h==1||h==2?(q<3?h:q<5?0:h):h;K.setF(0,'hp',104);K.setF(1,'hp',104);const a0=w('aud_ticks');
  K.step(p);if(((w('aud_ticks')-a0)&65535)!=1)mus++;tot++;
  if(w('camA')!=cam){steps++;cam=w('camA')}
  // displayed lines 24-167 of this frame use the state latched at line 168 of the previous one
  const hs=prev?prev.hs:0;if(prev&&prev.ok&&w('livef')>L0+3){
   // backdrop lines: count columns that match the panorama at the displayed scroll
   for(const y of[41,46,52,60]){let miss=0;for(let x=50;x<208;x+=3){const px=((x-prev.hsn)&255),b=prev.bs+prev.sh+x,cc=((b>>3)%180+180)%180,o=bk*16384+cc*40+((y-40)>>3)*4,e=r[o]|r[o+1]<<8,t=(r[o+2]|r[o+3]<<8)&511,c=tilepx((bk+1)*16384+t*32,b&7,(y-40)&7,e>>9&3),k=(y*256+x)*4;if(P[k]!=c[0]||P[k+1]!=c[1]||P[k+2]!=c[2])miss++}if(miss>22){bp++;if(bp<4)console.log('backdrop',fgt,i,y,miss)}}
   // floor: nothing black may show on the first line of any row, and cells must come from the current view
   for(let rr=0;rr<6;rr++)for(const y of[120+rr*8,121+rr*8]){let blk=0;for(let x=48;x<208;x++){const k=(y*256+x)*4;if(!P[k]&&!P[k+1]&&!P[k+2])blk++}if(blk>45){bf++;if(bf<4)console.log('floor',fgt,i,y,blk)}}
   if(![...Array(20).keys()].some(x=>P[(26*256+50+x)*4]))hud++;
  }
  prev={hsn:g('hs_now'),bs:w('bscroll'),sh:0,ok:g('game_state')==4&&!g('shake'),cam:w('camA')};
  {const d=(g('hs_now')+w('bscroll'))&255;const k=d>128?d-256:d;prev.sh=-k;if(k>12||k<-12)prev.ok=false} /* the shown view may be one step behind the planned one */
 }live+=w('livef')-L0;lag+=w('lagn')-G0;K.shot('/tmp/ar'+fgt+'.ppm')}
console.log({frames:tot,cameraSteps:steps,backdropBad:bp,floorBad:bf,hudMissing:hud,missedMusicTicks:mus,badCellsAtStart:bad,droppedPct:+(100*lag/(live+lag)).toFixed(2)})})()
