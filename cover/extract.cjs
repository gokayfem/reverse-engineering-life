const {execFileSync}=require('node:child_process');
const fs=require('node:fs');
const picks=require('./picks.json'),reel=require('../reel.json');
const movie='../release/life/reverse-engineering-life-10min.mp4';
const cuts=picks.map(([frame,name,category],i)=>{
 const id=String(i+1).padStart(2,'0'),s=Math.floor(frame/24);
 const time=[Math.floor(s/60),s%60,frame%24].map(n=>String(n).padStart(2,'0')).join(':');
 const item=reel.find(c=>frame>=c.start&&frame<c.end);
 if(frame<item.start+item.span*.5||frame>=item.end-item.endspan*.5)throw Error('transition '+frame);
 const file=id+'-'+name.toLowerCase().replace(/ /g,'-');
 return {id,frame,name,category,time,file,study:item.kind==3?'':item.key.replace('shot/','life/')};
});
if(new Set(cuts.map(c=>c.frame)).size!==20)throw Error('duplicates');
fs.mkdirSync('../web/covers',{recursive:true});
fs.mkdirSync('archive',{recursive:true});
for(const {file,frame,id,time} of cuts){
 // Exact seek by frame index on the 24 fps CFR master. Preserve source dimensions and color matrix.
 const jpg='../web/covers/'+id+'.jpg';
 execFileSync('ffmpeg',['-loglevel','error','-nostdin','-y','-ss',(frame/24).toFixed(7),'-threads','4','-i',movie,'-an','-frames:v','1','-vf','scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=full','-pix_fmt','yuvj444p','-q:v','1',jpg]);
 execFileSync('ffmpeg',['-loglevel','error','-nostdin','-y','-i',jpg,'-frames:v','1','-vf','scale=640:360:flags=lanczos','-pix_fmt','yuvj420p','-q:v','2','../web/covers/'+id+'-sm.jpg']);
 fs.copyFileSync(jpg,'archive/'+file+'.jpg');
 console.log(id,time,fs.statSync(jpg).size,file)
}
fs.writeFileSync('archive/cuts.json',JSON.stringify(cuts,null,2));
