#version 300 es
precision highp float;
uniform highp sampler2D bodies,genes;
out vec4 chemical;
void main(){
 ivec2 cell=ivec2(gl_VertexID%512,gl_VertexID/512);
 vec4 b=texelFetch(bodies,cell,0),g=texelFetch(genes,cell,0);
 gl_Position=vec4(b.xy/vec2(384.,216.)-1.,0.,1.);
 if(b.w<=0.)gl_Position.x=3.;
 gl_PointSize=1.;
 float h=g.x*6.2831853;
 chemical=vec4(cos(h),sin(h),1.,-.105)*.21;
}
