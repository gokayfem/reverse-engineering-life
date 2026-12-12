const lifeScenes=(()=>{
const {sin,cos,sqrt,exp,PI,pow,abs,max,min}=Math,tau=2*PI;
const mix=(a,b,u)=>a+(b-a)*u;
const s=(a,b,x)=>{const v=max(0,min(1,(x-a)/(b-a)));return v*v*(3-2*v)};
function random(n){return ()=>{n=Math.imul(n,1664525)+1013904223|0;return (n>>>0)*2.3283064365386963e-10}}
function dust(r,t,seed=23,level=1){
 const u=random(seed);
 for(let i=0;i<3300;i++){
   let x=(u()-.5)*5.1,y=(u()-.5)*3.5,z=(u()-.5)*3.45;
   let w=.001+.004*pow(u(),5), a=(.1+u()*.79)*level;
   if(i%51===0){w*=6;z=(i%2?1:-1)*(.94+u());a*=.49}
   let k=u()*6.28, g=u()>.79;
   r.add(x+.081*sin(6*y+k+t*.62)+t*.047,y+.091*cos(4*x+k+t*.45)+.026*t,z+.13*sin(x+y+t),w,g?1.34:.29,g?.54:.88,g?.17:1.,a,4);
 }
}
function division(){
 return (r,t)=>{
   const u=t/8;
   r.aperture=.069;r.focus=0;r.power=1.02;
   dust(r,t,71,1.);
   surroundings(r,t,1);
 }
}
function surroundings(r,t,opacity){
   const u=Math.max(0,t/8);
   const rnd=random(71);
   for(let i=0;i<29;i++){
     const a=i*2.4,rr=1.68+rnd()*1.34;
     r.add(rr*cos(a+t*.094),rr*sin(a+t*.094)*.72,-1.16-rnd()*1.81,.064+.34*rnd(),.34,.74,.81,(.14+rnd()*.32)*opacity,1,.23,1,rnd()*17)
   }
   let angle=-.38+.49*u-.047*sin(t*.93);
   let R=.70+.085*sin(u*PI)-.073*u;
   let state=.38*s(.16,3.4,t)+.62*s(2.4,7.9,t);
   let x=-.086*sin(u*5.),y=-.054*cos(u*4.9);
   r.add(x,y,0,R,.27,.84,.9,opacity*.99,2,angle,state,4.7);
   for(let i=0;i<3400;i++){
     const h=rnd()*2-1,l=sqrt(1-h*h),a=rnd()*tau+.35*Math.min(t,2)+.15*sin(t);
     const m=sqrt(rnd())*(1-.201*s(.0,.89,state));
     const v=m*l*cos(a),b=m*l*sin(a);
     const X=v+1.205*state*(v>0?1:-1)*s(0,.68,abs(v)+state*.7);
     const z=R*m*h;
     const w=.00055+.0058*pow(rnd(),6);
     const gold=rnd()>.73;
     r.add(x+R*(cos(angle)*X-sin(angle)*b),y+R*(sin(angle)*X+cos(angle)*b),z,w,gold?2.4:.53,gold?1.:1.62,gold?.23:1.81,.67*opacity,0)
   }
}
function population(id){
 return ()=>(r,t)=>{
   const u=Math.min(1,t/8);
   r.power=id===4?1.14:id===6?.78:.94;r.bloom=id===4?.041:id===6?.32:.237;
   r.cam=id===6?[384-20*u,216-20*sin(u*4.1),1.31+.42*sin(PI*u)]:id===2?[384+34*u,216-10*sin(u*3.14),1.38+11*exp(-3.8*u)]:
         id===3?[384+71*u,216+33*u,1.06+2.33*(1-u)*(1-u)]:
         [384+68*u,216+8*sin(u*5),2.57+.99*sin(6.28*u+.47)];
   r.stepTime=Math.floor((id===2?0:id===3?8:id===6?25:39)+t*(id===6?48:24)+1e-5);
 }
}
// A membrane condensing out of an advected suspension. Nested currents rotate
// in different planes before the final radial constraint tightens.
function suspension(){
 const rnd=random(8813),N=98840,data=new Float32Array(N*8);
 for(let i=0;i<N;i++){
   const j=i*8;
   data[j]=rnd()*tau;data[j+1]=2*rnd()-1;
   data[j+2]=rnd()-.5;data[j+3]=rnd();
   data[j+4]=rnd();data[j+5]=rnd();data[j+6]=rnd();
   data[j+7]=rnd();
 }
 return (r,t)=>{
   let u=t/8,h=s(0,1,u),field=1-s(0.,.963,u);
   let scale=.702+1.16*field, tilt=1.25-.84*h,ca=cos(tilt),sa=sin(tilt);
   r.aperture=.011+u*.012;r.power=1.1;r.bloom=.38;
   r.focus=(.73*field+.15+.13*sin(u*5))*(1-s(.9,1,u));
   r.perspective=.112;
   let finish=s(.8,1,u);
   r.aperture=mix(r.aperture,.069,finish);
   r.perspective=mix(r.perspective,.14,finish);r.power=mix(1.1,1.02,finish);r.bloom=mix(.38,.28,finish);
   dust(r,t-8,71,1.35-.35*finish);
   for(let i=0;i<N;i++){
     let k=i*8,a=data[k],v=data[k+1],w=data[k+2],q=data[k+3],b=data[k+4],l=data[k+5],o=data[k+6],c=data[k+7];
     let f=.12*sin(4*a+t*.55+v*7.3)+.06*cos(v*10.6-a*2.1-t*.87)+.027*sin(13*a+t*.63+v*13.3);
     const flow=v+f;
     const ribbon=sin(flow*18+1.61*sin(7*flow)+t*.59);
     const cloud=i%11===0;
     let angle=a+.44*t+.46*sin(flow*3+t*.67)+field*(flow*2.2+.45*sin(6*flow+t*.21));
     let radial=1+field*(.26*ribbon+.39*sin(flow*5.1+t*.71)+.094*sin(a*4.6+7*v+t)+w*(.1+.36*b*b))+.028*f;
     if(cloud)radial+=.92*w;
     let lat=v+.35*field*f;
     const height=scale*lat*(.9+.1*h)+field*(.18*ribbon+.15*sin(t+4*a))+.013*w;
     let radius=scale*sqrt(max(.0001,1-v*v))*radial+.009*w;
     let x=radius*cos(angle),z=radius*sin(angle),y=height;
     let Y=y*ca-z*sa,Z=z*ca+y*sa;
     x+=field*.26;Y+=.37*field-.054*h;
     let warm=s(.42,.85,.88*sin(flow*8+3.*sin(t*.44+flow*8))+.71*ribbon+.23*o);
     if(cloud)warm=.93;
     const depth=.13+.87*s(-.82,.64,Z);
     const spark=pow(c,9.)*1.9;
     const pool=.5+.5*sin(v*8+t*.84);
     let m=(.1+spark+.61*pool)*depth*(.41+1.5*s(.1,.93,ribbon*.5+.5));
     const size=(.00115+.00174*q+.0043*pow(l,12))*scale;
     r.add(x,Y,Z,size,(.043+1.74*warm)*m,(.75-.39*warm)*m,(.92-.873*warm)*m,.74*(1-s(.87,1,u)),0);
   }
   let core=s(.39,1,u);
   if(core>0)surroundings(r,t-8,core);
 }
}
// Geodesic daughter clusters nested in a slowly spinning translucent sphere.
// Each point is transformed in three dimensions before aperture integration.
function colony(){
 const rnd=random(701),items=[];
 const bead=(x,y,z,r,hue,a=1,kind=0)=>items.push([x,y,z,r,hue,a,kind,rnd()]);
 function shell(cx,cy,cz,R,N,hue,phase,child){
   for(let i=0;i<N;i++){
     let v=(i+.5)/N*2-1;
     let a=i*2.3999632+phase;
     let x=sqrt(1-v*v)*cos(a),y=sqrt(1-v*v)*sin(a),z=v;
     let rr=R*(1+.022*sin(6*x+phase+2*y)*sin(9*y+3*z)+.009*rnd());
     let k=R/sqrt(N),w=k*(.44+.47*rnd());
     let X=cx+rr*x,Y=cy+rr*y,Z=cz+rr*z;
     let h=sin(4*x+5*z+phase)+sin(6*y-5*z+phase)+sin(8*x-6*y);
     let tint=hue+.19*sin(4*z+phase)+.12*rnd();
     if(!child){
       if(h<-.84&&rnd()>.127)continue;
       tint=h>1.2?.44+.14*rnd():.12+.18*rnd();
       if(rnd()<.018)tint=.9;
     }
     bead(X,Y,Z,w,tint,.89);
     if(i%3===0||child)bead(X-w*.4,Y+w*.36,Z+w*.78,w*.37,tint+.1,.79,4);
     if(!child){
       const m=1+Math.floor(3*rnd());
       for(let j=0;j<m;j++){
         let p=rr+k*(.86*j+1.1);
         bead(cx+x*p+k*sin(j+y*5)*.36,cy+y*p+k*cos(z*8-j)*.37,cz+z*p,w*(.31+.12*rnd()),tint,.82);
       }
     }
   }
 }

 shell(0,0,0,1,11700,0,13,false);
 // Coreless vesicles carry the larger clusters inside the common membrane.
 const centers=[];
 for(let i=0;i<2600&&centers.length<29;i++){
   const x=rnd()*1.52-.76,y=rnd()*1.52-.76,z=rnd()*1.52-.76;
   const R=.077+.176*pow(rnd(),1.6);
   if(sqrt(x*x+y*y+z*z)+R>.871||centers.some(([u,v,w,r])=>(u-x)**2+(v-y)**2+(w-z)**2<(r+R+.047)**2))continue;
   centers.push([x,y,z,R]);
   let hue=rnd()>.31?.75+.27*rnd():.29+.2*rnd();
   shell(x,y,z,R,Math.round(26000*R*R)+210,hue,8*rnd(),true);
   bead(x,y,z,R,hue,.65,1);
   for(let j=0;j<350;j++){
     let a=rnd()*tau,b=2*rnd()-1,k=sqrt(1-b*b),D=R*.85*sqrt(rnd());
     bead(x+cos(a)*k*D,y+b*D,z+sin(a)*k*D,R*(.009+.042*pow(rnd(),3)),hue*.82,.64);
   }
 }
 for(let i=0;i<12000;i++){
   let a=rnd()*tau,b=rnd()*2-1,k=sqrt(1-b*b),D=.94*pow(rnd(),.32);
   bead(cos(a)*k*D,b*D,sin(a)*k*D,.0015+.0035*rnd(),.29+.54*rnd(),.54);
 }
 return (r,t)=>{
   let u=t/8,sw=s(0,1,u),A=.7+.227*t,B=.43+.22*sin(.44*t);
   let ca=cos(A),sa=sin(A),cb=cos(B),sb=sin(B);
   let scale=.726+1.25*(1-sw)*(1-sw)+.20*(1-u);
   r.aperture=.014;r.focus=.17+.74*(1-sw)+.24*cos(t*1.34)*(1-u);
   r.power=.81;r.bloom=.27;r.perspective=.096;
   let dx=-.46*(1-sw)+.056*sin(u*4.46),dy=.54*(1-sw)-.036;
   dust(r,t,213,1.37);
   const randomBG=random(88);
   for(let i=0;i<76;i++){
     let a=i*2.4+.036*t,k=randomBG()*2.8+1.16,z=-.92-randomBG()*2.1;
     let R=.023+.258*pow(randomBG(),3.6);
     let x=k*cos(a)+.4*(1-u),y=.85*k*sin(a);
     r.add(x,y,z,R,.08,.48,.38,.36,1,0,1,i*.5);
     for(let j=0;j<160;j++){
       let h=randomBG()*tau,b=2*randomBG()-1,d=sqrt(1-b*b);
       r.add(x+R*cos(h)*d,y+R*sin(h)*d,z+b*R,R*.064,.066,.52,.31,.31);
     }
   }
   r.add(dx,dy,0,scale,.086,.56,.51,.41,1,0,1,.21);
   for(let i=0;i<items.length;i++){
     const point=items[i],x=point[0],y=point[1],z=point[2],w=point[3],h=point[4],fade=point[5],type=point[6],seed=point[7];
     const u=x*ca-z*sa,v=x*sa+z*ca;
     const X=scale*u+dx,Y=scale*(y*cb-v*sb)+dy,Z=scale*(y*sb+v*cb);
     let hot=s(.56,.87,h);
     const shine=sin(8*x+4*y+6*z+t*2.11)*.5+.5;
     let light=(.105+.95*s(-.95,.61,Z/scale))*(.63+.48*shine)*(.49+.85*seed);
     light*=1+3.21*pow(shine,19)*s(.7,1,seed);
     const green=s(.28,.65,h);
     r.add(X,Y,Z,scale*w,(.048+.23*green+hot*1.67)*light,(.68+.12*green-.507*hot)*light,(.64-.52*green-.086*hot)*light,fade,type,0,1,seed*12);
   }
 }
}
return [suspension,division,population(2),population(3),population(4),colony,population(6)];
})();
