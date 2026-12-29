// ARKIES original modal garment test. Inspired by the documented approach in
// petergpt/cpp-3d-styles films/sora-in-cpp/shots/tokyo/drape.hpp (MIT).
// All constants, geometry and locomotion below are original test values.
// Units: metres, seconds. Deterministic preroll; no film/score assets.
#include <array>
#include <cmath>
#include <algorithm>
#include <iostream>
#include <iomanip>
#include <stdexcept>
constexpr double pi=3.141592653589793;
struct V {double x{},y{},z{}; V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};} V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};} V operator*(double s)const{return{x*s,y*s,z*s};}};
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
double len(V a){return sqrt(dot(a,a));}
V unit(V v){return v*(1/std::max(len(v),1e-12));}
double sm(double z){z=std::clamp(z,0.,1.);return z*z*(3-2*z);}
double lerp(double a,double b,double f){return a+(b-a)*f;}
struct Leg {V hip,knee,ankle;double heelPitch;bool planted;};
Leg gait(double t,int side){
 // Original variable-duration strides. Plant ankle world position until release.
 double cycle=.96;double off=side<0?0:.5;double f=t/cycle+off;double step=floor(f),u=f-step;
 double x=side*.095;double advance=.43, contact=.115;double world=advance*step;
 bool planted=u<.61;
 double swing=sm((u-.61)/.39);
 double forward=world+advance*swing;
 double lift=planted?0:.082*std::pow(std::sin(pi*(u-.61)/.39),2);
 double pitch=planted?lerp(-.12,.23,sm(u/.61)):lerp(.23,-.12,swing);
 V ankle{x,forward,.082+lift};
 V hip{x*.88,advance*(f-off)-contact,.82+.014*std::cos(4*pi*(f-off))};
 constexpr double A=.394,B=.402;V axis=unit(ankle-hip);double d=std::clamp(len(ankle-hip),std::abs(A-B)+1e-6,A+B-1e-6);
 // Hip follows the world gait; guarded two-link endpoint.
 ankle=hip+axis*d; V pole=unit(V{0,1,0}-axis*dot(V{0,1,0},axis));
 double along=(A*A-B*B+d*d)/(2*d);V knee=hip+axis*along+pole*sqrt(std::max(0.,A*A-along*along));
 return {hip,knee,ankle,pitch,planted};
}
struct Drape{
 static constexpr int R=10,C=24,N=R*C;
 std::array<V,N> p{},v{};
 void tick(double t,double dt){
  auto L=gait(t,-1),R0=gait(t,1);
  double sway=std::sin(2*pi*t/.96),load=0.5+0.5*std::cos(4*pi*t/.96);
  std::array<V,N> next=v;
  for(int y=1;y<R;y++){
   double h=double(y)/(R-1),hang=sm(h);
   for(int x=0;x<C;x++){
    int i=y*C+x,up=i-C,down=y==R-1?i:i+C,left=y*C+(x+C-1)%C,right=y*C+(x+1)%C;
    double a=2*pi*x/C,front=std::max(0.,std::cos(a));
    // Pressure estimated from our actual posed test legs relative to each hip,
    // rather than copying the source film timing.
    double kneeAdvance=std::max(0.,(std::sin(a)>0?R0.knee.y-R0.hip.y:L.knee.y-L.hip.y));
    V demand{hang*(.023*front*kneeAdvance/.22+.007*load),-.006*hang*load,.013*hang*sway};
    V vertical=p[up]+p[down]-p[i]*2,across=p[left]+p[right]-p[i]*2;
    V accel=vertical*(137-35*h)+across*57+(demand-p[i])*96-v[i]*9.2;
    next[i]=v[i]+accel*dt;
   }
  }
  for(int i=C;i<N;i++){v[i]=next[i];p[i]=p[i]+v[i]*dt;}
 }
 static Drape at(double t){Drape s;constexpr double dt=1./120;for(int i=239;i>=0;i--)s.tick(t-i*dt,dt);return s;}
 V sample(double u,double h)const{
  double x=(u-floor(u))*C,y=std::clamp(h,0.,1.)*(R-1);int a=int(x)%C,b=(a+1)%C,c=int(y),d=std::min(c+1,R-1);
  return (p[c*C+a]*(1-(x-floor(x)))+p[c*C+b]*(x-floor(x)))*(1-(y-c))+(p[d*C+a]*(1-(x-floor(x)))+p[d*C+b]*(x-floor(x)))*(y-c);
 }
};
int main(){
 std::cout<<std::setprecision(12);
 double maxBone=0,root=0,peak=0,det=0,peakFrameDelta=0;V prev{};
 for(int frame=0;frame<120;frame++){
  double t=frame/24.;auto cloth=Drape::at(t);auto again=Drape::at(t);
  for(int i=0;i<Drape::N;i++)det=std::max(det,len(cloth.p[i]-again.p[i]));
  for(int x=0;x<Drape::C;x++)root=std::max(root,len(cloth.p[x]));
  for(int side:{-1,1}){auto leg=gait(t,side);maxBone=std::max({maxBone,std::abs(len(leg.hip-leg.knee)-.394),std::abs(len(leg.knee-leg.ankle)-.402)});}
  auto k=cloth.sample(.12,1.);peak=std::max(peak,len(k));if(frame)peakFrameDelta=std::max(peakFrameDelta,len(k-prev));prev=k;
 }
 std::cout<<"{\"frames\":120,\"fixed_waist_drift_m\":"<<root<<",\"determinism_error_m\":"<<det<<",\"max_bone_length_error_m\":"<<maxBone<<",\"peak_hem_offset_m\":"<<peak<<",\"max_sample_frame_delta_m\":"<<peakFrameDelta<<",\"scope\":\"standalone synthetic modal cloth and IK test; no native wardrobe or video approval\"}\n";
 return (root<1e-12&&det<1e-12&&maxBone<1e-8&&peak>.001&&peak<.08)?0:1;
}
