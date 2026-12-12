// Reverse Engineering Life • offline and realtime WebGL 2 renderer
// Coordinates are in half-frame heights. Positive z is towards the lens.
class LifeRenderer {
  constructor(canvas, sources) {
    this.canvas=canvas;
    const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true,depth:false});
    if(!gl) throw Error('WebGL 2 is unavailable. Play the film instead.');
    this.float=!!gl.getExtension("EXT_color_buffer_float");
    this.sources=sources;
    const program=(vert,frag)=>{
      const p=gl.createProgram();
      for (const [type,code] of [[gl.VERTEX_SHADER,vert],[gl.FRAGMENT_SHADER,frag]]){
        const sh=gl.createShader(type);
        gl.shaderSource(sh,code); gl.compileShader(sh);
        if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
        gl.attachShader(p,sh);gl.deleteShader(sh);
      }
      gl.linkProgram(p);
      if(!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
      return p;
    };
    const full='#version 300 es\nout vec2 uv; void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0.,1.);}';
    this.program=program;this.bg=program(full,sources.medium);
    this.subject=program(sources.lens,sources.culture);
    this.post=program(full,sources.emulsion);
    this.fbo=gl.createFramebuffer(); this.tex=gl.createTexture();
    this.buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);
    this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);
    for(let i=0;i<3;i++){
      gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,4,gl.FLOAT,false,48,16*i);gl.vertexAttribDivisor(i,1);
    }
    gl.bindVertexArray(null);
    this.objects=new Float32Array(12*262144);
    this.ordered=new Float32Array(this.objects.length);
    this.bucket=new Int32Array(4096);
    this.scene=-1;
  }
  add(x,y,z,r,red,green,blue,a,kind=0,angle=0,stretch=1,seed=0){
    if(a<.0005||r<.000001||Math.abs(x)>2.16+2*r||Math.abs(y)>1.4+2*r)return;
    const q=this.objects;
    let i=this.n;
    q[i++]=x;q[i++]=y;q[i++]=z;q[i++]=r;
    q[i++]=red;q[i++]=green;q[i++]=blue;q[i++]=a;
    q[i++]=kind;q[i++]=angle;q[i++]=stretch;q[i++]=seed;
    this.n=i;
  }
  // Stable back-to-front sort, including the interior of translucent colonies.
  sort(){
    const b=this.bucket,d=this.objects,o=this.ordered;
    if(this.n>o.length)throw Error('Particle budget exceeded');
    b.fill(0);
    for(let i=0;i<this.n;i+=12)b[Math.max(0,Math.min(4095,2048+d[i+2]*512|0))]++;
    let n=0;
    for(let k=0;k<b.length;k++){const a=b[k]; b[k]=n; n+=12*a}
    for(let i=0;i<this.n;i+=12){
      const k=Math.max(0,Math.min(4095,2048+d[i+2]*512|0)),j=b[k];b[k]+=12;
      for(let m=0;m<12;m++)o[j+m]=d[i+m];
    }
  }
  draw(scene,t,w,h) {
    const gl=this.gl;
    if(gl.isContextLost())throw Error("Graphics context lost. Reload to retry.");
    if(scene!==this.scene){this.shot=lifeScenes[scene]();this.scene=scene;}
    this.cam=null;this.n=0;this.focus=0;this.aperture=.066;this.power=1;this.bloom=.28;this.perspective=.14;
    this.shot(this,t);
    this.sort();
    if(this.cam){
      this.cam[2]*=this.zoom||1;
      this.dish??=new Dish(this);
      this.dish.evolve(scene,this.stepTime,this.seed??42);
      gl.viewport(0,0,w,h);
    }
    if(this.w!==w||this.h!==h){
      this.canvas.width=this.w=w; this.canvas.height=this.h=h;
      gl.viewport(0,0,w,h);
      gl.bindTexture(gl.TEXTURE_2D,this.tex);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D,0,this.float?gl.RGBA16F:gl.RGBA,w,h,0,gl.RGBA,this.float?gl.HALF_FLOAT:gl.UNSIGNED_BYTE,null);
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.tex,0);
      if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('No render target');
    }
    const use=(p)=>{
      gl.useProgram(p);
      gl.uniform4f(gl.getUniformLocation(p,'frame'),w,h,t,scene);
      gl.uniform4f(gl.getUniformLocation(p,'lens'),this.focus,this.aperture,this.perspective,this.power);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.fbo);gl.bindTexture(gl.TEXTURE_2D,null);
    gl.disable(gl.BLEND);use(this.bg);
    if(this.cam){
      gl.bindTexture(gl.TEXTURE_2D,this.dish.field[this.dish.tick&1].tex[0]);
      gl.uniform3f(gl.getUniformLocation(this.bg,'camera'),...this.cam);
    }else {
      if(!this.blank){
        this.blank=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.blank);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
      }else gl.bindTexture(gl.TEXTURE_2D,this.blank);
    }
    gl.drawArrays(gl.TRIANGLES,0,3);
    use(this.subject);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    gl.bindVertexArray(this.vao);
    gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);
    gl.bufferData(gl.ARRAY_BUFFER,this.ordered.subarray(0,this.n),gl.STREAM_DRAW);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,this.n/12);
    gl.bindVertexArray(null);if(this.cam)this.dish.draw(this);gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.bindTexture(gl.TEXTURE_2D,this.tex);gl.generateMipmap(gl.TEXTURE_2D);
    use(this.post);gl.uniform1f(gl.getUniformLocation(this.post,'bloom'),this.bloom);
    gl.drawArrays(gl.TRIANGLES,0,3);
  }
  close(){this.gl.getExtension('WEBGL_lose_context')?.loseContext()}
}
