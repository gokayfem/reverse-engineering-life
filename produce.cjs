const {chromium}=require('playwright-core'),fs=require('fs'),{spawn}=require('child_process'),http=require('http');
const read=f=>fs.readFileSync('film/'+f,'utf8');
const sources=Object.fromEntries(fs.readdirSync('film').filter(n=>n.endsWith('.glsl')).map(n=>[n.split('.')[0],read(n)]));
const scenes=[0,1,2,4,3,6,5,7];
const key=require('node:crypto').randomBytes(12).toString('hex');
let pipe,frames,started;
const server=http.createServer((req,res)=>{
 if(req.url!='/'+key){res.writeHead(404);return res.end();}
 if(req.method==='GET'){res.setHeader('Content-Type','text/html');return res.end('<!doctype html><title>Exposure</title>');}
 const chunks=[];
 req.on('data',d=>chunks.push(d));
 req.on('end',()=>{
   const data=Buffer.concat(chunks);
   if(data.length!==1920*1080*4)throw Error('Bad frame');
   pipe.stdin.write(data,()=>{
     frames++;if(frames%48===0)console.log('frame',frames,'time',(Date.now()-started)/1000);
     res.end('ok')
   });
 });
});
(async()=>{
 await new Promise(done=>server.listen(0,'127.0.0.1',done));
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await b.newPage();page.on('console',m=>{if(m.type()==='error')console.log(m.text())});
  await page.goto('http://127.0.0.1:'+server.address().port+'/'+key);
  for(const f of ['engine.js','simulation.js','scenes.js'])await page.addScriptTag({content:read(f)});
  await page.evaluate(src=>{window.r=new LifeRenderer(document.createElement('canvas'),src)},sources);
  for(const [index,scene] of scenes.entries()){
   if(process.argv.length>2&&!process.argv.slice(2).includes(String(index+1)))continue;
   console.log('Scene',index+1);
   started=Date.now();frames=0;
   pipe=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','24','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','5','-preset','fast','-crf','14','-g','48','-keyint_min','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','cut/shot-0'+(index+1)+'.mp4'],{stdio:['pipe','ignore','inherit']});
   const finished=new Promise((ok,fail)=>pipe.on('exit',c=>c?fail(Error('ffmpeg '+c)):ok()));
   await page.evaluate(async id=>{
     const out=document.createElement('canvas');out.width=1920;out.height=1080;
     const ctx=out.getContext('2d',{alpha:false,willReadFrequently:true});
     ctx.imageSmoothingQuality='high';
     const samples=id===0?4:id===6||id===5||id===1?2:1;
     const height=id===0?1080:1440;
     const smooth=(a,b,x)=>{let v=Math.max(0,Math.min(1,(x-a)/(b-a)));return v*v*(3-2*v)};
     for(let i=0;i<(id===7?96:192);i++){
       if(id===7){
         ctx.globalAlpha=1;ctx.fillStyle='#020405';ctx.fillRect(0,0,1920,1080);
         ctx.globalAlpha=smooth(0,21,i)*(1-smooth(69,93,i));
         ctx.font='400 48px "Helvetica Neue",sans-serif';
         ctx.letterSpacing=(10+1.4*i/96)+'px';ctx.textAlign='center';ctx.textBaseline='middle';
         ctx.fillStyle='#f2f2eb';ctx.fillText('REVERSE ENGINEERING LIFE',965,540);
       }else{
         for(let j=0;j<samples;j++){
           const t=(i+(j+.5)/samples*(id===0?.65:1))/24;
           r.draw(id,t,height*16/9,height);
           if(r.gl.getError())throw Error('WebGL draw failed');
           ctx.globalAlpha=1/(1+j);
           ctx.drawImage(r.canvas,0,0,1920,1080);
         }
       }
       const frame=ctx.getImageData(0,0,1920,1080);
       const response=await fetch(location.href,{method:'POST',body:frame.data.buffer});
       if(!response.ok)throw Error('Failed to pipe frame '+i);
     }
   },scene);
   pipe.stdin.end();await finished;
  }
 }finally{await b.close();server.close();pipe?.stdin?.end()}
})().catch(e=>{console.error(e);process.exit(1)})
