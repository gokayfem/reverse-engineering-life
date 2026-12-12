"""Conservation. A ten-movement electronic score in D for Reverse Engineering Life."""
from voices import *
from pathlib import Path
import json,time
# Each row is a connected harmonic path through a single minute of film.
# The leading note in a voicing is the fundamental an octave above the bass.
chords={
 'd':[38,50,57,64,65,69,76], 'D':[38,50,57,62,64,69,74],
 'b':[34,46,53,60,65,69,74], 'f':[41,48,55,60,64,69,72],
 'a':[33,45,52,59,60,64,72], 'A':[33,45,52,58,61,67,76],
 'g':[43,50,58,62,65,69,74], 'c':[36,48,55,62,64,67,74],
 'e':[40,47,54,59,62,66,74], 'E':[40,47,52,55,62,67,74],
 'G':[43,50,57,62,67,71,76], 'B':[35,47,54,61,62,69,76],
 'F':[42,49,54,57,61,69,73], 'h':[39,46,53,58,62,67,74],
 'p':[38,50,57,62,66,69,76], 's':[33,45,52,57,62,67,74]
}
paths=[
 [(0,'D'),(10.5,'d'),(18,'b'),(26,'g'),(34,'d'),(42,'h'),(49.5,'b'),(56,'A')],
 [(0,'d'),(6,'d'),(12,'b'),(18,'h'),(24,'g'),(30,'a'),(36,'b'),(44,'c'),(50,'g'),(56,'s')],
 [(0,'f'),(8,'c'),(16,'g'),(24,'b'),(32,'f'),(40,'a'),(46,'g'),(52,'c'),(57,'s')],
 [(0,'D'),(7.5,'G'),(15,'B'),(22.5,'F'),(30,'e'),(38,'s'),(44,'D'),(52,'d')],
 [(0,'d'),(4,'d'),(8,'b'),(12,'c'),(16,'a'),(20,'g'),(24,'d'),(28,'b'),(32,'f'),(36,'c'),(40,'g'),(44,'b'),(48,'a'),(52,'g'),(56,'s')],
 [(0,'f'),(8,'b'),(16,'c'),(22.5,'G'),(30,'B'),(38,'G'),(46,'e'),(54,'s')],
 [(0,'p'),(9,'B'),(17,'G'),(25,'E'),(34,'g'),(42,'d'),(48,'b'),(54,'c')],
 [(0,'a'),(6,'b'),(12,'d'),(18,'c'),(24,'f'),(30,'e'),(36,'B'),(42,'G'),(48,'E'),(54,'A')],
 [(0,'d'),(4,'d'),(8,'a'),(12,'b'),(16,'g'),(20,'f'),(24,'a'),(28,'b'),(32,'c'),(36,'D'),(44,'d'),(48,'b'),(52,'g'),(56,'A')],
 [(0,'d'),(6,'b'),(12,'f'),(18,'c'),(24,'G'),(30,'B'),(37.5,'G'),(45.5,'p'),(53.5,'D')]
]
def voicing(a,t):
 return chords[next(k for p,k in reversed(paths[a]) if t>=p)]
def felt(p,k,g,pan,dur=4.1):
 t=sec(dur);phase=tau*t*hz(k)
 z=np.zeros_like(t)
 for j,a in enumerate([1,.52,.33,.129,.088,.036,.019]):
  h=j+1;x=phase*h*(1+.000146*h*h)
  z+=a*exp(-t*(.88+.48*j))*sin(x+.012*sin(x+1.1))
  if j<3:z+=a*.42*exp(-t*(1.45+.27*j))*sin(x*1.002)
 z+=.14*band(len(t),190,2400)*exp(-t*57.)
 play(p,z*env(t,.003,dur,.42),g,pan,.54)
