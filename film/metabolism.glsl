#version 300 es
// One fragment per potential cell. The two output textures carry body and inheritance.
precision highp float;
precision highp int;
uniform highp sampler2D bodies,genes,medium;
uniform int tick,habitat,origin;
uniform ivec2 pairing;
layout(location=0) out vec4 body;
layout(location=1) out vec4 gene;
const float tau=6.2831853;
vec2 dir(float a){return vec2(cos(a),sin(a));}
float ran(uint a){
 a^=a>>16; a*=0x7feb352du; a^=a>>15;a*=0x846ca68bu; a^=a>>16;
 return float(a)/4294967296.;
}
const vec2 domain=vec2(768.,432.);
vec4 sense(vec2 p){return texture(medium,p/domain);}
float score(vec2 p,float a,float rad,vec2 family){
 vec4 f=sense(p+dir(a)*rad);
 float related=dot(f.xy,family);
 float crowd=f.b;
 float own=.5*(crowd+related);
 float other=.5*(crowd-related);
 if(habitat==6)return own*.53+other*.21-.5*max(crowd-1.86,0.)+f.a*.24;
 if(habitat==3)return own*.92+other*.20-.26*max(crowd-2.3,0.)+f.a*.18;
 if(habitat==4)return own*.30-other*.089-.34*max(crowd-6.3,0.)+f.a*.091;
 return own*.70-other*.28-.76*max(crowd-3.65,0.)+f.a*.30;
}
void main(){
 ivec2 slot=ivec2(gl_FragCoord.xy);
 uint id=uint(slot.x+slot.y*512+origin*131);
 uint h=id*7823u+uint(tick)*317701u;
 float a=ran(h),b=ran(h+1u),c=ran(h+2u),d=ran(h+3u),e=ran(h+4u);
 if(tick==0){
   uint k=uint(floor(a*(habitat==6?9.:habitat==2?11.:habitat==3?410.:22.)))+uint(origin);
   vec2 center=vec2(ran(k*15u),ran(k*15u+1u));
   center=mix(vec2(.5),center,habitat==2?.68:1.);
   if(k==uint(origin))center=vec2(.50,.5);
   vec2 offset=dir(b*tau)*sqrt(-log(max(.00001,c)))*(habitat==6?16.:habitat==2?18.:habitat==3?6.:11.);
   float ratio=habitat==6?.12:habitat==2?.029:habitat==3?.29:.102;
   body=vec4(mod(center*domain+offset,domain),tau*d,e<ratio?.32+.68*ran(h+7u):0.);
   gene=vec4(fract(ran(k*31u+8u)+.07*(b-.5)),ran(k*37u),ran(k*21u),9.*d);
   return;
 }
 body=texelFetch(bodies,slot,0);gene=texelFetch(genes,slot,0);
 // XOR is an involution. Each free slot partners at most one source, and
 // parent and offspring agree on the energy split without storage races.
 ivec2 mate=slot^pairing;
 vec4 partner=texelFetch(bodies,mate,0);
 if(body.w<=0.){
   if(partner.w>.86){
     gene=texelFetch(genes,mate,0);
     float sigma=b<.037?.27:(habitat==6?.122:.036);
     gene.x=fract(gene.x+sigma*(c-.5));
     gene.yz=clamp(gene.yz+vec2(d-.5,e-.5)*sigma*3.,0.,1.);
     gene.w=0.;
     body=vec4(mod(partner.xy+dir(a*tau)*(.7+1.55*d),domain),partner.z+2.1*(b-.5),partner.w*.5);
   }
   return;
 }
 if(partner.w<=0.&&body.w>.86)body.w*=.5;
 vec2 pos=body.xy;
 vec4 f=sense(pos);
 float hungry=1.-body.w;
 vec2 family=dir(tau*gene.x);
 float look=habitat==6?mix(2.5,12.,gene.y):habitat==3?mix(3.,7.,gene.y):habitat==4?mix(4.,25.,gene.y):mix(3.,10.,gene.y);
 float spread=habitat==3?.54:.62;
 float ahead=score(pos,body.z,look,family);
 float left=score(pos,body.z+spread,look,family);
 float right=score(pos,body.z-spread,look,family);
 float turn=habitat==6?.10:habitat==3?.35:habitat==4?.167:.28;
 if(ahead<max(left,right))body.z+=turn*(left>right?1.:-1.);
 float speed=(habitat==3?1.22:.85)*(.63+.88*gene.z);
 body.z+=(a-.5)*(habitat==6?.51:habitat==4?.45+.6*gene.y:.17+.49*gene.z)+.029*(gene.y-.5);
 float tm=float(tick)*.009;
 vec2 drift=vec2(sin(pos.y*.068+tm)+cos(pos.y*.033-tm*1.1),cos(pos.x*.042-tm)+sin(pos.x*.027+tm));
 if(habitat==6){
   float X=pos.x*.034, Y=pos.y*.034;
   float v=sin(X+sin(1.83*Y+tm))+cos(Y+sin(1.4*X-tm*.7));
   drift+=vec2(cos(v*3.7+tm),sin(v*3.7+tm))*.81;
   pos+=drift*.8+dir(body.z)*speed*.54;
 }else pos+=dir(body.z)*speed+drift*(habitat==3?.076:habitat==2?.37:.17);
 body.xy=mod(pos,domain);
 gene.w+=1.;
 // Food is depleted by occupants and slowly returns in fallow areas.
 float intake=.085*f.a/(1.+.127*f.b);
 float cost=.014+.005*speed*speed+.0016*max(0.,f.b-1.2);
 if(habitat==3){intake=.082*f.a/(1.+.072*f.b);cost*=.61;}
 if(habitat==4){intake=.078*f.a/(1.+.056*f.b);cost*=.81;}
 if(habitat==6){intake=.078*f.a/(1.+.042*f.b);cost*=.63;}
 body.w=clamp(body.w+intake-cost,0.,1.28);
}
