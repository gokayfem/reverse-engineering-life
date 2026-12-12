"""Substrate. Stereo synthesis library for Reverse Engineering Life."""
import numpy as np, wave
S=48000
M=S*70
rng=np.random.default_rng(587)
tau=np.pi*2
sin=np.sin; exp=np.exp
uni=rng.uniform
def sec(x):return np.arange(round(S*x))/S
def hz(m):return 440*2**((m-69)/12)
def env(t,atk,dur,tail):
 a=np.clip(t/atk,0,1);b=np.clip((dur-t)/tail,0,1)
 return a*a*(3-2*a)*b*b*(3-2*b)
def band(n,lo,hi,fall=2):
 f=np.fft.rfftfreq(n,1/S)
 spec=np.fft.rfft(rng.normal(size=n))
 spec*=np.minimum(1,(f/lo)**fall)*np.minimum(1,(hi/(f+.01))**fall)
 z=np.fft.irfft(spec,n=n)
 return z/np.std(z)
mix=np.zeros((M,2));bus=np.zeros_like(mix)
def play(pos,data,gain=1,pan=0,send=.32):
 start=round(pos*S);a=max(0,start); b=min(M,start+len(data))
 if b<=a:return
 data=data[a-start:b-start]*gain
 if data.ndim==1:data=data[:,None]*np.sqrt([.5-.5*pan,.5+.5*pan])
 mix[a:b]+=data;bus[a:b]+=data*send
def pad(pos,dur,chord,amp,bright=1):
 t=sec(dur)
 for j,key in enumerate(chord):
  n=hz(key)
  for k in range(5):
   p=uni(0,tau);w=uni(.036,.137)
   phase=tau*t*n*(1+uni(-.003,.003))+.24*sin(tau*w*t+p)+p
   bow=(.7+.3*sin(t*w*tau+p))
   z=sin(phase+.25*sin(phase*2))+.22*sin(phase*2+.7)+bright*.087*sin(phase*4+.6)+.054*sin(phase*3)
   play(pos,z*bow*env(t,uni(.4,2.3),dur,uni(1.65,3.7)),amp/(3+j*.54),uni(-.94,.94),.62)
def sub(pos,dur,key,amp,edge=.08):
 t=sec(dur);x=t*tau*hz(key)
 z=sin(x+.072*sin(x))+.18*sin(2*x+.28)+.091*sin(3*x)
 play(pos,z*env(t,edge,dur,min(dur*.48,.57)),amp,0,.042)
def bell(pos,key,amp,pan,length=2.7):
 t=sec(length);x=tau*t*hz(key)
 z=(sin(x+.9*exp(-t*12)*sin(2.004*x))+sin(2.002*x+.4)*exp(-t*4)*.21+.154*sin(3.014*x)*exp(-t*7)+.083*sin(x*5.12)*exp(-t*15))
 play(pos,z*env(t,.004,length,.3)*exp(-t*4/length),amp,pan,.86)
def wash(pos,dur,gain,lo,hi):
 t=sec(dur)
 for side in [-.79,.79]:
  n=band(t.size,lo,hi)
  play(pos,n*env(t,dur*.83,dur,dur*.17)**2,gain,side,.68)
def impact(pos,gain=1):
 t=sec(2.6)
 play(pos,gain*(sin(tau*(41*t+6.4*(1-exp(-t*16))))*exp(-t*4)*.72+band(len(t),47,113)*.27*exp(-t*2.8))*env(t,.003,2.6,.3),.54,0,.35)
 wash(pos-.67,.78,.044*gain,110,2600)
def drop(pos,amp,pan):
 t=sec(.154)
 k=uni(380,2850)
 z=sin(tau*k*(t-.004*(1-exp(-t*111))))*.85+.146*band(len(t),400,6700)
 play(pos,z*exp(-t*uni(48,138))*env(t,.00056,.154,.028),amp,pan,.55)
def kick(p,a):
 t=sec(.44)
 x=tau*(49*t+1.95*(1-exp(-t*54))+1.04*(1-exp(-t*185)))
 z=np.tanh(1.64*sin(x))*exp(-t*11.4)+.13*band(t.size,3000,8700)*exp(-t*320)
 play(p,z*env(t,.00064,.44,.08),a*.62,0,.052)
def snare(p,a):
 t=sec(.38)
 z=sin(tau*(179*t+1.68*(1-exp(-t*61))))*exp(-t*27)
 z+=.72*band(len(t),1100,9600)*(.8+.2*sin(t*260))*exp(-t*22)+.37*band(len(t),430,2750)*exp(-t*18)
 play(p,np.tanh(z*1.17)*env(t,.001,.38,.08),.34*a,uni(-.13,.13),.245)
def hat(p,a,openhat):
 t=sec(.2)
 z=band(len(t),6700,13600)*exp(-t*(21 if openhat else 78))
 play(p,z*env(t,.0008,.2,.04),a*.094,uni(-.56,.56),.21)
