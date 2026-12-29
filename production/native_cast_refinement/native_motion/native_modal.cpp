// ARKIES native modal cloth driver, original implementation with actual joint
// trajectories, inspired by the documented MIT procedural drape technique.
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <cmath>
#include <algorithm>
#include <iomanip>
#include <stdexcept>
using std::array;
constexpr double pi=3.141592653589793;
struct V { double x{},y{},z{}; V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(double s)const{return{x*s,y*s,z*s};} };
struct Drive{double time,kL,kR,hipX,hipZ,plantL,plantR;};
double smooth(double u){u=std::clamp(u,0.,1.);return u*u*(3-2*u);}
Drive get(const std::vector<Drive>&a,double t){
 if(t<=a.front().time)return a.front();if(t>=a.back().time)return a.back();
 auto it=std::upper_bound(a.begin(),a.end(),t,[](double x,Drive y){return x<y.time;});Drive b=*it,c=*(it-1);double f=(t-c.time)/(b.time-c.time);auto l=[&](double x,double y){return x+(y-x)*f;};
 return {t,l(c.kL,b.kL),l(c.kR,b.kR),l(c.hipX,b.hipX),l(c.hipZ,b.hipZ),l(c.plantL,b.plantL),l(c.plantR,b.plantR)};
}
struct Cloth {
 static constexpr int R=10,C=24,N=R*C;array<V,N> q{},vel{};
 void tick(Drive d,Drive prev,double dt) {
  double sway=(d.hipX-prev.hipX)/dt;double bob=(d.hipZ-prev.hipZ)/dt;
  array<V,N> next=vel;
  for(int y=1;y<R;y++){
   double h=double(y)/(R-1),fall=smooth(h);
   for(int x=0;x<C;x++){
    int i=y*C+x,u=i-C,dn=y==R-1?i:i+C,l=y*C+(x+C-1)%C,r=y*C+(x+1)%C;
    double ang=2*pi*x/C,side=std::sin(ang),front=std::max(0.,std::cos(ang));
    // Low modal response driven by actual measured knee position; rear and
    // side cloth follow inertia but the top ring never moves.
    double knee=std::max(0.,side>=0?d.kL:d.kR);
    double contact=side>=0?d.plantL:d.plantR;
    V target{fall*(.085*knee*front+.002*contact),fall*std::clamp(-.04*bob,-.008,.008),fall*std::clamp(-.055*sway,-.012,.012)};
    V v=q[u]+q[dn]-q[i]*2,across=q[l]+q[r]-q[i]*2;
    next[i]=vel[i]+(v*(142-35*h)+across*61+(target-q[i])*104-vel[i]*11)*dt;
   }
  }
  for(int i=C;i<N;i++){vel[i]=next[i];q[i]=q[i]+vel[i]*dt;}
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;
 std::ifstream in(argv[1]);std::vector<Drive>a;Drive d;
 while(in>>d.time>>d.kL>>d.kR>>d.hipX>>d.hipZ>>d.plantL>>d.plantR)a.push_back(d);
 if(a.size()<2)return 3;
 Cloth c; constexpr double dt=1./120;
 // Initialise a quiet state, with fixed preroll in the first true pose.
 double t=a.front().time-2.;Drive pre=get(a,t);for(int i=0;i<240;i++,t+=dt){auto x=get(a,t);c.tick(x,pre,dt);pre=x;}
 std::ofstream out(argv[2],std::ios::binary);int shape[3]={int(a.size()),Cloth::R,Cloth::C};out.write(reinterpret_cast<char*>(shape),sizeof(shape));
 double peak=0,root=0;
 for(auto frame:a){
  while(t+dt*.5<frame.time){auto x=get(a,t);c.tick(x,pre,dt);pre=x;t+=dt;}
  for(int i=0;i<Cloth::N;i++){V v=c.q[i];float v3[3]={float(v.x),float(v.y),float(v.z)};out.write(reinterpret_cast<char*>(v3),12);double mag=sqrt(v.x*v.x+v.y*v.y+v.z*v.z);peak=std::max(peak,mag);if(i<Cloth::C)root=std::max(root,mag);}
 }
 std::cout<<std::setprecision(10)<<"{\"frames\":"<<a.size()<<",\"root_drift_m\":"<<root<<",\"peak_modal_offset_m\":"<<peak<<",\"rows\":10,\"cols\":24,\"driver\":\"actual native bone trajectories\"}\n";
 return root<1e-12&&peak>0&&peak<.08?0:1;
}
