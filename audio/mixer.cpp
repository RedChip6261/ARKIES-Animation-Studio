// ARKIES timeline mixer. Adapts thud, air, strike and pluck from tools/sound.cpp.
// All capture frames now use 48 Hz, with 1000 stereo samples per frame.
#include <string>
#include <stdexcept>
#include <limits>
#include <iostream>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <fstream>
#include <vector>
using namespace std;
static constexpr int rate=48000, block=480, per=1000;
static int N;
static constexpr double tau=6.283185307179586;
struct Pair { float l=0,r=0;};
using Bus=vector<Pair>;
Bus bus;
vector<float> activity;
static uint32_t seed=54799u;
double noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed*(1./2147483648.)-1.;}
double smooth(double t){t=max(0.,min(1.,t));return t*t*(3-2*t);}
int pos(double f){return lround(f*per);}
void put(int n,double x,double pan=0){
 pan=clamp(pan,-1.,1.);
 if(n>=0&&n<N){bus[n].l+=x*sqrt(1-pan);bus[n].r+=x*sqrt(1+pan);}
}
void thud(double f,double strength,double tone,double pan,bool step){
 double a=0,b=0,z=0,h=0;
 for(int j=0;j<rate*.61;j++){
  double t=j/double(rate);double u=noise();
  a+=(u-a)*.21;b+=(a-b)*.028;z+=(u-z)*.75;h+=(b-h)*.012;
  double ph=tau*(tone*t+.84*(1-exp(-94*t)));
  double wood=sin(ph)+.33*sin(ph*1.813)+.13*sin(ph*2.957+.2);
  double scuff=(u*.12+z*.48-a*.52+b*.31)*exp(-44*t)+.46*(b-h)*exp(-16*t);
  double tap=(step?.431:.34)*exp(-t*(step?33:16))*wood;
  double low=sin(tau*(54*t+.1*(1-exp(-85*t))))*exp(-t*(step?29.:9.));
  double fine=(z-a)*exp(-abs(t-.033)*104.)*.42;
  put(pos(f)+j,strength*smooth(t/.0018)*((step?.52:1.)*scuff+tap+(step?.62:1.)*fine+(step?.24:.69)*low),pan);
 }
}
void air(double a,double b,double level,double pan,double pitch=1.,double center=0.){
 int n=pos(b-a); double h=0,l=0,w=0;
 for(int j=0;j<n;j++){
  double x=double(j)/n;
  double env=pow(sin(x*3.14159265),2.8);
  double q=noise();double cut=pitch*(.024+.146*env);
  h+=(q-h)*cut;l+=(h-l)*.025;w+=(l-w)*.02;
  put(pos(a)+j,level*(h-l+1.12*(l-w))*env,center+(x-.5)*pan);
 }
}
void strike(double f,double p,int k,double gain){
 double d=k==0?4.8:8;
 air(f-d,f+2.44,gain*(.56+.1*k),-.76,.89,p);
 thud(f,gain*(.65+.07*k),119-k*9,p,false);
 double hi=0,md=0,prev=0;
 for(int j=0;j<rate*.67;j++){
  double t=j/double(rate), x=noise();
  double v=(k+3)*.032*exp(-6*t);
  hi+=(x-hi)*.72;md+=(hi-md)*.12;
  double z=(hi-md)*exp(-164*t)*.37 + .34*md*exp(-18*t);
  double layer= v*(sin(tau*(291+18*k)*t)+sin(tau*527.7*t)*.26);
  if(noise()>.9972)prev=noise();
  prev*=.953;
  put(pos(f)+j,gain*smooth(t/.0014)*(z+layer+.14*prev*exp(-6*t)),p);
 }
}
void pluck(double f,double hz,double a,double pan){
 for(int i=0;i<rate*3;i++){
  double t=i/double(rate),u=tau*hz*t;
  double pick=sin(u+.55*sin(u*2)*exp(-t*6))+.32*sin(u*2.003+.1)+.17*sin(u*3.99-.1)*exp(-3*t);
  double bell=sin(u*5.13)*.054+sin(u*2.68)*.11;
  put(pos(f)+i,a*(pick+bell)*smooth(t/.006)*exp(-t*2.76),pan);
 }
}
static_assert(sizeof(Pair)==8 && numeric_limits<float>::is_iec559,"Requires IEEE 754 floats");
void tone(int f,double hz,double gain,double pan,double attack,double decay,double length){
 int n=f*per;
 for(int i=0;i<min(N-n,int(rate*length));i++){
  double t=i/double(rate),phi=tau*hz*t;
  double env=smooth(t/attack)*exp(-t/decay)*smooth((length-t)/.09);
  double wave=sin(phi)+.32*sin(phi*2.003+.1)+.13*sin(phi*3.99-.1)*exp(-3*t);
  put(n+i,gain*wave*env,pan);
 }
}
void fire(int f,const string& kind,double g,double p){
 if(kind=="step")thud(f,.47*g,125+noise()*9,p,true);
 else if(kind=="impact")thud(f,.60*g,95,p,false);
 else if(kind=="strike")strike(f,p,1,g);
 else if(kind=="swish")air(f-4,f+5,.67*g,.85,1.2,p);
 else if(kind=="cloth"){air(f-1,f+8,.42*g,.3,2.7,p);air(f+4,f+10,.28*g,.37,2.1,p);}
 else if(kind=="pluck")pluck(f,293.665,.131*g,p);
 else if(kind=="heartbeat"){thud(f,.21*g,64,p,false);thud(f+7.4,.125*g,74,p,false);}
 else if(kind=="bell"){
  double r[]={1.,1.503,2.024,2.76,3.94,4.61};int i=0;
  for(double q:r){tone(f,440*q,.117*g/(1+i),p,.003,1.3/(1+i*.59),4.4);i++;}
 }else if(kind=="spark"){
  for(int k=0;k<6;k++){double pitch=885*(1+.25*k+.074*noise());tone(f+k,pitch,.076*g/(1+.4*k),p+.28*noise(),.0016,.28,.99);}
 }else if(kind=="hum"){
  tone(f,146.832,.112*g,p,.18,1.55,3.45);tone(f,220.0,.079*g,p,.33,1.3,3.48);
  tone(f,586.73,.049*g,p,.41,1.65,3.37);
 }else if(kind=="water"){
  air(f,f+48,.20*g,.3,1.85,p);
  for(int k=0;k<24;k++){
   double h=580+330*noise();int delay=int(k*1415+195*noise());
   for(int j=0;j<5400;j++){
    double t=j/double(rate);
    put(f*per+delay+j,.05*g*sin(tau*h*(t+t*t*3.35))*smooth(t/.003)*exp(-43*t),p+.23*sin(k*1.2));
   }
  }
 }else if(kind=="thunder"){
  thud(f,.39*g,49,p,false);air(f,f+96,.48*g,.59,.085,p);
  for(int i=0;i<6;i++){double h=45+4*noise();tone(f+i*9,h,.19*g/(i+1),p+.22*noise(),.026,.68,2.6);}
 }else throw runtime_error("Unknown cue "+kind);
}
void atmosphere(int ep){
 // Decorrelated breeze, a tonic-panchama drone and moving harmonics.
 double a=0,b=0,c=0,d=0;
 double tonic=ep%3==1?73.4162:(ep%3==2?82.4069:65.4064);
 for(int i=0;i<N;i++){
  double t=double(i)/rate;
  a+=(noise()-a)*.014;b+=(a-b)*.005;
  c+=(noise()-c)*.016;d+=(c-d)*.0055;
  double level=.094+.05*sin(.36*t)+.019*sin(1.37*t);
  double phase=tau*tonic*t+.11*sin(1.07*t);
  double drone=sin(phase)*.038+sin(phase*1.4983)*.021+sin(phase*2.001)*.016+sin(phase*3.003)*.006;
  double env=.69+.16*sin(.49*t)+.11*sin(1.41*t);
  bus[i].l=float((a+.9*b)*level+drone*env);
  bus[i].r=float((c+.9*d)*level+drone*(1.34-env));
 }
 // Melodic phrases with variable rests, ornaments and cadences.
 const double ratios[]={1.,1.125,1.2,1.333333,1.5,1.6,1.8,2.};
 const int phrases[][7]={{0,2,3,4,2,1,0},{4,7,6,4,3,2,3},{7,6,4,3,4,2,0},{0,4,2,3,7,6,4},{2,4,3,4,6,7,4},{4,3,2,1,2,1,0}};
 for(int j=0,n=19;n*per<N;j++){
  int phrase=(ep+j*5+int(noise()*2+3))%6;
  int count=3+int((1+noise())*2.4);
  double pan=noise()*.32,beat=(.68+.18*noise());
  for(int i=0;i<count&&n*per<N;i++){
   double pitch=ratios[phrases[phrase][i]]*tonic*4;
   pluck(n,pitch,.063+.016*noise(),pan);
   if(i==0||i==count-1)tone(n+1,pitch*.501,.042,-pan,.11,.86,3.2);
   if(i==1&&j%3==1)thud(n,.067,134,-pan,true);
   n+=int(48*beat*(noise()>.43?1.8:1.0));
  }
  n+=int(48*(2.1+1.3*noise()));
 }
}
// Wet processing only on generated layers, no second score on the master.
void room(){
 Pair wet[5400]{};
 for(int n=0;n<N;n++){
  Pair w{};
  for(int d:{1531,2441,3580,5357})if(n>=d){
   auto a=bus[n-d],b=wet[(n-d)%5400];
   w.l+=.041f*a.r+.125f*b.r;
   w.r+=.041f*a.l+.125f*b.l;
  }
  wet[n%5400]=w;
  bus[n].l+=w.l;bus[n].r+=w.r;
 }
}
void mix(const string &path,bool master){
 ifstream stream(path,ios::binary|ios::ate);
 if(!stream||stream.tellg()!=streamoff(N*sizeof(Pair)))throw runtime_error("Incorrect stereo stem length");
 stream.seekg(0);Bus stem(N);
 stream.read(reinterpret_cast<char*>(stem.data()),N*sizeof(Pair));
 if(!stream)throw runtime_error("Could not read stereo stem");
 if(master){
  for(int i=0;i<N;i++){
   bus[i].l+=stem[i].l*1.41254f;bus[i].r+=stem[i].r*1.41254f;
  }
  return;
 }
 int blocks=(N+block-1)/block;
 vector<double> detector(blocks,0);
 for(int i=0;i<blocks;i++){
  double energy=0;int a=i*block,b=min(N,a+block);
  for(int k=a;k<b;k++)energy+=(stem[k].l*stem[k].l+stem[k].r*stem[k].r)*.5;
  detector[i]=smooth((sqrt(energy/(b-a))-.004)/.028);
 }
 double follow=0,duck=0;
 for(int i=0;i<N;i++){
  int idx=i/block;
  // 40 ms look-ahead with slow recovery across quiet syllables.
  if(i%block==0)follow=*max_element(detector.begin()+idx,detector.begin()+min(blocks,idx+5));
  duck+=(follow-duck)*(follow>duck?.0028:.000103);
  double level=1.-.73*duck;
  bus[i].l=float(bus[i].l*level+stem[i].l);
  bus[i].r=float(bus[i].r*level+stem[i].r);
  activity[i/per]=max(activity[i/per],float(detector[idx]));
 }
}
void word(ofstream& f,unsigned v,int n){while(n--){f.put(char(v&255));v>>=8;}}
double limited(double x){
 double y=abs(x);
 return y<=.77?x:copysign(.77+.14*tanh((y-.77)/.14),x);
}
void writeMix(const string &path,const string &meters,bool master){
 ofstream f(path,ios::binary);ofstream report(meters);
 if(!f||!report)throw runtime_error("Audio files not writable");
 f.write("RIFF",4);word(f,36+4*N,4);f.write("WAVEfmt ",8);word(f,16,4);word(f,1,2);
 word(f,2,2);word(f,rate,4);word(f,4*rate,4);word(f,4,2);word(f,16,2);f.write("data",4);word(f,N*4,4);
 double peak=0,square=0,maxFrame=0;
 vector<int16_t> buffer(2*per);
 for(int i=0;i<N;i++){
  double fade=smooth((i+1)/260.)*smooth((N-i)/(master?600.:4700.));
  int offset=(i%per)*2;
  for(double x:{bus[i].l,bus[i].r}){
   if(!isfinite(x))throw runtime_error("Nonfinite audio");
   double y=limited(x*fade);
   square+=y*y;peak=max(peak,abs(y));maxFrame=max(maxFrame,abs(y));
   buffer[offset++]=int16_t(lround(32767*y));
  }
  if((i+1)%per==0){
   report<<maxFrame<<' '<<activity[i/per]<<'\n';maxFrame=0;
   f.write(reinterpret_cast<char*>(buffer.data()),4*per);
  }
 }
 f.flush();report.flush();
 if(!f||!report)throw runtime_error("Audio write failed");
 cout<<"{\"samplesPerChannel\":"<<N<<",\"peak\":"<<peak<<",\"rms\":"<<sqrt(square/(2*N))<<"}\n";
}
int main(int argc,char**argv)try{
 if(argc!=9)throw runtime_error("mixer frames episode mode cues.txt stem.raw|- output.wav meters.txt seed");
 int frames=stoi(argv[1]),episode=stoi(argv[2]);
 if(frames<1||frames>28800)throw runtime_error("Expected 1 to 28800 frames");
 uint16_t one=1;if(*reinterpret_cast<unsigned char*>(&one)!=1)throw runtime_error("Little-endian processor required");
 N=frames*per;
 bus.resize(N);activity.assign(frames,0);
 string mode=argv[3];
 if(mode!="master"&&mode!="score"&&mode!="takes")throw runtime_error("Invalid mix mode");
 uint32_t base=uint32_t(stoul(argv[8]));seed=base|1;
 if(mode!="master")atmosphere(episode);
 ifstream cues(argv[4]);if(!cues)throw runtime_error("No cue file");
 int at;string kind;double gain,pan;
 while(cues>>at>>kind>>gain>>pan){
  if(at<0||at>=frames||!isfinite(gain)||gain<0||gain>2||!isfinite(pan)||abs(pan)>1)throw runtime_error("Cue out of range");
  seed=(base^(uint32_t(at+1)*2654435761u))|1;
  fire(at,kind,gain,pan);
 }
 if(!cues.eof())throw runtime_error("Malformed cue list");
 room();
 if(mode!="score")mix(argv[5],mode=="master");
 writeMix(argv[6],argv[7],mode=="master");return 0;
}catch(const exception &e){cerr<<"Mixer: "<<e.what()<<'\n';return 1;}
