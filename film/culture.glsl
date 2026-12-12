#version 300 es
precision highp float;
uniform vec4 frame,lens;
in vec2 p;
flat in vec4 col,def;
flat in vec3 opt;
out vec4 color;
float sat(float x){return clamp(x,0.,1.);}
vec3 hash(vec3 q){
  q=fract(q*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33);
  return fract((q.xxy+q.yxx)*q.zyx);
}
float noise(vec3 p){
  vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(hash(i).x,hash(i+vec3(1,0,0)).x,f.x),mix(hash(i+vec3(0,1,0)).x,hash(i+vec3(1,1,0)).x,f.x),f.y),
             mix(mix(hash(i+vec3(0,0,1)).x,hash(i+vec3(1,0,1)).x,f.x),mix(hash(i+vec3(0,1,1)).x,hash(i+1.).x,f.x),f.y),f.z);
}
float ridge(float d,float w){ return exp(-abs(d)/w); }
float fbm(vec3 q){
  float v=0.,w=.54;
  for(int i=0;i<5;i++){v+=w*noise(q);q=q.zxy*2.061+4.31;w*=.51;}
  return v;
}
// Microsomes in the cytoplasm, displaced by the organelle flow.
vec2 granules(vec2 q,float blur){
  vec2 cell=floor(q),uv=fract(q);
  vec2 ans=vec2(0.);
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
    vec2 k=vec2(i,j);
    vec3 h=hash(vec3(cell+k,3.23));
    vec2 v=uv-k-.13-h.xy*.74;
    float radius=.038+.347*h.z*h.z;
    float d=length(v)-radius;
    float a=1.-smoothstep(-blur,.02+blur,d);
    float m=dot(v,vec2(-.72,.67))/radius;
    ans+=vec2(a*.27,a*pow(max(0.,m+.26),3.)*.62+ridge(d,.023+blur)*.6)*radius/(radius+2.*blur);
  }
  return ans;
}
void main(){
 float typ=def.x,blur=opt.x,aa=opt.y;
 float t=frame.z-(frame.w<.5?8.:0.);vec3 tint=col.rgb;
 // Circle of confusion. Conserve integrated energy as the lens opens.
 if(typ<.5||typ==3.||typ>=4.){
   float d=length(p);
   float r=sqrt(1.+blur*blur);
   float edge=.27*min(blur,1.)+.20*blur+.45*aa+.046;
   if(d>r+edge)discard;
   float a=col.a*(1.-smoothstep(r-edge,r+edge,d))/(r*r);
   float clarity=1./(1.+3.*blur*blur);
   vec3 n=vec3(p/r,sqrt(max(0.,1.-d*d/(r*r))));
   float glint=max(dot(n,vec3(-.39,.56,.731)),0.);
   float wrap=max(0.,dot(n,vec3(-.51,.69,.48)));
   float rim=ridge(d/r-.84,.105);
   vec3 outc=tint*(.22+.95*wrap+.51*rim+.23*pow(n.z,4.))+
             vec3(1.,.975,.86)*pow(glint,26.)*(.46+length(tint)*.73);
   if(typ==4.)outc=tint*(.54+.65*n.z);
   outc=mix(tint*(.85+.34*ridge(d/r-.82,.105)),outc,clarity);
   if(typ==6.){
     float l=length(p/r-vec2(.083,-.06));
     float membrane=ridge(d/r-.855,.074);
     float core=1.-smoothstep(.25,.53,l);
     float m=1.1-.77*ridge(l-.52,.18);
     vec3 body=tint*(.31+.41*wrap+.19*rim)*m;
     vec3 germ=mix(tint,vec3(1.,.77,.4),.16)*1.24;
     vec3 wall=membrane*(tint*.47+.16*wrap)+vec3(.56,.62,.68)*pow(glint,20.)*.47;
     outc=mix(outc*.77,mix(body,germ,core)+wall,.71*clarity);
   }
   if(typ==5.)outc=tint*(.56+.44*wrap+.28*rim)+.046*pow(glint,24.)+.003*n.z;
   color=vec4(outc*a,a*(typ==4.?.14:.94));return;
 }
 float wide=max(.0014,aa*.7+blur*.82);
 float s=typ==2.?def.z:0.;
 vec2 q=p;
 float seed=def.w;
 vec3 loc=vec3(q,seed+t*.19);
 float rough=fbm(loc*3.1)-.49;
 float micro=noise(loc*vec3(73.,73.,2.))-.5;
 float wrinkles=(rough*.104+micro*.008)*(.43+.57*smoothstep(.12,.95,length(q)));
 // The squared thickness of a soft union of two vesicles, with a narrowing neck.
 float a=abs(q.x),ra=1.-.201*smoothstep(0.,.89,s);
 float sep=s*1.205;
 float smoothness=.50*(1.-smoothstep(.28,.94,s))+.012;
 float h=max(0.,smoothness-4.*a*sep);
 float hh=ra*ra-dot(vec2(a-sep,q.y),vec2(a-sep,q.y))+
          h*h/(4.*smoothness)-.125*(1.-smoothstep(.0,.30,s))+wrinkles;
 float dist=hh/(ra+sqrt(abs(hh))+.001);
 if(dist < -max(.035,wide*1.32))discard;
 float thick=sqrt(max(hh,.0));
 vec3 n=normalize(vec3(q.x-sep*clamp(4.*sep*q.x/smoothness,-1.,1.),q.y,thick)+.001);
 float edge=1.-smoothstep(-wide,wide,-dist);
 float rim=ridge(dist-.012,.011+wide)*.012/(wide+.012);
 float halo=ridge(dist,.057+wide)*.057/(wide+.057);
 float flick=fbm(vec3(q*11.,seed+t*.35));
 float line2=ridge(dist-.043-.016*rough,.005+wide)*.007/(.007+wide);
 float light=.28+.72*pow(abs(dot(n.xy,vec2(-.649,.76))),1.9);
 vec3 volume=vec3(.0);float al=.0;
 if(typ==2.){
   vec2 ad=vec2(fbm(loc*2.7+thick*.73),fbm(loc*3.2+8.+thick*.69))-.5;
   vec2 flow=q+.19*ad+.018*sin(9.*q.yx+t)+.026*sin(2.*q+t*1.56);
   float texture1=fbm(vec3(flow*18.,t*.22+seed));
   float body=smoothstep(.13,.88,texture1+.32*rough);
   vec2 v1=granules(flow*12.+t*.36,wide*9.);
   vec2 v2=granules((flow+.023*ad)*32.-t*.41,wide*19.);
   float mottle=(v1.y+.65*v2.y)*(.65+body*1.35);
   float gran=noise(vec3(flow*164.,seed+.2*t));
   float folds=fbm(vec3(flow*vec2(18,25),seed+t*.17+thick*.66));
   float veins=ridge(folds-.51,.022+wide)*.022/(wide+.022);
   volume=tint*(.028+.13*body*body+.24*mottle+.062*veins+.026*gran)*(.7+.38*thick);
   volume+=vec3(1.,.68,.28)*smoothstep(.64,.87,folds)*(.27+v1.y*.6);
   // The core begins to duplicate before the outer membrane closes.
   float split=smoothstep(.0,.47,s);
   vec2 core=flow-vec2(.089*sin(t*1.28),.074*cos(t*.94));
   core.x=abs(core.x)-sep-.067*split;
   core.y+=.085*split*sign(q.x);
   float radius=.309-.064*split;
   float nd=(length(core*vec2(.94,1.07))+.058*(folds-.5)-radius);
   float inside=1.-smoothstep(-.018,.012,nd);
   vec3 amber=vec3(1.,.26,.035);
   float spot=fbm(vec3(core*15.+q*5.,t*.4+2.1));
   vec3 center=amber*(.12+pow(spot,3.)*2.+.33*mottle)+vec3(.61,.30,.106)*veins*.62;
   center*=.76+gran*.58;
   center+=vec3(1.6,1.,.3)*smoothstep(.58,.85,spot+v1.y*.135);
   volume=mix(volume,center,.93*inside);
   volume+=vec3(1.,.49,.12)*(.49*ridge(nd,.017)+.17*ridge(nd,.048))*(.31+flick);
   volume+=tint*.083*pow(1.-sat(thick/ra),2.);
   al=.79+.15*inside;
 }else{
   volume=tint*(.049+.28*flick*flick);
   al=.35;
 }
 float sharp=1./(1.+blur*9.);
 vec3 surface=tint*(.22*halo+.36*line2+1.48*rim)*light*(.36+flick*1.27);
 surface+=vec3(.68,.94,1.)*pow(max(0.,dot(n,vec3(-.48,.74,.47))),23.)*.37*sharp*(.31+flick);
 surface+=vec3(.6,.87,1.)*pow(max(0.,dot(n,vec3(.69,-.697,.19))),18.)*.51*sharp;
 vec3 finalColor=mix(tint*.14,volume,sharp)*edge+surface;
 color=vec4(finalColor,edge*al+rim*.11)*col.a;
}
