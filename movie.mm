// Offline Metal compositor. Each image stream is a length-prefixed sequence
// of rendered shader frames. Immutable textures can stay in flight on the GPU.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <turbojpeg.h>
#include <vector>
#include <fstream>
#include <iostream>
#include <cstdio>
#include <cmath>
#include <map>
#include <memory>
#include <deque>
#include <string>
#include <chrono>
#include <algorithm>
#include <stdexcept>
using namespace std;
using Tex=id<MTLTexture>;
static id<MTLDevice> device;
static id<MTLCommandQueue> renderQueue;
static id<MTLRenderPipelineState> mixPipe,glintPipe;
static Tex title;
int W,H;
struct Cut{
 string slug; int act,kind;char op;int start,end,span,endspan,seed;float drift;int look;
};
vector<Cut> list;
struct Params{
 float global[4],a[4],b[4],style[4],move[4];
};
Tex texture(int w,int h,bool dest=false,bool mask=false){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:mask?MTLPixelFormatR8Unorm:MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
 d.usage=dest?MTLTextureUsageRenderTarget:MTLTextureUsageShaderRead;
 d.storageMode=MTLStorageModeShared;
 return [device newTextureWithDescriptor:d];
}
static tjhandle decoder=tjInitDecompress();
struct Sequence{
 vector<unsigned char> bytes;
 vector<pair<int,int>> index;
 map<int,Tex> live;
 int w=0,h=0,n=0;
 Sequence(const string& stem){
  ifstream stream("plates/"+stem+".seq",ios::binary|ios::ate);
  if(!stream)throw runtime_error("missing "+stem);
  size_t size=stream.tellg();stream.seekg(0);
  bytes.resize(size);stream.read((char*)bytes.data(),size);
  for(size_t pos=0;pos<size;){
   uint32_t len=0;memcpy(&len,bytes.data()+pos,4);pos+=4;
   if(len<100||pos+len>size)throw runtime_error("invalid frame: "+stem);
   index.push_back({pos,len});pos+=len;
  }
  n=index.size();
  int sub,space;
  if(n<2||tjDecompressHeader3(decoder,bytes.data()+4,index[0].second,&w,&h,&sub,&space))throw runtime_error("JPEG header");
 }
 Tex read(int i){
  i=(i%n+n)%n;
  if(live.count(i))return live.at(i);
  auto [off,len]=index[i];static vector<unsigned char> rgba;
  if(rgba.size()<w*h*4)rgba.resize(w*h*4);
  if(tjDecompress2(decoder,bytes.data()+off,len,rgba.data(),w,w*4,h,TJPF_BGRA,TJFLAG_FASTDCT))throw runtime_error(tjGetErrorStr2(decoder));
  Tex pic=texture(w,h);[pic replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:rgba.data() bytesPerRow:4*w];
  while(live.size()>3){
   auto worst=live.begin();int dist=-1;
   for(auto it=live.begin();it!=live.end();it++){int d=abs(it->first-i);d=min(d,n-d);if(d>dist){dist=d;worst=it;}}
   live.erase(worst);
  }
  live[i]=pic;return pic;
 }
};
static map<string,unique_ptr<Sequence>> media;
struct Input{Tex x,y;};
Input sample(const Cut &c,double frame,float *values){
 auto& seq=media[c.slug];if(!seq)seq=make_unique<Sequence>(c.slug);
 int n=seq->n;
 double t=clamp((frame-c.start+.5*c.span)/(c.end+.5*c.endspan-c.start+.5*c.span),0.,1.);
 double u;
 if(c.slug=="mechanical-08")u=fmod(.919+2.38*(t<.22?t*t/.44:t-.11),1.)*n;
 else if(c.kind==1||c.kind==2)u=t*(n-1);
 else {
    double fraction=min(1.,.98*(c.end-c.start)/72.+.16);
    if(n<32)fraction=min(fraction,.53+.006*n);
    if(c.kind==3)fraction=.79;
    u=(.45+fraction*(t-.5))*n;
    u=fmod(u+n,n);
 }
 double f=floor(u);
 values[0]=float(t);values[1]=u-f;values[2]=c.seed;values[3]=c.kind;
 auto x=seq->read((int)f);
 return {x,values[1]>.0001?seq->read((int)f+1):x};
}
void setup(){
 device=MTLCreateSystemDefaultDevice();if(!device)throw runtime_error("Metal unavailable");
 renderQueue=[device newCommandQueue];
 NSError *err=nil;
 NSString *source=[NSString stringWithContentsOfFile:@"current.metal" encoding:NSUTF8StringEncoding error:&err];
 auto lib=[device newLibraryWithSource:source options:nil error:&err];
 if(!lib){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);exit(1);}
 for(int j=0;j<2;j++){
  auto d=[[MTLRenderPipelineDescriptor alloc]init];
  d.vertexFunction=[lib newFunctionWithName:j?@"drift":@"screen"];
  d.fragmentFunction=[lib newFunctionWithName:j?@"firefly":@"compose"];
  auto att=d.colorAttachments[0];att.pixelFormat=MTLPixelFormatBGRA8Unorm;
  if(j){att.blendingEnabled=YES;att.sourceRGBBlendFactor=MTLBlendFactorOne;att.destinationRGBBlendFactor=MTLBlendFactorOne;}
  auto pipe=[device newRenderPipelineStateWithDescriptor:d error:&err];
  if(!pipe){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);exit(1);}
  if(j)glintPipe=pipe;else mixPipe=pipe;
 }
 title=texture(1920,1080,false,true);NSData* mat=[NSData dataWithContentsOfFile:@"name.raw"];
 if(mat.length!=1920*1080)throw runtime_error("title");
 [title replaceRegion:MTLRegionMake2D(0,0,1920,1080) mipmapLevel:0 withBytes:mat.bytes bytesPerRow:1920];
}
struct Result {Tex color;id<MTLCommandBuffer> buf;};
Result draw(int frame,Tex tex){
 int j=0;
 while(j+1<list.size()&&frame>=list[j].end)j++;
 int a=j,b=j;auto const& cut=list[j];
 if(j>0 && frame<cut.start+.5*cut.span)a--;
 if(j+1<list.size()&&frame>=cut.end-.5*cut.endspan)b++;
 const Cut& first=list[a];const Cut& last=list[b];
 for(auto it=media.begin();it!=media.end();)if(it->first!=first.slug&&it->first!=last.slug)it=media.erase(it);else ++it;
 float blend=a==b?0:clamp(.5f+(frame-last.start+.5f)/max(1,last.span),0.f,1.f);
 Params p={{float(W),float(H),(frame+.5f)/24,blend},{},{},{float(last.op),float(last.act),float(first.look),float(last.look)},{first.drift,last.drift,float(a!=b),float(frame)}};
 auto f=sample(first,frame+.5,p.a);
 auto g=a==b?f:sample(last,frame+.5,p.b);if(a==b)memcpy(p.b,p.a,16);
 auto buf=[renderQueue commandBuffer];
 auto pass=[MTLRenderPassDescriptor renderPassDescriptor];pass.colorAttachments[0].texture=tex;pass.colorAttachments[0].loadAction=MTLLoadActionDontCare;pass.colorAttachments[0].storeAction=MTLStoreActionStore;
 auto enc=[buf renderCommandEncoderWithDescriptor:pass];
 [enc setRenderPipelineState:mixPipe];[enc setFragmentBytes:&p length:sizeof(p) atIndex:0];
 Tex images[]={f.x,f.y,g.x,g.y,title};
 for(int i=0;i<5;i++)[enc setFragmentTexture:images[i] atIndex:i];
 [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
 if(a!=b && (last.op=='N'||last.op=='B'||last.op=='D'||last.op=='S')){
  [enc setRenderPipelineState:glintPipe];[enc setVertexBytes:&p length:sizeof(p) atIndex:0];
  [enc setVertexTexture:f.x atIndex:0];[enc setVertexTexture:g.x atIndex:1];
  int count=(last.op=='N'?162000:last.op=='B'?92000:last.op=='D'?27000:46000);
  [enc drawPrimitives:MTLPrimitiveTypePoint vertexStart:0 vertexCount:count];
 }
 [enc endEncoding];[buf commit];return {tex,buf};
}
int main(int argc,char **argv){
 @autoreleasepool{
  if(argc<2)return 2;
  W=atoi(argv[1]);H=W*9/16;
  ifstream in("reel.txt");
  Cut c;while(in>>c.slug>>c.act>>c.kind>>c.op>>c.start>>c.end>>c.span>>c.endspan>>c.seed>>c.drift>>c.look)list.push_back(c);
  setup();
  if(argc<3)return 0;
  vector<int> frames;int n;
  if(string(argv[2])=="-"){while(cin>>n)frames.push_back(n);}
  else for(int k=atoi(argv[2]);k<atoi(argv[3]);k+=(argc>=5?atoi(argv[4]):1))frames.push_back(k);
  deque<Result> pipeline;
  vector<unsigned char> output(W*H*4);
  auto t0=chrono::steady_clock::now();
  auto finish=[&](){
   Result o=pipeline.front();pipeline.pop_front();
   [o.buf waitUntilCompleted];if(o.buf.error){fprintf(stderr,"%s\n",o.buf.error.localizedDescription.UTF8String);exit(2);}
   [o.color getBytes:output.data() bytesPerRow:4*W fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
   if(fwrite(output.data(),1,output.size(),stdout)!=output.size())exit(3);
   return o.color;
  };
  int nout=0;
  for(int f:frames)@autoreleasepool{
   Tex textureOut=pipeline.size()>=3?finish():texture(W,H,true);
   pipeline.push_back(draw(f,textureOut));++nout;
   if(nout%240==0)fprintf(stderr,"%d of %zu frames, %.1f s\n",nout,frames.size(),chrono::duration<double>(chrono::steady_clock::now()-t0).count());
  }
  while(!pipeline.empty())finish();
  return 0;
 }
}