def struck(p,key,g,pan,bright):
 t=sec(.74);x=tau*t*hz(key)
 z=sin(x+.93*sin(x*2.003)*exp(-t*36.))*exp(-t*10.6)
 z+=bright*.4*sin(2.72*x)*exp(-t*17.6)+.17*sin(4.31*x)*exp(-t*37.)
 z+=band(len(t),2400,8100)*exp(-t*101)*.42
 play(p,z*env(t,.0008,.74,.16),g,pan,.38)
def surge(p,gain,dur,freq,ratio,pan):
 t=sec(dur);ph=tau*freq*dur*np.expm1(t/dur*np.log(ratio))/np.log(ratio)
 z=sin(ph+.51*sin(ph*2.01))*env(t,dur*.61,dur*.999,dur*.39)
 play(p,z,gain,pan,.88)
def space():
 # Early reflections on opposite walls, followed by a diffuse tail.
 for side in range(2):
  for i,d in enumerate([.119,.245,.372,.506,.746]):
   k=int((d+side*.012)*S);mix[k:,side]+=bus[:-k,(i+side)%2]*(.22*.74**i)
  t=sec(4.4);r=band(t.size,225,4670)*exp(-1.47*t)*env(t,.042,4.4,.17)
  r*=.47/np.linalg.norm(r)
  n=2**22
  mix[:,side]+=np.fft.irfft(np.fft.rfft(r,n)*np.fft.rfft(bus[:,side],n))[:M]
