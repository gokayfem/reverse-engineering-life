#version 300 es
precision highp float;
uniform vec4 frame,lens;
uniform highp sampler2D field;
uniform vec3 camera;
in vec2 uv;
out vec4 color;
float noise2(vec2 x) {
  vec2 a=floor(x),f=fract(x); f=f*f*(3.-2.*f);
  vec4 u;
  // Smooth interpolated lattice
  vec4 n=vec4(dot(a,vec2(1,57)))+vec4(0.,1.,57.,58.);
  u=fract(sin(mod(n,628.31853))*827.5);
  return mix(mix(u.x,u.y,f.x),mix(u.z,u.w,f.x),f.y);
}
void main(){
  vec2 q=(uv*2.-1.)*vec2(frame.x/frame.y,1.);
  float t=frame.z-(frame.w<.5?8.:0.); int scene=int(frame.w);
  vec2 f=q+vec2(.17,.05)*t;
  float fog=0.,d=.53;
  for(int i=0;i<6;i++){
    fog+=d*noise2(f);
    f=mat2(1.59,1.24,-1.24,1.59)*f+vec2(.3,.2)*t;
    d*=.47;
  }
  float glow=exp(-1.4*length(q+vec2(1.05, -1.1)))*(1.2+fog*1.8);
  float glow2=exp(-1.8*length(q-vec2(1.5,-.57)));
  vec3 water=vec3(.016,.094,.127),warm=vec3(.059,.035,.026);
  if(scene<=1){float a=smoothstep(-1.7,0.,t);water=mix(water,vec3(.044,.157,.16),a);warm*=1.+a;}
  if(scene==2)water=vec3(.032,.080,.16);
  if(scene==3){water=vec3(.09,.053,.027);warm=vec3(.033,.14,.105);}
  if(scene==4)water=vec3(.032,.032,.047);
  if(scene==5)water=vec3(.023,.076,.085);
  color=vec4(vec3(.001,.0025,.004)+water*(.092*fog*fog+glow*.49)+warm*glow2*(.22+fog*.46),1.);
  if((scene>=2&&scene<=4)||scene==6){
    vec2 loc=(camera.xy+q*216./camera.z)/vec2(768.,432.);
    vec4 f=texture(field,loc);
    float h=atan(f.y,f.x+.000001)/6.2831853;
    vec3 c=.5+.5*cos(6.2831853*(vec3(.0,.67,.33)+h+.07));
    vec3 dye=.026+pow(max(vec3(.00001),c),vec3(2.4));
    color.rgb*=.32;
    if(scene==3)dye=mix(vec3(.016,.47,.39),vec3(.87,.259,.038),smoothstep(-.54,.54,-sin(6.283*h)));
    color.rgb+=dye*max(0.,f.b)*(scene==3?.044:.028);
    if(scene==6)color.rgb=color.rgb*.28+dye*max(0.,f.b)*.021;
    if(scene==4)color.rgb=vec3(.80,.792,.741)*(.98+.13*fog)*exp(-(1.3-dye*.55)*max(0.,f.b)*.66);
  }
}
