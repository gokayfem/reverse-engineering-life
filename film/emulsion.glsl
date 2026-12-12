#version 300 es
precision highp float;
uniform vec4 frame,lens;
uniform sampler2D plate;
uniform float bloom;
in vec2 uv;
out vec4 color;
float grain(vec2 p){
 vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
vec3 scatter(float lod){
  vec2 d=exp2(lod)/frame.xy*.68;
  return .25*(textureLod(plate,uv+d,lod).rgb+textureLod(plate,uv-d,lod).rgb+
             textureLod(plate,uv+vec2(-d.x,d.y),lod).rgb+textureLod(plate,uv+vec2(d.x,-d.y),lod).rgb);
}
void main(){
  vec2 u=uv-.5;
  vec2 fr=u*dot(u,u)*.0034;
  vec3 c=vec3(texture(plate,uv+fr).r,texture(plate,uv).g,texture(plate,uv-fr).b);
  float shift=log2(frame.y/1080.);
  vec3 halo=.4*scatter(2.3+shift)+.34*scatter(4.4+shift)+.36*scatter(6.3+shift);
  c=(c+bloom*halo)*lens.w;
  c*=1.-1.85*dot(u,u);
  vec3 film=clamp(c*(2.51*c+.032)/(c*(2.43*c+.59)+.14),0.,1.);
  film=pow(film,vec3(.46));
  float g=grain(gl_FragCoord.xy+floor(frame.z*24.*7.)*.731)-.5;
  film+=.021*g+vec3(.006,.007,.011);
  color=vec4(film,1.);
}
