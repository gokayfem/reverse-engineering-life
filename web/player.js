// The full sequence and its independently playable studies.
const LifeSeries=(()=>{
const data=[
 [0,'Condensation','A cloud of mineral blue and amber particles folds inward. As the currents slow, they settle against a single translucent membrane.',6.35],
 [1,'First division','Two bright cores drift apart. The membrane stretches around them and closes at the narrowest point.',4.37],
 [2,'Inheritance','Each division splits a cell’s energy between two descendants. Small changes in color, speed and sensing distance accumulate along a lineage.',4.23],
 [4,'Selection','On the pale slide, fast cells pay more to move. When a patch is depleted, some lineages disappear while others expand into fresh territory.',2.1],
 [3,'Chemical trails','Cells leave a signal that spreads and fades. Neighbors follow the strongest trace, braiding loose clusters into a network.',2.2],
 [6,'Tidal bloom','Currents pull the population into plumes. The color of each plume records the traits passed from parent to offspring.',2.34],
 [5,'Colony','A rotating shell of cells comes into focus. Smaller colonies drift into view through gaps in the outer layer.',6.5]
];
const root='/life/';
const pad=n=>String(n).padStart(2,'0');
const items=data.map(([id,title,description,at],i)=>({id,title,description,at,key:'life/'+pad(i+1),slug:'shot-'+pad(i+1),life:true,num:i+1,simulation:[2,3,4,6].includes(id)}));
const film={key:'life/film',title:'Reverse Engineering Life',slug:'reverse-engineering-life',life:true,film:true};
// Chapter cards share the movie clock. Keep the video mounted during library updates.
const feature={key:'life/feature',title:'Reverse Engineering Life',slug:'reverse-engineering-life-10min',life:true,film:true,feature:true};
const all=[...items,film,feature];
function refreshPoster(){
 const token='?v='+Date.now();
 const el=document.getElementById('lf-video');
 if(el&&el.getAttribute('src')===root+feature.slug+'.mp4')el.poster=root+feature.slug+'.jpg'+token;
 const img=document.querySelector('button[data-key="life/feature"] img');
 if(img)img.src=root+feature.slug+'-sm.jpg'+token;
}
window.addEventListener('storage',event=>{if(event.key==='life-cover-changed')refreshPoster()});
window.addEventListener('pageshow',event=>{if(event.persisted)refreshPoster()});
const chapterNames=filmChapters;
const scoreSheet=filmCues;
function featurePanel(){
 const links=chapterNames.map((name,j)=>`<button data-skip="${j*60}" class="lf-scene">
   <img alt="" width="288" height="162" src="/life/part-${pad(j+1)}.jpg">
   <span><small>${pad(j)}:00</small>${name}</span></button>`).join('');
 return `<div class="lf-feature">
  <div class="lf-playing"><div><span class="lf-small" id="lf-part"></span><a id="lf-study" target="_blank" rel="noopener"></a></div>
   <button class="lf-joint" data-skip="518">Universal joint &nbsp; 08:38 ↗</button>
  </div>
  <div class="lf-chapters" aria-label="Film chapters">${links}</div>
  <div class="lf-credits">gokaygokay &nbsp; / &nbsp; 237 approved studies &nbsp; + &nbsp; 7 micro life studies</div>
 </div>`;
}
function setupFeature(node,video){
 const buttons=node.querySelectorAll('.lf-scene');
 let prev=-1;
 const link=$('study');
 function sync(){
   const sec=video.currentTime;
   const part=Math.min(9,Math.floor(sec/60));
   const i=scoreSheet.findLastIndex(v=>v[0]<=sec);
   if(prev===i||i<0)return;
   prev=i;
   const [,name,key]=scoreSheet[i];
   $('part').textContent=pad(part+1)+' / '+chapterNames[part];
   link.textContent=name+(key?' ↗':'');
   if(key)link.href=key.startsWith('life/')?'/#'+key:'/studies/'+key.replace('/','-')+'.glsl';
   else link.removeAttribute('href');
   buttons.forEach((b,j)=>b.setAttribute('aria-current',part===j));
 }
 node.querySelectorAll('[data-skip]').forEach(b=>b.onclick=()=>{
    video.currentTime=+b.dataset.skip;
    video.play().catch(()=>{});
    if(video.getBoundingClientRect().top<0)video.scrollIntoView({block:'center',behavior:'smooth'});
 });
 link.onclick=()=>{if(link.hasAttribute('href'))video.pause()};
 const at=Number(new URLSearchParams(location.search).get('t'));
 if(at>0&&at<600)video.currentTime=at;
 video.addEventListener('timeupdate',sync);
 video.addEventListener('seeked',sync);
 sync();
}

const thumb=i=>root+i.slug+'-sm.jpg';
const $=id=>document.getElementById('lf-'+id);
let player=null;
function stop(){if(player){player();player=null;}}
function mount(node,item,go,offline=false){
 stop();
 const isFilm=item.film,sim=item.simulation;
 let frameId=0,playing=false,renderer=null,seed=42,at=item.at??0,prev=0,dirty=false,active=true;
 const available=rendered.includes(item.slug);
 const stage=offline?'':`<video id="lf-video" playsinline ${available?'controls preload="metadata"':''} poster="${root+item.slug}.jpg" ${available?'src="'+root+item.slug+'.mp4"':''} ${isFilm?'':'loop hidden'}></video>`;
 const tools=offline?'':`<div class="lf-controls">
 ${isFilm?`<div class="group lf-versions"><button id="lf-short" class="${item.feature?'':'sel'}" aria-pressed="${!item.feature}">Short · 01:00</button><button id="lf-long" class="${item.feature?'sel':''}" aria-pressed="${!!item.feature}">Full film · 10:00</button></div>`:''}
 ${isFilm?'<span class="lf-small">24 FPS &nbsp; / &nbsp; STEREO</span>':'<div class="group"><button class="sel" id="lf-live" aria-pressed="true">Live shader</button><button id="lf-clip" aria-pressed="false">Rendered clip</button></div><button id="lf-film">Full film ↗</button>'}
 ${item.feature?'<a class="btn" href="/life/covers.html">Choose cover</a>':''}
 <a class="btn lf-down" href="${root+item.slug}.mp4" download>${isFilm?'Download MP4':'Original clip'} ↓</a><a class="btn" href="/life/${item.feature?'feature-source':'source'}.zip" download="reverse-engineering-life${item.feature?'-film':''}-source.zip">Source ↓</a></div>`;
 const canvas=isFilm?'':`<canvas id="lf-canvas" aria-label="${item.title} shader" width="1280" height="720"></canvas>`;
 const play=isFilm?'':`<div id="lf-playbar">
 <div class="lf-controls">
 <button id="lf-play" class="lf-green">Play</button><button id="lf-reset" aria-label="Start over" title="Start over">↺</button>
 <input type="range" min="0" max="800" value="${Math.round(at*100)}" id="lf-time" aria-label="Study time">
 <output class="lf-small" id="lf-clock"></output>
 <select id="lf-speed" aria-label="Speed"><option value=".25">¼×</option><option value=".5">½×</option><option selected value="1">1×</option><option value="2">2×</option></select>
 <select id="lf-quality" aria-label="Live resolution"><option value="640">360p</option><option value="960">540p</option><option selected value="1280">720p</option><option value="1920">1080p</option></select>
 <button id="lf-record" title="Save a silent recording of this live run, up to 60 seconds">Record</button>
 <button id="lf-full" aria-label="Full screen" title="Full screen">⛶</button>
 </div>
 ${sim?`<div class="lf-controls lf-sim">
 <span class="lf-small" id="lf-stat"></span>
 <button id="lf-seed" title="Run this habitat with a different starting population">New seed</button>
 <label><input type="checkbox" id="lf-grow"> Keep evolving</label>
 <label>Zoom <input type="range" id="lf-zoom" aria-label="Magnification" min="1" max="5" value="1" step=".1"></label>
 </div>`:''}
 </div><p id="lf-error" hidden role="status"></p>`;
 const cards=items.map(i=>`<button data-num="${i.num}" aria-current="${item===i}">${offline?'':'<img src="'+thumb(i)+'" alt="">' }<span><small>${pad(i.num)}</small> ${i.title}</span></button>`).join('');
 node.innerHTML=tools+`<div id="lf-screen">${stage+canvas}</div>`+play+(item.feature?featurePanel():'')+
 `<div id="lf-bottom">${isFilm?'<div class="lf-small">EXPLORE THE SEVEN STUDIES</div>':'<p>'+item.description+'</p>'}
 <div class="lf-strip">${cards}</div></div>`;
 node.querySelectorAll('[data-num]').forEach(b=>b.onclick=()=>go(items[+b.dataset.num-1].key));
 const video=$('video');
 if(!available&&!offline){
   node.querySelector('.lf-down').hidden=true;
   if(!isFilm)$('clip').disabled=true;
   else {
     const info=document.createElement('p');
     info.className='lf-small';
     info.textContent='To play this cut, run '+(item.feature?'npm run render':'npm run short')+' and reload. The seven live studies are available below.';
     $('screen').after(info);
     for(const el of node.querySelectorAll('[data-skip]')) el.disabled=true;
   }
 }
 let recorder=null,timer;
 function finishTake(){
   if(!recorder)return;
   clearTimeout(timer);
   if(recorder.state!=='inactive')recorder.stop();
   recorder=null;
   $('record').textContent='Record';$('record').classList.remove('recording');$('quality').disabled=false;
   if(sim)$('seed').disabled=false;
 }
 function pause(){
   cancelAnimationFrame(frameId);playing=false;finishTake();
   if(!isFilm)$('play').textContent='Play';
 }
 const visibility=()=>{if(document.hidden)pause()};
 document.addEventListener('visibilitychange',visibility);
 player=()=>{
    active=false;pause();document.removeEventListener('visibilitychange',visibility);
    if(video){video.pause();video.removeAttribute('src');video.load();}
    if(renderer)renderer.close();
    node.replaceChildren();
 };
 if(isFilm){
   $('short').onclick=()=>{if(item.feature)go(film.key)};
   $('long').onclick=()=>{if(!item.feature)go(feature.key)};
   if(item.feature)setupFeature(node,video);
   return;
 }
 const cv=$('canvas'),timeline=$('time'),clock=$('clock');
 const growing=()=>sim&&$('grow').checked;
 let lastRead=-1,initial=true;
 const liveMode=enabled=>{
   if(enabled)video.pause();else pause();
   video.hidden=enabled;cv.hidden=!enabled;$('playbar').hidden=!enabled;
   for(const name of ['live','clip']){
     const sel=(name==='live')===enabled;
     $(name).classList.toggle('sel',sel);$(name).setAttribute('aria-pressed',sel);
   }
 };
 if(!offline){
   $('film').onclick=()=>go(feature.key);
   $('live').onclick=()=>liveMode(true);
   $('clip').onclick=()=>liveMode(false);
 }
 function draw(){
   if(!active)return;
   try{
     if(!renderer)renderer=new LifeRenderer(cv,LifeSources);
     const w=+$('quality').value;
     renderer.seed=seed;
     renderer.zoom=sim?+$('zoom').value:1;
     renderer.draw(item.id,at,w,w*9/16);
     timeline.value=Math.min(at,8)*100;
     clock.textContent=at.toFixed(2)+' s';
     if(sim&&(!playing||performance.now()-lastRead>640||lastRead<0)){
       let count=renderer.dish.count();
       $('stat').textContent='Seed '+seed+'   ·   '+count.toLocaleString('en-US')+' cells';
       lastRead=performance.now();
     }
   }catch(e){
     pause();$('error').textContent=e.message;$('error').hidden=false;
     if(video){liveMode(false);$('live').disabled=true;}
     else cv.hidden=true;
   }
 }
 function step(now){
   if(!playing||!active)return;
   const dt=Math.min(.125,(now-prev)/1000);
   if(dt>=.031){
     prev=now;at+=dt*(+$('speed').value);
     if(at>=8&&!growing()){at=8;pause();}
     draw();
   }
   if(playing)frameId=requestAnimationFrame(step);
 }
 function toggle(){
   if(playing){pause();return;}
   if(initial||at>=8&&!growing())at=0;
   initial=false;prev=performance.now();playing=true;$('play').textContent='Pause';
   draw();if(playing)frameId=requestAnimationFrame(step);
 }
 const record=$('record');
 const formats=['video/mp4;codecs=avc1.42E028','video/mp4','video/webm;codecs=vp9','video/webm'];
 const mime=window.MediaRecorder&&cv.captureStream&&formats.find(t=>MediaRecorder.isTypeSupported(t));
 if(!mime)record.hidden=true;
 record.onclick=()=>{
    if(recorder){finishTake();return;}
    let stream;
    try{
      const chunks=[],ext=mime.includes('mp4')?'mp4':'webm';
      const name=item.slug+(sim?'-seed-'+seed:'')+'-take.'+ext;
      stream=cv.captureStream(30);
      const rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:20000000});
      rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
      rec.onstop=()=>{
        stream.getTracks().forEach(track=>track.stop());
        if(!chunks.length)return;
        const a=document.createElement('a');
        a.href=URL.createObjectURL(new Blob(chunks,{type:mime}));a.download=name;
        document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
      };
      rec.onerror=()=>{finishTake();if(active){$('error').textContent='Recording failed. Try a lower resolution.';$('error').hidden=false;}};
      rec.start(1000);recorder=rec;
      record.textContent='Save take';record.classList.add('recording');$('quality').disabled=true;
      if(sim)$('seed').disabled=true;
      timer=setTimeout(finishTake,60000);
      if(!playing)toggle();
    }catch(e){
      stream?.getTracks().forEach(track=>track.stop());finishTake();
      $('error').textContent='Recording unavailable. '+e.message;$('error').hidden=false;
    }
 };
 $('play').onclick=cv.onclick=toggle;
 $('reset').onclick=()=>{at=0;initial=false;prev=performance.now();draw()};
 $('quality').onchange=draw;
 $('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(cv.requestFullscreen)cv.requestFullscreen().catch(()=>{});};
 timeline.oninput=()=>{
    pause();initial=false;at=+timeline.value/100;
    if(!dirty){dirty=true;requestAnimationFrame(()=>{dirty=false;draw()});}
 };
 if(sim){
   $('seed').onclick=()=>{seed=(seed*731+1789)%99991;if(at>8)at=0;lastRead=-1;draw()};
   $('grow').onchange=()=>{if(!growing()&&at>=8){pause();at=8;draw()}};
   $('zoom').oninput=draw;
 }
 draw();
}
return {mount,stop,items:all,thumb};
})();
