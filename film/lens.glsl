#version 300 es
precision highp float;
layout(location=0) in vec4 place;
layout(location=1) in vec4 signal;
layout(location=2) in vec4 shape;
uniform vec4 frame,lens;
out vec2 p;
flat out vec4 col,def;
flat out vec3 opt;
void main(){
  vec2 corner=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
  float zoom=1./max(.5,1.-lens.z*place.z);
  float blur=abs(place.z-lens.x)*lens.y;
  float radius=place.w;
  float aa=1.8/frame.y/zoom;
  float coc=sqrt(blur*blur+aa*aa*.33);
  float typ=shape.x;
  float rx=(typ==2.?2.7:typ==3.?shape.z:1.);
  vec2 size=vec2(rx,1.);
  float pad=typ==2.?0.16:typ==1.?0.18:0.04;
  vec2 xy=corner*(size*radius+radius*pad+1.6*coc+aa);
  p=xy/radius;
  if(typ==3.)p.x/=rx;
  float a=shape.y,c=cos(a),s=sin(a);
  vec2 pos=zoom*(place.xy+mat2(c,s,-s,c)*xy);
  gl_Position=vec4(pos.x*frame.y/frame.x,pos.y,0.,1.);
  col=signal;
  def=shape;
  opt=vec3(coc/radius,aa/radius,place.z);
}
