const fs=require('fs'),path=require('path'),{chromium}=require("playwright-core");
const read=f=>fs.readFileSync(f,'utf8');
const entries=JSON.parse(read("snapshot.json")).items.filter(i=>i.decision==='approved');
const byKey=Object.fromEntries(entries.map(i=>[i.key,i]));
function source(i){return read(path.join('studies',i.slug+'.glsl'))}
module.exports={fs,path,read,entries,byKey,source};
