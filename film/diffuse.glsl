#version 300 es
precision highp float;
uniform highp sampler2D medium;
uniform int tick,habitat;
in vec2 uv;
out vec4 field;
void main(){
 if(tick==0){field=vec4(0.,0.,0.,1.);return;}
 vec2 d=vec2(1./768.,1./432.)*(habitat==3?1.34:1.01);
 vec4 here=texture(medium,uv);
 vec4 avg=(texture(medium,uv+d)+texture(medium,uv-d)+texture(medium,uv+vec2(d.x,-d.y))+texture(medium,uv-vec2(d.x,-d.y)))*.25;
 field=mix(here,avg,.62);
 field.rgb*=habitat==6?.961:habitat==3?.934:.897;
 field.a=clamp(field.a+.046*(1.-field.a),0.,1.);
}
