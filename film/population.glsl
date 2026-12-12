#version 300 es
precision highp float;
uniform highp sampler2D bodies,genes;
uniform vec4 camera;
uniform int habitat;
out vec2 p;
flat out vec4 col,def;
flat out vec3 opt;
vec3 pigment(float h){
 vec3 c=.5+.5*cos(6.2831853*(vec3(.0,.67,.33)+h));
 return .017+pow(max(vec3(.00001),c),vec3(2.6));
}
void main(){
 ivec2 cell=ivec2(gl_InstanceID%512,gl_InstanceID/512);
 vec4 b=texelFetch(bodies,cell,0);
 if(b.w<=0.){gl_Position=vec4(2.,2.,0.,1.);return;}
 vec4 g=texelFetch(genes,cell,0);
 vec2 delta=mod(b.xy-camera.xy+vec2(384,216),vec2(768,432))-vec2(384,216);
 float zoom=camera.z;
 vec2 pt=delta/216.*zoom;
 if(abs(pt.x)>1.9||abs(pt.y)>1.09){gl_Position=vec4(2.,2.,0.,1.);return;}
 float seed=fract(float(gl_InstanceID)*.618034);
 float z=sin(b.x*.027+b.y*.018+g.x*5.)*.65+(seed-.5)*.74;
 float focus=abs(z+.21);
 float vitality=smoothstep(0.,.26,b.w);
 float size=(.49+g.z*.35+.41*seed)*(.46+.54*vitality)*mix(.38,1.,smoothstep(0.,6.,g.w));
 float coc=(habitat==2?.46:.13)*focus*zoom/(2.+zoom);
 if(habitat==3)size*=.68; if(habitat==6)size*=.43; if(habitat==4)size*=.82;
 float rad=size*zoom/216.;
 vec2 k=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
 float aa=2./camera.w/rad;
 float blur=length(vec2(coc,aa*.49));
 p=k*(1.08+1.65*blur+aa);
 vec2 pos=pt+p*rad;
 gl_Position=vec4(pos.x*.5625,pos.y,0.,1.);
 vec3 clr=pigment(g.x+.07);
 if(habitat==2)clr=pigment(g.x+.109)*vec3(1.16,.81,1.07);
 if(habitat==4)clr=pigment(g.x+.10)*vec3(.96,.72,1.29);
 if(habitat==6)clr=pigment(g.x+.07)*vec3(1.15,.87,1.3);
 if(habitat==3)clr=mix(vec3(.04,.87,.68),vec3(1.5,.43,.053),smoothstep(-.54,.54,-sin(6.283*g.x)));
 float born=exp(-g.w*.18);
 clr=mix(clr,vec3(1.,.93,.68),.61*born+.024);
 clr*=.22+.65*min(1.,b.w)+.11*seed;
 if(habitat==4)clr=pow(clr,vec3(1.24))*.31;
 col=vec4(clr,.62+.34*vitality);
 opt=vec3(blur,aa,z);def=vec4(habitat==4?5.:habitat==2?6.:habitat==6?4.:0.,0.,0.,0.);
}
