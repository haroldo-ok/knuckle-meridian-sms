import base64
b=lambda f:base64.b64encode(open(f,'rb').read()).decode()
h='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Knuckle Meridian</title>
<meta name="claude:search" content="Knuckle Meridian is a playable retro one-on-one fighting game for the Sega Master System, running in the page in a small built-in emulator. The player picks one of six fighters and plays arcade, survival, time attack, training or a two-player match with touch buttons or a keyboard. Fighters move freely around a ring in 3D while the prerendered 360 degree arena rotates behind them. Pixel art made from polygon models, on a deep violet page with orange and gold buttons.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{color-scheme:dark;--bg:#2a0f4a;--deep:#180730;--ink:#fff6dc;--gold:#ffd84a;--hot:#ff5500;--pink:#ff55aa}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Barlow",system-ui,sans-serif;overflow-x:clip}
h1,h2,button{font-family:"Barlow Condensed","Arial Narrow",system-ui,sans-serif;font-weight:800;font-style:italic}
button{touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;border:0;color:var(--deep);background:var(--gold);cursor:pointer}
button:focus-visible{outline:3px solid #fff;outline-offset:2px}
#play{background:var(--deep);padding:0 0 18px;border-bottom:8px solid var(--hot)}
#tv{position:relative;max-width:min(840px,calc((100vh - 60px)*4/3));margin:auto}
canvas{display:block;width:100%;aspect-ratio:4/3;image-rendering:pixelated;background:#000}
#go{position:absolute;inset:0;width:100%;background:rgba(24,7,48,.55);color:var(--gold);font-size:44px;text-shadow:0 3px 0 #000}
#go[hidden]{display:none}
#pad{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;max-width:840px;margin:auto;padding:14px 14px 0;gap:8px;touch-action:none}
#dp{position:relative;width:158px;height:158px;border-radius:50%;background:#3d1a68;touch-action:none;flex:none}
#dp i{position:absolute;background:var(--ink);border-radius:8px}#dp i:first-child{left:56px;top:14px;width:46px;height:130px}#dp i:nth-child(2){left:14px;top:56px;width:130px;height:46px}
#dp b{position:absolute;width:40px;height:40px;left:59px;top:59px;border-radius:50%;background:#d8c9a8}
#mid{display:flex;gap:10px;justify-content:center;order:3;width:100%}#mid button{font-size:16px;padding:0 14px;height:44px;border-radius:22px;background:#3d1a68;color:var(--ink)}
#ab{position:relative;width:150px;height:158px;flex:none}
#ab button{position:absolute;border-radius:50%;width:72px;height:72px;font-size:32px}#b1{left:0;bottom:8px;background:var(--hot)!important;color:#fff!important}#b2{right:0;bottom:36px}
#ab #b3{width:54px;height:54px;left:34px;top:0;font-size:19px;background:var(--pink)}
.on{filter:brightness(1.35);transform:scale(.95)}
main{max-width:840px;margin:auto;padding:26px 16px 50px}h1{font-size:44px;line-height:1.05;margin:0 0 8px}h2{font-size:28px;line-height:1.1;margin:30px 0 8px;color:var(--gold)}
dl{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);margin:0}dt,dd{margin:0;padding:7px 0;border-bottom:1px solid #55307f}dt{font-weight:700}
@media(orientation:landscape) and (max-height:560px){#play{padding:0;border:0;position:relative}#tv{max-width:calc(100vh*4/3)}#pad{position:absolute;inset:auto 0 6px;max-width:none;padding:0 8px;pointer-events:none}#pad>*{pointer-events:auto;opacity:.75}#mid{position:absolute;right:6px;bottom:168px;width:auto;flex-direction:column;gap:6px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,800&family=Barlow:wght@400;700&display=swap"></head><body>
<section id="play"><div id="tv"><canvas id="cv" width="256" height="192" aria-label="Game screen"></canvas><button id="go">Tap to play</button></div>
<div id="pad"><div id="dp" aria-label="Direction pad"><i></i><i></i><b></b></div><div id="mid"><button id="ps">Pause</button><button id="mu">Sound on</button></div><div id="ab"><button id="b3" aria-label="Signature move, both buttons">1+2</button><button id="b1">1</button><button id="b2">2</button></div></div></section>
<main><h1>Knuckle Meridian</h1><p>Six fighters race down one line of longitude, in arenas that turn as you circle each other. Beat four rivals, then stop the old clock.</p>
<h2>Moves</h2><dl id="mv"></dl><h2>Strings</h2><dl id="st"></dl><h2>Modes</h2><dl><dt>Arcade</dt><dd>Four rivals, then the clock, then your ending</dd><dt>Versus</dt><dd>Two players on one keyboard</dd><dt>Survival</dt><dd>One round each, and your health carries over</dd><dt>Time attack</dt><dd>One round each, against the clock</dd><dt>Training</dt><dd>No timer. Pause, then 2 changes what your partner does</dd></dl><h2>Keyboard</h2><dl><dt>Player 1</dt><dd>Arrow keys, Z is 1, X is 2, C is both</dd><dt>Player 2</dt><dd>W A S D, G is 1, H is 2, J is both</dd><dt>Pause</dt><dd>Enter. Then 1 carries on, up quits</dd></dl>
<h2>About this build</h2><p>This page runs the same 1 MB Master System cartridge file you can load in an emulator. The Z80 core is by Nicolas Allemand, MIT licence. The announcer was made with the eSpeak NG speech synthesiser.</p></main>
<script>{
const $=i=>document.getElementById(i),dec=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
$('mv').innerHTML=[['1','Jab, the start of most strings'],['2','High kick, catches sidesteps. So does the sweep'],['Forward + 1','Heavy blow'],['Down + 1','Launcher. Keep hitting while they are in the air'],['Forward + 2','Thrust kick, longest reach'],['Down + 2','Sweep, must be blocked low'],['Back + 2','Guard break. Slow, but it opens up anyone who only blocks'],['Forward + 1 + 2','Throw, up close. Crouch to avoid it, or press 1 at once to escape'],['1 + 2','Signature move, different for every fighter'],['Hold back','Guard. Down and back guards low'],['Tap up or down','Sidestep into or out of the screen. Keep holding to circle'],['Hold up','Jump. Then 1 or 2 is a dive kick'],['Tap forward or back twice','Dash'],['Press 1 as you land','Quick recovery after being knocked down']].map(r=>`<dt>${r[0]}</dt><dd>${r[1]}</dd>`).join('');
$('st').innerHTML=[['Bram','1 1 1, 1 2 1, forward + 2 then 1'],['Naira','1 2 2, 1 1 2, down + 2 then 2'],['Okoro','1 1 1 1, 1 1 2, 1 2'],['Sune','1 1 2 2, forward + 2 then 1 2, 1 2'],['Piper','1 1 2 1, 1 2 1, down + 2 then 1'],['Tock','1 1 2, 1 2 1 1, down + 1 then 1']].map(r=>`<dt>${r[0]}</dt><dd>${r[1]}</dd>`).join('');
let e,ctx,img,run=false,snd=true,ac,node,nextT=0,dir=0,btn={},kb=[0,0],last=0,due=0;
const g=$('cv').getContext('2d');
const KM={ArrowUp:[0,1],ArrowDown:[0,2],ArrowLeft:[0,4],ArrowRight:[0,8],KeyZ:[0,16],KeyX:[0,32],KeyC:[0,48],KeyW:[1,1],KeyS:[1,2],KeyA:[1,4],KeyD:[1,8],KeyG:[1,16],KeyH:[1,32],KeyJ:[1,48]},down={};
const keys=()=>{kb=[0,0];for(const k in down)if(down[k]){kb[KM[k][0]]|=KM[k][1]}};
addEventListener('keydown',v=>{if(KM[v.code]){if(run){v.preventDefault();down[v.code]=1;keys()}}else if(v.code==='Enter'&&run&&!v.repeat&&v.target.tagName!=='BUTTON')e.nmi()});
addEventListener('keyup',v=>{if(KM[v.code]){down[v.code]=0;keys()}});addEventListener('blur',()=>{for(const k in down)down[k]=0;keys();dir=0;btn={}});
const dp=$('dp');let did=null;const mv=v=>{const r=dp.getBoundingClientRect(),x=v.clientX-r.left-r.width/2,y=v.clientY-r.top-r.height/2;dir=0;if(Math.hypot(x,y)<14)return;const a=Math.atan2(y,x)*8/Math.PI;const q=((Math.round(a/2)%8)+8)%8;dir=[8,10,2,6,4,5,1,9][q]};
dp.addEventListener('pointerdown',v=>{v.preventDefault();did=v.pointerId;dp.setPointerCapture(did);mv(v)});dp.addEventListener('pointermove',v=>{if(v.pointerId===did)mv(v)});
for(const t of['pointerup','pointercancel'])dp.addEventListener(t,v=>{if(v.pointerId===did){did=null;dir=0}});
for(const[i,m]of[['b1',16],['b2',32],['b3',48]]){const b=$(i);b.addEventListener('pointerdown',v=>{v.preventDefault();b.setPointerCapture(v.pointerId);btn[i]=m;b.classList.add('on')});for(const t of['pointerup','pointercancel'])b.addEventListener(t,()=>{btn[i]=0;b.classList.remove('on')})}
for(const i of['dp','ab','pad'])$(i).addEventListener('touchstart',v=>{if(v.target.closest('#dp,#ab'))v.preventDefault()},{passive:false});
document.addEventListener('contextmenu',v=>{if(v.target.closest('#play'))v.preventDefault()});
$('ps').onclick=()=>{if(run)e.nmi()};$('mu').onclick=()=>{snd=!snd;$('mu').textContent=snd?'Sound on':'Sound off'};
const play=n=>{if(!ac||!snd||ac.state!=='running')return;const b=ac.createBuffer(1,n,ac.sampleRate);b.copyToChannel(new Float32Array(e.memory.buffer,e.aup(),n).slice(),0);const s=ac.createBufferSource();s.buffer=b;s.connect(ac.destination);const t=ac.currentTime;if(nextT<t+.01)nextT=t+.05;if(nextT>t+.2)return;s.start(nextT);nextT+=n/ac.sampleRate};
const draw=()=>{img.data.set(new Uint8ClampedArray(e.memory.buffer,e.pxp(),196608));g.putImageData(img,0,0)};
const step=()=>{let a=dir;for(const k in btn)a|=btn[k];play(e.frame(a|kb[0],kb[1]))};
const loop=t=>{if(!run)return;requestAnimationFrame(loop);due+=Math.min(t-last,60);last=t;let k=0;while(due>=16.6&&k<4){step();due-=16.667;k++}if(k)draw()};
const wasm=dec("@W@"),rom=dec("@R@");
WebAssembly.instantiate(wasm,{}).then(({instance})=>{e=instance.exports;new Uint8Array(e.memory.buffer).set(rom,e.romp());try{ac=new(window.AudioContext||window.webkitAudioContext)()}catch(x){}
e.boot(rom.length,ac?ac.sampleRate:44100);img=g.createImageData(256,192);for(let i=0;i<90;i++)e.frame(0,0);draw();
$('go').onclick=()=>{$('go').hidden=true;if(ac)ac.resume();run=true;last=performance.now();requestAnimationFrame(loop)}}).catch(()=>{$('go').textContent='This browser cannot run the game'});
document.addEventListener('visibilitychange',()=>{if(document.hidden){run=false}else if($('go').hidden){$('go').hidden=false;$('go').textContent='Tap to resume'}});
}</script></body></html>'''
open('site/index.html','w').write(h.replace('@W@',b('player/sms.wasm')).replace('@R@',b('build/KnuckleMeridian.sms')))