def movement(a):
 mix[:]=0;bus[:]=0
 # A four-second preroll allows the next chord to surface before the cut.
 level=[.123,.112,.126,.117,.11,.145,.118,.107,.103,.149][a]
 bass=[.176,.218,.166,.149,.22,.185,.154,.194,.218,.203][a]
 for i,(p,s) in enumerate(paths[a]):
  keys=chords[s];end=paths[a][i+1][0] if i+1<len(paths[a]) else (58.3 if a==9 else 60)
  dur=end-p
  pad(4+p-1.47,dur+3.85,keys,level,[.32,.63,.58,.43,.73,.98,.47,.81,.96,.92][a])
  freq=keys[0]-12
  if freq<23:freq+=12
  if a in (4,7,8) and not(a==8 and p==36):
   step={4:1.,7:1.5,8:1.}[a]
   for j,b in enumerate(np.arange(p,end,step)):
    sub(4+b,step*.94,freq+(12 if j%4==3 and a==8 else 0),bass*(.81+.16*(j%2==0)),.044)
  else:sub(4+p,dur,freq,bass,.18 if a!=6 else .6)
  if a in [0,2,3,5,6,9]:
   pin=uni(-.37,.37)
   felt(4+p,keys[1],.08,pin)
   felt(4+p+.056,keys[3],.048,-pin)
   if a in [2,5,6,9]:felt(4+p+dur*.502,keys[2],.071,-pin*.67)
 # Filtered textures adapt to the environment, from sub-bass air to broad water.
 for side in [-.8,.8]:
  t=sec(63)
  g=(.6+.21*sin(.72*t+2*side)+.12*sin(1.49*t-1.3*side)+.07*sin(.11*t))
  z=band(len(t),49,153)*.027+band(len(t),310,[1200,1660,3200,760,1680,1550,3060,2200,2450,1290][a])*[.0037,.0068,.021,.004,.004,.009,.013,.004,.005,.003][a]
  play(2,z*g*env(t,2.8,63,4.2),1.,side,.23)
 for v in cuts:
  if v['act']!=a:continue
  p=4+v['start']/24-a*60;op=v['op'];d=v['span']/24
  if p==4:impact(p,.76 if a in [0,1,4,8,9] else .53)
  elif op in 'NBJ':
   impact(p,.58 if op=='N' else .41)
  if op in 'DRSBJ':
   wash(p-d*.68,d*.97,.016 if a!=8 else .026,180,2380)
   surge(p-d*.54,.024,d*1.13,73 if op in 'DJ' else 135,2.1 if op in 'DJ' else .54,uni(-.76,.76))
  if op=='K':
   for j in range(4):struck(p+uni(-.055,.11),uni(38,79),uni(.016,.064),uni(-.89,.89),.59)
  if op in 'CF' and a in [2,3,4,5]:
   for j in range(13):drop(p+uni(-.41,.4),.043*uni(.22,1.),uni(-.87,.87))
 # Recurring descending fifth, answered by a rising second.
 if a in [0,3,5,6,9]:
  for p,key,g in motifs[a]:
   n=4+p;side=uni(-.44,.44)
   if a in [5,6,9]:felt(n,key,.125*g,side)
   bell(n+.006,key+(12 if a in [5,6] else 0),(.062 if a in [5,6] else .119)*g,-side,3.7 if a!=0 else 5.)
 if a==0:
  for p in (7.,16.,32.,47.,58.):wash(p,2.54,.023,510,4100)
  for p in np.arange(29.,59.,2.):
   key=voicing(a,p)[1]
   struck(4+p,key,.124,-.23,.17)
   struck(4+p+.75,key+12,.061,.48,.3)
 if a==1:
  for j in range(30):
   p=j*2
   if j%3==0:impact(4+p,.58)
   kick(4+p,.38 if j<9 else .6)
   if j%2:kick(5.25+p,.41)
   for i in range(5 if j>9 else 2):
    struck(4+p+[0,.75,1.,1.5,1.75][i],voicing(a,p)[[1,2,3,1,4][i]],.096 if i==0 else .047,.53*sin(i*1.78+j),.19)
   if j>12 and j%2==0:snare(5+p,.33)
 if a in [2,3,4]:
  for i in range([290,203,158][a-2]):drop(4+uni(.1,59.9),uni(.02,.21)**2,uni(-.92,.92))
  if a==2:
   for i in range(13):wash(3.2+i*4.5,4.8,.016,340,2250)
   for i in range(40):
    p=i*1.5
    for j in range(3 if 10<i<30 else 1):
     bell(4+p+j*.334,voicing(a,p)[(i+2*j)%4+3],.07*(1.-.22*j),.61*sin(i+j),2.15)
  if a==3:
   for j in range(120):
    p=j*.333333333
    if j%3!=0 and (j<24 or j>99):continue
    key=voicing(a,p)[[2,4,5,3,6,4,5,6,4][j%9]]
    bell(4+p,key,.057 if j%3 else .09,.63*sin(j*2.02),1.64)
   for j in [44,52]:impact(4+j,.56)
 if a in [4,5,7,8]:
  # Three interlocking subdivisions, with space around the rotating coupling.
  for j in range(120):
   p=j*.5;at=4+p
   if a==8 and 36.5<=p<43.5:continue
   if a==5 and (p<15 or p>53):continue
   count=3 if a==4 else 2
   for k in range(count):
    ix=j*count+k
    if a==5 and k and j%4!=3:continue
    if a==7 and k and j<28:continue
    if a==8 and k and j%2==0:continue
    key=voicing(a,p)[[1,3,5,2,4,3,6,3,2,4,5,3][ix%12]]
    when=at+k*.5/count
    pan=.62*sin(ix*.91);volume=uni(.071,.112)*(1 if k==0 else .62)
    if a in [4,5]:bell(when,key,volume*.85,pan,1.08)
    else:struck(when,key,volume,pan,.36 if a==7 else .75)
   if a==5:continue
   if a==4:
    if j%8 in [0,3,6]:kick(at,.62 if j%8==0 else .43)
    if j%4==2:snare(at+.005,.59 if j<80 else .38)
    if j%8==5:kick(at+.33333,.37)
    hat(at+.167,.4,j%4==3)
    if j%2==0:hat(at+.333,.28,False)
   if a==7:
    if j%6==0:kick(at,.51)
    if j%3==2:hat(at+.25,.39,False)
    if j%12==10:snare(at,.32)
   if a==8:
    if j%4 in [0,2]:kick(at,.7)
    if j%8==7:kick(at+.25,.53)
    if j%4 in [1,3]:snare(at,.49)
    hat(at+.25,.53,j%4==1)
    if j%2:hat(at+.375,.27,False)
 if a==8:
  t=sec(6.25);f=2*tau*t/3
  z=(.5+.39*sin(f*2.))*(.52*sin(95*f+.55*sin(f*2))+.21*sin(182*f)+.23*band(len(t),151,780))
  play(41.35,z*env(t,.73,6.25,1.),.095,.1,.35)
  for j in range(8):
   struck(42+j*.75,62+7*(j%2),.106 if j%2==0 else .069,.33*(-1)**j,.88)
 if a==9:
  for j in range(150):
   p=j*.25
   key=voicing(a,p)[[2,4,3,5,4,6,5,3][j%8]]
   bell(4+p,key,.086*(.47+.52*sin(np.pi*p/38)),.56*sin(j*2.57),1.75)
   if j%8==0:kick(4+p,.49)
  for p in [29.5,37.5,45.5]:wash(p,4.8,.026,240,3100)
  impact(49.5,.68)
 space()
 return mix
