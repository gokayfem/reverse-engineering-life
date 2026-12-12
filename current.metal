// Reverse Engineering Life / Metal 3
// Every join has two independent clocks. Coordinates are in frame heights.
#include <metal_stdlib>
using namespace metal;
struct Params {float4 g,a,b,style,move;};
struct Pixel {float4 pos [[position]];};
struct Spark {float4 pos [[position]]; float size [[point_size]];float3 radiance;};
constant float PI=3.141592654f;
constant float2 ar=float2(1.77777778,1.);
constexpr sampler glass(coord::normalized, address::mirrored_repeat, filter::linear);
vertex Pixel screen(uint i [[vertex_id]]){
 float2 uv=float2((i<<1)&2,i&2);
 return {float4(uv*2.-1.,0.,1.)};
}
float Y(float3 c){return dot(c,float3(.2126,.7152,.0722));}
float hash(float2 p){
 float3 b=fract(p.xyx*float3(.1031,.103,.0973));
 b+=dot(b,b.yzx+33.33);
 return fract((b.x+b.y)*b.z);
}
float2 hash2(float2 p){
 float3 b=fract(p.xyx*float3(.1031,.103,.0973));
 b+=dot(b,b.yzx+33.33);
 return fract((b.xx+b.yz)*b.zy);
}
float noise(float2 p){
 float2 k=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(k),hash(k+float2(1,0)),f.x),mix(hash(k+float2(0,1)),hash(k+1.),f.x),f.y);
}
float2 rot(float2 q,float a){float c=cos(a),s=sin(a);return float2(q.x*c-q.y*s,q.y*c+q.x*s);}
float cloud(float2 p){
 float a=.55*noise(p);p=rot(p,1.21)*2.15+5.2;
 a+=.26*noise(p);p=rot(p,-.9)*2.2+3.5;
 a+=.13*noise(p);return a+.06*noise(p*2.3);
}
float gauss(float x){return exp(-x*x);}
float3 film(texture2d<float> A,texture2d<float> A1,float2 u,float time){
 float3 c=A.sample(glass,u).rgb;
 return time<.0001?c:mix(c,A1.sample(glass,u).rgb,time);
}
struct Nucleus {float2 d,id;float r,wall;};
Nucleus cells(float2 p,float ph){
 float2 q=fract(p),k=floor(p),delta=0.,id=0.;
 float a=10.,b=10.;
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
   float2 t=float2(x,y),key=k+t;
   float2 d=t+.5+.392*sin(hash2(key)*6.283185+ph)-q;
   float r=dot(d,d);
   if(r<a){b=a;a=r;delta=d;id=key;}
   else b=min(b,r);
 }
 return {delta,id,sqrt(a),sqrt(b)-sqrt(a)};
}
// Fold the sampled pigments into curved lamellae or nested droplets.
// No point of the source silhouette survives this remapping.
float3 tissue(texture2d<float> A,texture2d<float> A1,float2 p,float4 a){
 float seed=a.z;
 float2 rand=hash2(float2(seed,3.));
 float ph=a.x*1.55+rand.y*6.;
 float2 q=rot(p,rand.x*5.+.12*ph)*(1.1+rand.y*1.35)+rand*2.;
 float2 warp=float2(cloud(q*1.87+ph*.19),cloud(q.yx*1.95-ph*.16))-.5;
 q+=warp*.27;
 float f=cloud(q*5.8+ph*.12);
 float2 h=q+.08*sin(q.yx*4.+ph+f*1.71);
 float3 cold=mix(float3(.19,.72,.88),float3(.54,.4,.89),rand.y);
 float3 hot=mix(float3(1.,.38,.13),float3(1.,.83,.42),rand.x);
 float2 uv=.52+.13*sin((float2(6.4,4.)*h+warp*5.)+ph*.4+rand*40.);
 float3 dye=film(A,A1,uv,a.y);
 float y=Y(dye);
 float grain=noise(h*156.+warp*5.3);
 float3 light=float3(1.,.92,.71);
 if(fmod(seed,3.)<.5){
   float scale=1.86+2.45*rand.y;
   Nucleus d=cells(h*scale,ph*.83);
   float m=hash(d.id);
   float r=d.r+.027*(grain-.5);
   float wall=d.wall;
   float z=sqrt(saturate(1.-4.*r*r));
   float3 normal=normalize(float3(d.d*1.75,max(.04,z)));
   float spec=pow(saturate(dot(normal,float3(.48,.55,.683))),32.);
   float3 col=mix(cold,hot,m*m);
   float2 rel=d.d+float2(.115,-.088)*sin(ph+m);
   float bio=length(rel)+.048*sin(atan2(rel.y,rel.x)*5.+ph)*sin(m*124.);
   float nuc=gauss((bio-.11-.03*m)*70.)+.36*(1.-smoothstep(.1,.145,bio));
   float dots=gauss((noise((h+warp*.023)*65.)-.925)*15.)+.8*gauss((noise(h*125.)-.9)*18.);
   float edge=.68*gauss((wall-.042)*33.)+.38*gauss((wall-.089)*18.)+.19*gauss(wall*5.);
   float3 base=(col*.28+.9*dye)*(.28+y*.25)*(.65+grain*.54);
   float3 c=base+col*(.37*nuc+.32*dots+.087+edge)*(.27+f*1.17)+light*spec*.49;
   c+=col*.32*gauss((r-.43)*55.)*(.33+f)*smoothstep(.01,.14,wall);
   return c*(.61+.46*f)+edge*light*(.15+.23*y)+.04*cold*f;
 }
 if(fmod(seed,3.)<1.5){
   // Vesicles suspended in an optically dense medium.
   float3 outc=(.3+.75*f)*(.07*dye+.055*cold);
   for(int j=0;j<3;j++){
      float freq=(1.36+rand.y*1.85)*pow(2.8,float(j));
      float2 pos=(q-.212*warp)*freq+float2(.26,-.23)*ph+float(j)*41.;
      Nucleus site=cells(pos,.51*ph);
      float m=hash(site.id);
      float rad=.14+.26*m;
      float z=site.r/rad;
      float2 norm=site.d/rad;
      float lens=sqrt(saturate(1.-z*z));
      float3 col=mix(cold,hot,m);
      float fres=pow(1.-lens,3.);
      float side=dot(norm,float2(-.82,.48));
      float3 spec=light*(gauss(length(norm-float2(.54,-.49))*8.)+.42*gauss(length(norm-float2(.69,-.25))*15.));
      float caustic=gauss((z-.83)*12.)*pow(max(.001,side),3.)*.86;
      float density=.11+.24*grain+.46*y;
      float3 inner=(.23*col+.43*dye)*density+.35*fres*col+.41*col*caustic+spec*.66;
      inner+=.14*col*gauss((z-.57+.1*f)*51.);
      float3 edge=gauss((z-.992)*(37.-float(j)*9.))*(.24+.67*abs(side))*mix(col,light,.46);
      float weight=(1.-.26*float(j));
      outc=mix(outc,inner+outc*.38,weight*(1.-smoothstep(.91,1.02,z)))+weight*edge;
   }
   return outc+.045*grain;
 }
 float phi=(h.y*2.5+sin(h.x*2.8+.61*ph)*.85+.97*f+.23*y)*4.9;
 float w=sin(phi);float s=.5+.5*cos(phi*.63+rand.y*3.);
 float3 col=mix(hot,cold,s);
 float3 interference=.55+.45*cos(float3(.12,2.2,4.3)+phi*.93+grain*.13);
 float strata=.43+.57*pow(max(.0,cos(phi*5.4+f*2.)),8.);
 float ridges=.73*gauss((w-.1)*9.)+.21*gauss((w-.41)*11.)+.51*gauss(w*2.15);
 float filaments=gauss((noise(h*116.+warp*3.)-.87)*24.);
 float3 c=(col*.64+interference*.42+dye*.38)*(.11+strata*.32+ridges*.61)*(.27+y+f*.47);
 c+=light*(filaments*.24+gauss((w-.11)*36.)*.48)*f;
 return c;
}
float3 study(texture2d<float> A,texture2d<float> A1,float2 q,float4 a,float travel,float look){
 if(a.w>2.5)return tissue(A,A1,q,a);
 float z=abs(travel)*(travel<0.?1.-a.x:a.x);
 float2 pivot=(hash2(float2(a.z,42.))-.5)*float2(.52,.39);
 float2 uv=.5+(q*(1.-z)+pivot*z)/ar;
 float3 c=film(A,A1,uv,a.y);
 if(look==1.){
   float2 dx=float2(.00085,0),dy=float2(.0,.0015);
   float3 low=(A.sample(glass,uv-dx).rgb+A.sample(glass,uv+dx).rgb+A.sample(glass,uv-dy).rgb+A.sample(glass,uv+dy).rgb)*.25;
   c+=.18*(A.sample(glass,uv).rgb-low);
 }
 return max(c,0.);
}
float3 join(constant Params& p,texture2d<float> A,texture2d<float> A1,texture2d<float> B,texture2d<float> B1,float2 q){
 int op=int(p.style.x);
 float t=p.g.w,u=smoothstep(0.,1.,t),pulse=sin(PI*t),e=pulse*pulse;
 float seed=p.b.z;
 float2 ran=hash2(float2(seed,2.));
 float signum=ran.x<.5?1.:-1.;
 float2 pivot=(ran-.5)*float2(.33,.19);
 float2 d=q-pivot;
 float r=length(d),a=atan2(d.y,d.x);
 float2 n=d/max(r,.00001);
 float2 ca=q,cb=q;
 float front=.5,soft=.43,edge=0.,spark=0.,sink=0.,halo=0.;
 float3 warm=float3(1.,.67,.34),ice=float3(.48,.84,1.);
 float3 tint=mix(ice,warm,ran.y);
 bool lum=false;
 if(op=='H'){
    float slope=(ran.x-.5)*.33;
    float mist=cloud(q*float2(1.8,6.2)+float2(.21*t,ran.y*50.));
    front=.5+.39*signum*(q.y+q.x*slope)+.28*(mist-.5);
    soft=.39;
    halo=.052;
 }else if(op=='L'){
    lum=true;
    front=.5+.28*(rot(q,ran.x*6.).x)+.15*(cloud(d*3.+seed)-.5);
    soft=.215;halo=.038;
 }else if(op=='R'||op=='J'){
    if(op=='J'){
       // Centre the highlight of the bearing on the polished cap of the joint.
       float2 crown=float2(.202,-.049);
       float2 center=mix(float2(.0,-.078),crown,u);
       d=q-center;r=length(d);n=d/max(.0001,r);
       ca=float2(0.,-.078)+rot(d,.28*e)*(1.-.41*e);
       cb=crown+rot(d,-.17*e)*(1.-.8*e);
       front=.112+.79*r;soft=.155;
       float w=r-1.16*(t-.09);
       edge=.53*gauss(w*124.)+.18*gauss((w+.046)*65.);
       halo=.06;tint=ice;
    }else{
       float w=r-1.38*t+.178;
       float oscillation=sin(w*78.)*.018*gauss(w*4.5)+.057*gauss(w*17.);
       float2 shift=n*oscillation*e;
       ca-=shift+.23*d*e;cb+=shift-.052*d*e;
       front=.115+.746*r+.025*sin(6.*a+t*7.);soft=.172;
       edge=.46*gauss(w*99.)+.14*gauss((w+.086)*65.)+.074*gauss((w+.169)*43.);
    }
 }else if(op=='P'){
    float angle=a+signum*u*1.7;
    float ring=r*cos(fmod(angle+20.*PI,PI*.25)-PI*.125);
    front=ring*.83+.12;soft=.108;
    ca=pivot+rot(d,.16*e*signum)*(1.-e*.31);
    cb=pivot+rot(d,-.14*e*signum)*(1.-e*.2);
    edge=(.22+.12*cos(angle*8.))*gauss((front-t)*68.);
    sink=.16;
 }else if(op=='S'){
    float s=signum*(.31+.88*exp(-r*2.7));
    ca=pivot+rot(d,s*e*t*1.6)*(1.-.33*e);
    cb=pivot+rot(d,-s*e*(1.-t)*1.6)*(1.-.23*e);
    float curl=3.*a+signum*(log(r+.023)*6.-t*7.);
    front=.265+r*.41+.14*sin(curl);
    soft=.18;edge=.105*gauss((front-t)*29.);sink=.16;
 }else if(op=='D'){
    float s=.91+.08*ran.x;
    ca=pivot+d*(1.-s*pow(t,2.45));
    cb=pivot+d*(1.+1.44*pow(1.-t,3.));
    front=.27+.45*r;soft=.21;
    edge=.11*gauss((front-t)*22.);
    halo=.071;
 }else if(op=='F'){
    float2 coord=rot(q,ran.y*5.)*2.9+ran*30.;
    float2 flow=float2(cloud(coord+u*.64),cloud(coord.yx+.47-u*.75))-.5;
    float w=cloud(coord*1.75+flow*2.7+u*.22);
    front=.48+.36*signum*q.x+.51*flow.x+.32*(w-.47);
    float2 shift=float2(flow.y,-flow.x)*(.24+.14*w)*e;
    ca-=shift*t;cb+=shift*(1.-t);
    soft=.176;
    edge=.24*gauss((front-t)*48.)*(.21+.94*w);
 }else if(op=='W'){
    // Alternating warp and weft. Threads catch a glint as they lift.
    float2 cloth=rot(q,(ran.y-.5)*.74)*float2(58.,74.);
    float2 strand=floor(cloth);
    float2 over=fract(cloth);
    float dir=fmod(abs(strand.y),2.)*2.-1.;
    float height=sin(over.y*PI);
    float weft=.5+signum*q.x*.51+dir*.092+.083*hash(strand.yy);
    float warp=.5+q.y*.73+.19*(hash(strand.xx)-.5);
    front=mix(weft,warp,.42+.39*cos(cloth.x*PI)*cos(cloth.y*PI));
    soft=.126;
    ca.x-=e*dir*.079*t*height;
    cb.y+=e*.086*(1.-t)*sin(PI*cloth.x);
    edge=.25*gauss((front-t)*21.)*height;
    sink=.09;
 }else if(op=='C'||op=='K'||op=='B'){
    bool rock=op=='K',bloom=op=='B';
    float freq=rock?5.3:(bloom?4.6:10.8+ran.x*6.);
    float2 coord=d*freq+ran*53.;
    if(!rock)coord+=.22*sin(coord.yx*1.6+u*3.);
    Nucleus c=cells(coord,rock?0.:.57*u);
    float h=hash(c.id+.32);
    float offset=.32*signum*q.x+.36*(h-.5);
    if(rock){
       front=.5+offset+.084*c.d.y;
       float j=smoothstep(front-.22,front+.23,t);
       ca+=(c.d-rot(c.d,h*2.2)*.32)*e*j/freq;
       cb-=(c.d+.19)*e*(1.-j)/freq;
       edge=.42*gauss(c.wall*49.)*gauss((front-t)*5.7)+.15*gauss((front-t)*32.);
       soft=.083;
    }else{
       front=.17+.61*c.r+.37*(h-.51)+.23*r;
       float w=front-t;
       float2 refract=c.d*gauss(w*6.)*.76/freq*e;
       ca+=refract;
       cb-=refract;
       edge=(.23+.2*h)*gauss(w*46.)+.11*gauss((w+.047)*41.)+.16*gauss(c.wall*19.);
       soft=.138;
       if(bloom)sink=.35;
    }
 }else if(op=='N'){
    float2 f=float2(cloud(d*3.1+ran*10.-t*.2),cloud(d.yx*2.7+t*.3))-.5;
    float2 swirl=float2(-d.y,d.x)*.14+f*.3;
    ca+=swirl*e*t;cb-=swirl*e*(1.-t);
    front=.26+.31*r+.51*f.y;soft=.22;
    sink=.74;
 }
 float3 x=study(A,A1,ca,p.a,p.move.x,p.style.z);
 float3 y=study(B,B1,cb,p.b,p.move.y,p.style.w);
 if(op=='D'){
    float3 bx=x,by=y;
    for(int j=1;j<7;j++){
       float2 step=d*(float(j)*.029*e);
       bx+=study(A,A1,ca+step,p.a,p.move.x,p.style.z);
       by+=study(B,B1,cb-step,p.b,p.move.y,p.style.w);
    }
    x=mix(x,bx/7.,e);y=mix(y,by/7.,e);
 }
 float light=Y(x)+Y(y);
 if(lum){
   front+=.28*(Y(x)-Y(y));
   edge=.12*gauss((front-t)*21.)*(.34+light);
 }
 front=clamp(front,.079,.921);
 float k=smoothstep(front-soft,front+soft,t);
 k=mix(u,k,smoothstep(0.,.29,min(t,1.-t)));
 float3 rgb=mix(x,y,k);
 rgb*=1.-sink*e*e;
 rgb+=e*(tint*edge*(.26+.62*light)+halo*(.25+light)*tint*gauss((front-t)*7.));
 return rgb;
}
fragment float4 compose(Pixel i [[stage_in]],constant Params& p [[buffer(0)]],
 texture2d<float> A [[texture(0)]], texture2d<float> A1 [[texture(1)]],
 texture2d<float> B [[texture(2)]], texture2d<float> B1 [[texture(3)]],texture2d<float> matte [[texture(4)]]){
 float2 uv=i.pos.xy/p.g.xy,q=(uv-.5)*ar;
 float3 c=p.move.z>.5?join(p,A,A1,B,B1,q):study(A,A1,q,p.a,p.move.x,p.style.z);
 float t=p.g.z;
 float y=Y(c);
 c=mix(float3(y),c,1.044);
 c=c*(1.+.052*(1.-y))-.009+.013*float3(.25,.62,.81)*(1.-y);
 c*=1.-.14*dot(q,q);
 float grain=fract(52.982*fract(dot(i.pos.xy+fract(p.move.w*.618)*87.,float2(.06711056,.00583715))))-.5;
 c+=grain*(.011+.016*saturate(y));
 if(t<6.){
   float alpha=smoothstep(.8,2.05,t)*(1.-smoothstep(4.12,5.61,t));
   c*=1.-alpha*.33*gauss((uv.y-.755)*9.);
   float title=matte.sample(glass,uv).r*step(.52,uv.y);
   c=mix(c,float3(.972,.953,.903),alpha*title);
 }
 if(t>595.){
   float a=smoothstep(596.27,597.66,t);
   c*=1.-.91*a;
   float mask=matte.sample(glass,uv-float2(0.,.33333333)).r*step(.3,uv.y)*step(uv.y,.73);
   c=mix(c,float3(.935,.906,.84),mask*smoothstep(596.78,597.94,t));
 }
 return float4(c*smoothstep(.04,.99,t)*(1.-smoothstep(599.,599.96,t)),1.);
}
// Three-dimensional particle transport. Each point retains its pigments and
// depth throughout its flight. Additive halos are projected onto the image.
uint scramble(uint v){
 v^=v>>16;v*=0x7feb352dU;v^=v>>15;v*=0x846ca68bU;return v^(v>>16);
}
float toss(uint v){return float(scramble(v))*(1./4294967296.);}
vertex Spark drift(uint i [[vertex_id]],constant Params &p [[buffer(0)]],texture2d<float> A [[texture(0)]],texture2d<float> B [[texture(1)]]){
 int op=int(p.style.x);uint a=i*9+uint(p.b.z)*197;
 float2 uv=float2(toss(a),toss(a+1));
 float2 q=ar*(uv-.5);
 float k=toss(a+2),h=toss(a+3),t=p.g.w;
 float2 origin=hash2(float2(p.b.z,2.))-.5;
 float2 center=origin*float2(.33,.19);
 float2 d=q-center;
 float r=length(d);
 float u=smoothstep(.21*k,.77+.23*k,t);
 float e=max(0.,sin(PI*u));
 float z=e*(h-.33);
 float hand=origin.x<0.?1.:-1.;
 float angle=atan2(d.y,d.x);
 float2 dist=0.;
 if(op=='N'){
   float stream=sin(r*20.+angle*3.+u*3.)*.19;
   dist=rot(d,hand*e*(1.95+stream-r*1.59+k*.38))*(1.-.52*e);
   dist+=e*float2(.15*sin(angle*3.+t*5.+h),.073*cos(angle*4.+u*7.-k*4.));
   dist+=e*(float2(toss(a+4),toss(a+5))-.5)*.14;
 }else if(op=='B'){
   float2 grid=d*4.6+(.5+origin)*53.;
   Nucleus c=cells(grid,0.);
   dist=d+(c.d-rot(c.d,e*(.72+h))*1.62)*e/4.6;
   z*=.64;
 }else if(op=='S'){
   dist=rot(d,e*(1.24-r)*hand)*(1.-e*.21);
 }else{
   dist=d*(.17+2.65*u+.17*k);
 }
 float2 pa=p.a.w>2.5?hash2(uv*125.):uv;
 float2 pb=p.b.w>2.5?hash2(uv*127.):uv;
 float3 dye=mix(A.sample(glass,pa,level(0.)).rgb,B.sample(glass,pb,level(0.)).rgb,u);
 float power=toss(a+6);
 float3 metal=mix(float3(.36,.73,.95),float3(1.,.62,.23),power);
 float3 lum=(dye*1.6+metal*.32)*(.15+.67*power*power)*e*e;
 if(op=='S'||op=='D')lum*=.68;
 float radius=(1.42+1.83*k+7.*pow(power,31.))*(p.g.y/1080.)/(1.-z);
 float2 pos=(center+dist/(1.-z))/ar;
 return {float4(pos*float2(2.,-2.),.5,1.),max(1.,radius),lum};
}
fragment float4 firefly(Spark s [[stage_in]],float2 c [[point_coord]]){
 float2 q=(c-.5)*2.;
 float b=dot(q,q);
 return float4(s.radiance*(.71*exp(-8.*b)+.25*exp(-3.*b)),0.);
}
