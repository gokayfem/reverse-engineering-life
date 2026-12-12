const {fs,read,source,entries,byKey}=require('./lib.cjs'),{chromium}=require('playwright-core'),http=require('http');
const token='/'+require('crypto').randomBytes(14).toString('hex');
let current;
const server=http.createServer((req,res)=>{
 if(req.url!==token){res.writeHead(404);return res.end();}
 if(req.method==='GET'){res.setHeader('Content-Type','text/html');return res.end('<!doctype html><title>Plate</title>');}
 const stream=[];req.on('data',d=>stream.push(d));req.on('end',()=>{
    if(!current){res.writeHead(404);return res.end()}
    const buf=Buffer.concat(stream);fs.appendFileSync(current,buf);res.end('ok')
 })
});
(async()=>{await new Promise(done=>server.listen(0,'127.0.0.1',done));
const b=await chromium.launch({channel:"chrome",headless:true,args:['--disable-background-timer-throttling','--disable-renderer-backgrounding']});
try{
 let page;
 const restart=async()=>{
   if(page)await page.close();
   page=await b.newPage();await page.goto('http://127.0.0.1:'+server.address().port+token);
   await page.addScriptTag({content:read('renderer.js')});
   await page.evaluate(()=>{window.r=new StudyRenderer(document.createElement('canvas'))});
 };
 const list=process.argv.length>2?process.argv.slice(2).map(s=>byKey[s]):entries;
 let count=0;
 for(const i of list){
   let dst='plates/'+i.slug;
   if(fs.existsSync(dst+'.json') && process.argv.length===2)continue;
   if(count%23===0)await restart();
   let start=Date.now();current=dst+'.partial';
   fs.writeFileSync(current,Buffer.alloc(0));
   try{
   const run=await page.evaluate(async([src,opt,key,override])=>{
    const begin=performance.now();
    r.load(src);
    const draw=(w,t,read=false)=>r.draw(w,Math.round(w*.5625),{...opt,uLoop:1,uTime:t},read);
    draw(640,.14,true);
    let s=performance.now();
    for(let rep=0;rep<3;rep++)draw(640,.42+rep*.1,rep===2);
    const ms=(performance.now()-s)/3;
    const terrain=key.startsWith('terrain/');
    let [w,n]=ms<2.6?[1920,68]:ms<5?[1664,60]:ms<10?[1536,48]:ms<17?[1440,36]:ms<30?[1344,28]:ms<55?[1216,22]:ms<90?[1152,17]:ms<140?[1088,13]:ms<220?[1024,10]:[1024,8];
    if(terrain){
      w=ms>130?1024:ms>70?1120:1280;
      n=ms>200?7:ms>130?8:ms>85?10:ms>50?13:16
    }
    if(key.startsWith('fur/')||key==='sculpt/06'||key==='sculpt/11'||key==='materials/13'){w=896;n=Math.min(24,n)}
    if(override){w=override[0];n=override[1]}
    let chunks=[],total=0,pending=Promise.resolve(),pool=[];
    for(let j=0;j<n;j++){
      draw(w,terrain?.61+1.25*j/(n-1):j*3/n);
      pool.push(new Promise(resolve=>r.gl.canvas.toBlob(resolve,'image/jpeg',.947)));
      if(pool.length>=3||j===n-1){
        const pics=await Promise.all(pool);pool=[];
        for(const img of pics){if(!img||r.gl.isContextLost())throw Error('Lost surface');chunks.push(new Uint32Array([img.size]),img);total+=img.size;}
        let body=new Blob(chunks);chunks=[];
        await pending;pending=fetch(location.href,{method:'POST',body}).then(resp=>{if(!resp.ok)throw Error('pipe closed')});
      }
    }
    await pending;if(r.gl.getError())throw Error('GL error');
    return {w,n,ms:Math.round(ms*10)/10,compile:Math.round(s-begin),total};
   },[i.key==='terrain/18'?source(i).replaceAll('if(tube<solid)','if(false)'):source(i),i.defaults,i.key,i.exposure]);
   fs.renameSync(current,dst+'.seq');
   fs.writeFileSync(dst+'.json',JSON.stringify({...run,key:i.key,version:i.candidate.version}));
   console.log(++count,i.key,run.w,run.n,run.ms,Date.now()-start,(run.total/1e6).toFixed(1));
   }catch(err){console.log('FAILED',i.key,err.message);await restart()}
 }
}finally{await b.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)})
