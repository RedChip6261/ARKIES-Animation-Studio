// Field study. Source timing is 24 exposures per second. 48 kHz stereo.
#include <iostream>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <fstream>
#include <vector>
using namespace std;
static constexpr int rate=48000, frames=302, N=frames*2000;
static constexpr double tau=6.283185307179586;
struct Pair { double l=0,r=0;};
using Bus=vector<Pair>;
Bus bus(N);
static uint32_t seed=54799u;
double noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed*(1./2147483648.)-1.;}
double smooth(double t){t=max(0.,min(1.,t));return t*t*(3-2*t);}
int pos(double f){return lround(f*2000);}
void put(int n,double x,double pan=0){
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
void air(double a,double b,double level,double pan,double pitch=1.){
 int n=pos(b-a); double h=0,l=0,w=0;
 for(int j=0;j<n;j++){
  double x=double(j)/n;
  double env=pow(sin(x*3.14159265),2.8);
  double q=noise();double cut=pitch*(.024+.146*env);
  h+=(q-h)*cut;l+=(h-l)*.025;w+=(l-w)*.02;
  put(pos(a)+j,level*(h-l+1.12*(l-w))*env,(x-.5)*pan);
 }
}
void strike(double f,double p,int k){
 double d=k==0?2.4:4;
 air(f-d,f+1.22,.56+.1*k,p,.89);
 thud(f,.65+.07*k,119-k*9,.13,false);
 double hi=0,md=0,prev=0;
 for(int j=0;j<rate*.67;j++){
  double t=j/double(rate), x=noise();
  double v=(k+3)*.032*exp(-6*t);
  hi+=(x-hi)*.72;md+=(hi-md)*.12;
  double z=(hi-md)*exp(-164*t)*.37 + .34*md*exp(-18*t);
  double layer= v*(sin(tau*(291+18*k)*t)+sin(tau*527.7*t)*.26);
  if(noise()>.9972)prev=noise();
  prev*=.953;
  put(pos(f)+j,smooth(t/.0014)*(z+layer+.14*prev*exp(-6*t)),.19);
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
void ambience(){
 for(int j=0;j<2;j++){
  double a=0,b=0,c=0,h=0,m=0;
  for(int i=0;i<N;i++){
   double t=i/double(rate);double z=noise();a+=(z-a)*.019;b+=(a-b)*.006;c+=(b-c)*.005;
   h+=(z-h)*.38;m+=(h-m)*.14;
   double wind=(a-c)*.103+(b-c)*.48;
   put(i,(wind+.009*(h-m))*(.75+.26*sin(1.7*t+.53*j)+.16*sin(.8*t+1.3)),j?.92:-.92);
  }
 }
 for(int n=0;n<6;n++){
  double f[]={4,8.6,11.2,35,41,164};
  for(int i=0;i<8300;i++){
   double t=i/8300.;
   double ph=tau*(1950+n*50+164*sin(t*3.5))*(i/double(rate));
   put(pos(f[n])+i,.0076*sin(t*tau/2)*sin(ph),n<3?-.64:.51);
  }
 }
}
void music(){
 for(int i=0;i<N;i++){
  double t=i/double(rate);double phase=tau*t*73.4162+.17*sin(t*1.7);
  double gain=(.38+.4*smooth(t*.42)+.22*smooth((t-6)*2))*(1-.57*smooth((t-4.85)*3)+.57*smooth((t-6)*3));
  double wave=sin(phase)*.048+sin(phase*1.4983)*.021+sin(phase*2.001)*.014+sin(phase*3.003)*.006;
  put(i,gain*wave,.21*sin(.71*t));
 }
 double r[]={293.665,440,587.33,698.45,659.25,440,293.665,392,440,587.33,440,587.33};
 double k[]={1,19,36,55,66,97,124,131,146,164,178,244};
 for(int j=0;j<12;j++)pluck(k[j],r[j],j<6?.052:.04,j%2?.38:-.36);
 for(int j=0;j<10;j++){
  double f[]={58,72,86,100,145,189.5,215,240,266.5,292};
  thud(f[j],.11,152-(j%3)*17,-.44,false);
 }
}
void word(ofstream& f,unsigned v,int n){while(n--){f.put(char(v&255));v>>=8;}}
void printMix(string path){
 // One early reflection cluster and a low short diffuse return.
 Bus wet(N);
 for(int n=0;n<N;n++){
  for(int d:{1531,2441,3580,5357}){
   if(n<d)continue;
   auto& a=bus[n-d];auto& b=wet[n-d];
   wet[n].l+=.044*a.r+.165*b.r;
   wet[n].r+=.044*a.l+.165*b.l;
  }
 }
 double peak=0,rms=0;
 for(int n=0;n<N;n++){
  double gain=smooth((n+1)/460.)*smooth((N-n)/6200.);
  bus[n].l+=wet[n].l;bus[n].r+=wet[n].r;
  for(double* p:{&bus[n].l,&bus[n].r}){
   *p=.867*tanh(*p*1.72*gain);peak=max(peak,abs(*p));rms+=(*p)*(*p);
  }
 }
 ofstream f(path,ios::binary);f.write("RIFF",4);word(f,36+N*4,4);f.write("WAVEfmt ",8);
 word(f,16,4);word(f,1,2);word(f,2,2);word(f,rate,4);word(f,rate*4,4);word(f,4,2);word(f,16,2);
 f.write("data",4);word(f,N*4,4);
 for(auto p:bus)for(double s:{p.l,p.r})word(f,uint16_t(lround(32767*s)),2);
 cout<<path<<": peak "<<20*log10(peak)<<" dBFS; RMS "<<10*log10(rms/(2*N))<<" dBFS"<<endl;
}
int main(){
 ambience();music();
 int i=0;
 for(int f:{0,12,24,36,48})thud(f,.288+.03*noise(),136+7*noise(),(i++%2?.09:-.09),true);
 for(int f:{60,68,76,84,92,100,108,114}){
  thud(f,.374+.024*noise(),129+8*noise(),i++%2?.105:-.105,true);
  air(f-3.9,f+1,.062,.43);
 }
 air(115,122,.14,.66);air(121,135,.293,-.48,.86);air(137,145,.275,.44);
 thud(144,.63,97,-.04,false);thud(144.39,.32,173,-.28,true);
 air(144,152,.136,.7,.7);air(171,180,.115,.32,.75);thud(175,.25,123,-.09,true);
 for(int j=0;j<4;j++){double t[]={189.5,215,266.5,292};strike(t[j],-1.1,j);}
 air(233,247,.09,-.61,.88);air(252,266,.126,.67,.51);
 printMix("score.wav");
}