motifs={
 0:[(1,81,.72),(3.5,74,1),(5,76,.67),(10.5,77,.93),(14,69,.85),(17,64,.61),(21.5,65,.81),(26,74,.9),(30,69,.74),(34,77,1.1),(37,76,.82),(42,74,1),(49.5,69,.81),(54,65,.73),(57,64,.81)],
 3:[(2,69,1),(3.5,62,.88),(4.5,64,.74),(11,71,.79),(15,74,.96),(19,76,.72),(25,73,.83),(31,66,.78),(38,64,.82),(44,81,.95),(47,74,1.13),(49.5,76,.74),(52,77,.86),(56,69,.74),(58.5,64,.88)],
 5:[(0,69,1.1),(3,72,.75),(4.5,76,.78),(8,74,1.),(11,69,.76),(16,67,1.),(20,64,.82),(22.5,62,.99),(25,67,.69),(28,71,.64),(30,73,.96),(34,74,.88),(38,71,.7),(40,69,.75),(42,67,.79),(46,66,1.),(49,62,.81),(54,64,.96),(57.5,69,.82)],
 6:[(1.5,69,.85),(3.5,62,.83),(6,64,.91),(9,66,1.),(10,62,.79),(13.5,61,.75),(17,59,1.1),(22,62,.89),(25,59,.85),(30,55,1),(34,57,.8),(38,58,.91),(42,65,.84),(45,64,.72),(48,62,.98),(54,55,.92),(57,60,.73)],
 9:[(0,77,.82),(2,76,.78),(6,74,.86),(12,72,.82),(18,67,.73),(24,71,.74),(27,69,.61),(30,66,.84),(33.5,69,.9),(37.5,74,1.),(41.5,71,.8),(45.5,81,1.),(48,74,1.1),(50,76,.88),(53.5,69,.87),(55,62,.82)]
}
if __name__=='__main__':
 cuts=json.load(open('reel.json'))
 total=np.zeros((600*S,2),dtype=np.float32)
 for a in range(10):
  t0=time.time()
  v=movement(a)
  start=a*60*S-4*S
  i=max(start,0);j=min(start+M,600*S)
  total[i:j]+=v[i-start:j-start]
  print('movement',a+1,'rms',np.mean(v*v)**.5,'seconds',round(time.time()-t0,2),flush=True)
 total[:S]*=np.linspace(0,1,S)[:,None]
 total[-3*S:]*=np.linspace(1,0,3*S)[:,None]
 np.tanh(total*1.51,out=total)
 total*=.928
 print('peak',np.max(abs(total)),'rms',np.mean(total**2)**.5)
 with wave.open('conservation.wav','wb') as out:
  out.setparams((2,2,S,0,'NONE','not compressed'));out.writeframes((total*32767).astype('<i2').tobytes())
