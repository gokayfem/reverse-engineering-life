const fs=require('node:fs'),http=require('node:http'),{chromium}=require('playwright-core');
const entry=require('./study.json');
const version=entry.candidate.version;
if(version!=='d433106baa4e3f24'||entry.decision!=='approved')throw Error('expected approved shader');
const src=fs.readFileSync(entry.slug+'.glsl','utf8');
const read=f=>fs.readFileSync(f,'utf8');
const width=7680,height=4320;
const file=fs.openSync('sampling.rgba','w');
const path='/'+require('node:crypto').randomBytes(18).toString('hex');
let off=0;
const server=http.createServer((req,res)=>{
 if(req.url!==path){res.writeHead(404);res.end();return}
 if(req.method==='GET'){res.setHeader('Content-Type','text/html');res.end('<!DOCTYPE html><title>Rain</title>');return;}
 req.on('data',b=>{off+=fs.writeSync(file,b)});req.on('end',()=>res.end('ok'))
});
(async()=>{
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 const b=await chromium.launch({headless:true,channel:'chrome'});
 try{
  const page=await b.newPage();
  await page.goto('http://127.0.0.1:'+server.address().port+path);
  await page.addScriptTag({content:read('renderer.js').replace('gl.drawArrays(gl.TRIANGLES, 0, 3);',`
      gl.enable(gl.SCISSOR_TEST);
      for(let y=0;y<height;y+=240){
        gl.scissor(0,y,width,Math.min(height-y,240));
        gl.drawArrays(gl.TRIANGLES,0,3);
        gl.readPixels(0,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
        if(gl.isContextLost())throw Error('surface lost');
      }
      gl.disable(gl.SCISSOR_TEST);`)});
  await page.addScriptTag({content:read('title.js')});
  console.log(await page.evaluate(async ([src,opt,w,h,defaults])=>{
   const renderer=new StudyRenderer(document.createElement('canvas'));
   const gl=renderer.gl;
   renderer.load(src);
   renderer.draw(w,h,{...defaults,uTime:opt.time,uLightMode:0,uCamMode:0});
   if(gl.drawingBufferWidth!==w||gl.drawingBufferHeight!==h||gl.getError())throw Error('invalid framebuffer');
   const out=document.createElement('canvas');out.width=w;out.height=h;
   const ctx=out.getContext('2d',{alpha:false,willReadFrequently:true,colorSpace:'srgb'});
   ctx.drawImage(gl.canvas,0,0);
   ctx.scale(w/1920,w/1920);
   ctx.textRendering='geometricPrecision';
   await document.fonts.ready;
   await typeset(ctx,opt);
   for(let y=0;y<h;y+=180){
     const strip=ctx.getImageData(0,y,w,Math.min(180,h-y));
     const response=await fetch(location.href,{method:'POST',body:strip.data.buffer});
     if(!response.ok)throw Error('stream');
   }
   return {width:out.width,height:out.height,font:ctx.font,textRendering:ctx.textRendering};
  },[src,require('./final.json')[0],width,height,entry.defaults]));
  if(off!==width*height*4)throw Error('short read');
  fs.renameSync('sampling.rgba','pond.rgba');
 }finally{fs.closeSync(file);server.close();await b.close()}
})().catch(e=>{console.error(e);server.close();process.exit(1)})
