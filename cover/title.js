async function typeset(ctx,opt){
 const sizes=opt.sizes,tracking=opt.tracking,locations=opt.lines;
 ctx.textBaseline="alphabetic";ctx.fillStyle="#ffffff";ctx.textAlign='left';
 ctx.fontKerning='normal';
 for(let i=0;i<locations.length;i++){
   const [line,x,top]=locations[i], size=sizes[i];
   ctx.font=(opt.font||'700 SIZEpx "Helvetica Neue"').replace('SIZE',size);
   ctx.letterSpacing=tracking[i]+'px';
   const m=ctx.measureText('H');
   const width=ctx.measureText(line).width;
   ctx.shadowBlur=(opt.soft??12)*ctx.getTransform().a;
   ctx.shadowOffsetY=2*ctx.getTransform().a;
   ctx.shadowColor='rgba(0,7,10,'+(opt.opacity??.54)+')';
   ctx.fillText(line,x<0?(1920-width+tracking[i])/2:x,top+m.actualBoundingBoxAscent);
 }
}
