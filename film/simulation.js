// Body and gene textures ping-pong on the GPU. A second pair stores the shared
// vector scent, density and food. Fixed ticks make a seed repeatable when seeking.
class Dish {
 constructor(r){
  const gl=this.gl=r.gl,src=r.sources;
  if(!r.float)throw Error('Floating point targets unavailable. Use film playback.');
  const full='#version 300 es\nout vec2 uv; void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0.,1.);}';
  this.step=r.program(full,src.metabolism);
  this.diffuse=r.program(full,src.diffuse);
  this.deposit=r.program(src.deposit,'#version 300 es\nprecision highp float; in vec4 chemical;out vec4 value;void main(){value=chemical;}');
  this.render=r.program(src.population,src.culture);
  const pair=(w,h,count)=>Array.from({length:2},()=>{
    const fb=gl.createFramebuffer(),tex=[];
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
    for(let i=0;i<count;i++){
      let t=gl.createTexture(); tex.push(t);gl.bindTexture(gl.TEXTURE_2D,t);
      for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,count===1?gl.LINEAR:gl.NEAREST);
      gl.texImage2D(gl.TEXTURE_2D,0,count===1?gl.RGBA16F:gl.RGBA32F,w,h,0,gl.RGBA,count===1?gl.HALF_FLOAT:gl.FLOAT,null);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,t,0);
    }
    gl.drawBuffers(tex.map((_,i)=>gl.COLOR_ATTACHMENT0+i));
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error("Simulation buffer unavailable");
    return {fb,tex};
  });
  this.cells=pair(512,512,2); this.field=pair(768,432,1);
  this.tick=-1;
 }
 use(p,side){
  const gl=this.gl;
  gl.useProgram(p);
  gl.uniform1i(gl.getUniformLocation(p,'tick'),this.tick);
  gl.uniform1i(gl.getUniformLocation(p,'habitat'),this.habitat);
  gl.uniform1i(gl.getUniformLocation(p,'origin'),this.seed);
  const maps=[...this.cells[side].tex,this.field[side].tex[0]];
  ['bodies','genes','medium'].forEach((name,i)=>{
   const loc=gl.getUniformLocation(p,name);
   if(loc===null)return;
   gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,maps[i]);gl.uniform1i(loc,i);
  });
  gl.activeTexture(gl.TEXTURE0);
 }
 evolve(habitat,target,seed){
  const gl=this.gl;
  if(this.habitat!==habitat||target<this.tick||seed!==this.seed){this.tick=-1;this.habitat=habitat;this.seed=seed;}
  while(this.tick<target){
    this.tick++;
    const side=this.tick&1,old=1-side;
    gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.cells[side].fb);gl.viewport(0,0,512,512);
    this.use(this.step,old);
    const hash=Math.imul(this.tick+seed,0x5bd1e995)>>>0;
    gl.uniform2i(gl.getUniformLocation(this.step,'pairing'),(hash>>>7)&511,(hash>>>19)&511);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.field[side].fb);gl.viewport(0,0,768,432);
    this.use(this.diffuse,old);gl.drawArrays(gl.TRIANGLES,0,3);
    this.use(this.deposit,side);
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.drawArrays(gl.POINTS,0,262144);
  }
  gl.disable(gl.BLEND);
 }
 count(){
   const gl=this.gl;
   this.readback??=new Float32Array(512*512*4);
   gl.bindFramebuffer(gl.FRAMEBUFFER,this.cells[this.tick&1].fb);
   gl.readPixels(0,0,512,512,gl.RGBA,gl.FLOAT,this.readback);
   gl.bindFramebuffer(gl.FRAMEBUFFER,null);
   let count=0;
   for(let j=3;j<this.readback.length;j+=4)if(this.readback[j]>0)count++;
   return count;
 }
 draw(r){
   const gl=this.gl;
   this.use(this.render,this.tick&1);
   gl.uniform4f(gl.getUniformLocation(this.render,'camera'),...r.cam,r.h);
   gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,262144);
 }
}
