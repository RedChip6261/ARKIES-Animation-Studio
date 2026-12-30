// ARKIES actual-mesh C++ cel renderer. Adapted light-band and depth-ink principles
// from petergpt/cpp-3d-styles #136, MIT; source attribution in README / LICENSE.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct V{float x=0,y=0,z=0;V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(float s)const{return{x*s,y*s,z*s};}V operator/(float s)const{return *this*(1.f/s);}};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} V norm(V a){return a/(sqrtf(dot(a,a))+1e-12f);}
float sat(float x){return clamp(x,0.f,1.f);} float sm(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);} V mix(V a,V b,float t){return a*(1-t)+b*t;} V mult(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
struct Tri{V p[3],n[3],col[3];float metal;uint32_t oid;};
struct Proj{float x,y,d;};
struct Camera{V center,right,up,view;float scale;int w,h;Proj project(V p)const{V q=p-center;return{w*.5f+dot(q,right)*scale,h*.5f-dot(q,up)*scale,dot(q,view)};}};
float edge(Proj a,Proj b,float x,float y){return (x-a.x)*(b.y-a.y)-(y-a.y)*(b.x-a.x);}
template<class F> void raster(const Camera& c,const Tri& t,F fn) {
    Proj p[3]={c.project(t.p[0]),c.project(t.p[1]),c.project(t.p[2])};
    float ar=edge(p[0],p[1],p[2].x,p[2].y); if(fabs(ar)<.0001f)return;
    int x0=max(0,int(floorf(min({p[0].x,p[1].x,p[2].x})))), x1=min(c.w-1,int(ceilf(max({p[0].x,p[1].x,p[2].x}))));
    int y0=max(0,int(floorf(min({p[0].y,p[1].y,p[2].y})))), y1=min(c.h-1,int(ceilf(max({p[0].y,p[1].y,p[2].y}))));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
        float a=edge(p[1],p[2],x+.5f,y+.5f)/ar,b=edge(p[2],p[0],x+.5f,y+.5f)/ar,g=1-a-b;
        if(a>=-1e-5f&&b>=-1e-5f&&g>=-1e-5f)fn(y*c.w+x,a,b,g,a*p[0].d+b*p[1].d+g*p[2].d);
    }
}
// ARC3 indexed native mesh cache. All positions and normals are evaluated per frame.
// The approved Three.js actors retessellate, so each pose can have its own topology.
#include <cstring>
#include <cstdio>
struct Surface{V color;float group;};
struct PN{V p,n;};
struct Face{uint32_t v[3];};
struct Scene{
 uint32_t nv,nt,nf;V center;float height;V eye;
 vector<Surface> surf;vector<Face> faces;vector<PN> pose;
 bool load(istream& in){
    char k[4];in.read(k,4);if(!in.gcount())return false;
    if(memcmp(k,"ARC3",4))throw runtime_error("bad ARC header");
    in.read((char*)&nv,4);in.read((char*)&nt,4);in.read((char*)&nf,4);
    in.read((char*)&center,12);in.read((char*)&height,4);in.read((char*)&eye,12);
    if(nv>4000000||nt>8000000||nv==0||!nf||height<=0)throw runtime_error("bad counts");
    surf.resize(nv);faces.resize(nt);pose.resize(nv);
    in.read((char*)surf.data(),nv*sizeof(Surface));in.read((char*)faces.data(),nt*sizeof(Face));
    if(!in)throw runtime_error("short cache");for(auto& t:faces)for(auto i:t.v)if(i>=nv)throw runtime_error("index");
    return true;
 }
 void read(istream&in){in.read((char*)pose.data(),nv*sizeof(PN));if(!in)throw runtime_error("short frame");}
 Tri tri(Face f){
    Tri t;for(int i=0;i<3;++i){uint32_t j=f.v[i];t.p[i]=pose[j].p;t.n[i]=pose[j].n;t.col[i]=surf[j].color;}
    t.oid=unsigned(surf[f.v[0]].group);return t;
 }
};
float sq(float v){return v*v;}
float fr(float x){return x-floorf(x);}
float hash1(float x){return fr(sinf(x*13.713f+71.4f)*4187.518f);}
float hill(float x){
 float i=floorf(x);return hash1(i)+(hash1(i+1)-hash1(i))*sm(0,1,x-i);
}
V backdrop(float u,float v,float aspect,float shift,float shade,bool studio,float base){
 float x=(u-.5f)*aspect,y=v;
 if(studio){
  V c=mix({.995,.951,.856},{.83,.733,.649},sm(.08,1,v)*.84f);
  c=c-V{.055,.049,.035}*(sq(2*u-1)+.35f*sq(2*v-1));
  return c-V{.36,.314,.256}*shade;
 }
 // Amber dawn in a mountain valley. Profile layers are sampled in camera space.
 float sun=x-.245f*aspect-shift;
 float rad=sqrtf(sq(sun)+sq(y-.28f));
 V sky=mix({.39,.35,.48},{.943,.584,.449},sm(-.05,.32,y));
 sky=mix(sky,{1,.863,.64},sm(.24,.53,y));
 sky=sky+V{.21,.218,.165}*(1.f-sm(.03,.39,rad));
 sky=mix(sky,{1,.978,.83},1-sm(.056,.061,rad));
 for(int l=0;l<3;l++){
  float k=x+shift*(1+l*.7f)+l*36.6f;
  float e=.457f+.095f*l-.133f*hill(7*k)-.052f*hill(19*k)-.018f*hill(114*k)-.009f*hill(233*k);
  float delta=y-e;
  V peak=mix(V{.775,.532,.494},V{.355,.343,.444},l*.46f);
  V layer=mix(peak,{1,.79,.60},.78f*sm(.335f+.092f*l,.56f+.088f*l,y));
  sky=mix(sky,layer,sm(-.004,.005,delta));
 }
 float horizon=base-.136f;
 // Inlaid terrace rings projected onto the floor, with low-contrast stone grain.
 V floor=mix({.826,.616,.5},{.395,.307,.365},sm(horizon,1,y));
 float rr=sqrtf(sq(x)+sq((y-base)*6));
 float rings=1-sm(.0006f,.0029f,min(abs(rr-.227f),abs(rr-.242f)));
 floor=floor+V{.108,.075,.046}*(rings+.4f*hill(y*258.f+hill(x*9.f)));
 
 V c=mix(sky,floor,sm(horizon-.038,horizon+.022,y));
 c=c-V{.32,.273,.223}*shade;
 return c*(1-.095f*(sq(u-.5f)+sq(y-.47f)));
}
void render(Scene&s,const string& path,int w,int h,float deg,int ss,string mode,int frn){
 bool close=mode=="face"||mode=="look",animation=mode=="move"||mode=="look";
 bool studio=mode=="plain"||mode=="ref";
 int W=w*ss,H=h*ss,n=W*H;
 auto height=s.height;
 float a=deg*.0174532925f;
 V view{sin(a),-cos(a),0},right=norm(cross({0,0,1},view)),up{0,0,1};
 V center=s.center;
 float scale=H*(animation?.832f:.888f)/height;
 bool small=height<.7f;
 if(small)scale=min(scale,W*.746f/height);
 if(close){
  center=s.eye+V{0,.044f*height,-height*(small?.064f:.016f)};
  scale=min(H/(height*(small?.59f:.258f)),W/(height*(small?.7f:.265f)));
  if(mode=="look")scale*=.94f+.085f*sm(0,75,frn);
 }
 Camera camera{center,right,up,view,scale,W,H};
 V L=norm(view*.91f-right*.54f+up*.745f);
 V R=norm(cross({0,0,1},L));
 int S=animation?448:976;
 Camera occl{s.center,R,norm(cross(L,R)),L,S/(height*1.34f),S,S};
 const float neg=-1e8f;
 vector<float> shadow(S*S,neg),depth(n,neg);
 vector<uint32_t>id(n);
 vector<V> base(n),normal(n);
 for(auto&f:s.faces){
  Tri t=s.tri(f);
  raster(occl,t,[&](int i,float,float,float,float d){shadow[i]=max(shadow[i],d);});
  raster(camera,t,[&](int i,float u,float v,float z,float d){
    if(d<=depth[i])return;depth[i]=d;id[i]=t.oid;normal[i]=norm(t.n[0]*u+t.n[1]*v+t.n[2]*z);
    base[i]=t.col[0]*u+t.col[1]*v+t.col[2]*z;
  });
 }
 vector<unsigned char> out(w*h*3);size_t fill=0,cut=0;float ground=.5f+height*.5f*scale/H;
 for(int y0=0;y0<h;y0++)for(int x0=0;x0<w;x0++){
  V sum{};
  float u=(x0+.5f)/w,v=(y0+.5f)/h;
  float shift=animation?frn*.00048f:0;
  float shadowOpacity=close?0:.73f*expf(-sq((u-.5f)*W/scale/height/.194f)-sq((v-ground)*H/scale/height/.0185f));
  V bg=backdrop(u,v,W/float(H),shift,shadowOpacity,studio,close?1.4f:ground);
  if(!studio){
   unsigned hash=unsigned(y0*w+x0)*17231687u;hash^=hash>>9;
   bg=bg+V{1,.88f,.80f}*((float(hash&255)/255.f-.5f)*.013f);
  }
  for(int yy=0;yy<ss;yy++)for(int xx=0;xx<ss;xx++){
    int x=x0*ss+xx,y=y0*ss+yy,i=y*W+x;
    if(!id[i]){sum=sum+bg;continue;}
    fill++;if(!close&&(!x||x==W-1||!y||y==H-1))cut++;
    V p=center+right*((x+.5f-W*.5f)/scale)+up*((H*.5f-y-.5f)/scale)+view*depth[i];
    V N=normal[i];if(dot(N,view)<0)N=N*-1.f;
    float nd=sat(dot(N,L)),facing=sat(dot(N,view)),vis=0;auto sp=occl.project(p);
    int sx=int(sp.x),sy=int(sp.y);
    float bias=(.0039f+.006f*(1-nd))*height;
    for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){
       int X=clamp(sx+k,0,S-1),Y=clamp(sy+j,0,S-1);vis+=shadow[Y*S+X]<=sp.d+bias;
    }
    vis*=1.f/9;
    int mat=id[i]%16; V c=base[i];bool eye=mat==1,hair=mat==2,skin=mat==3;
    float gl=dot(N,norm(view+L)),rim=sq(1.f-facing)*sm(.13f,.7f,dot(N,right*.78f+up*.45f));
    // #136: shadow visibility feeds the bands, followed by independent polished glints.
    float diffuse=nd*(.44f+.56f*vis);
    float band=.442f*sm(.143f,.225f,diffuse)+.558f*sm(.647f,.731f,diffuse);
    float l=.80f*band+.20f*diffuse;
    if(skin) l=.63f*band+.24f*diffuse+.13f*facing;
    V dark=mult(c,skin?V{.729,.592,.632}:V{.615,.632,.753})+V{.019,.015,.038};
    V lit=mult(c,{1.065,1.024,.976})+V{.018,.014,.012};
    V col=mix(dark,lit,l);
    if(eye)col=mix(c,col,.22f);
    if(hair)col=col+V{.076,.067,.085}*sm(.835,.95,gl)*vis;
    if(mat==4){
     float g=powf(sat(gl),20);col=mix(col,{1,.938,.699},.76f*sm(.545,.631,g)*vis);
    }
    col=col+V{.95,.553,.265}*(rim*(eye?.08f:hair?.48f:.335f));
    float step=0,ao=0,seam=0;bool outline=false;
    int pen=ss==1?1:(h>850?3:2);
    for(int t=0;t<4;t++){
     int dx=(t==0)-(t==1),dy=(t==2)-(t==3);
     int X=x+dx*pen,Y=y+dy*pen;if(X<0||Y<0||X>=W||Y>=H)continue;
     int j=Y*W+X;if(!id[j]){outline=true;continue;}
     float dz=(depth[i]-depth[j])/height;
     step=max(step,dz);
     if(id[i]!=id[j]&&dz>=0)seam=max(seam,sm(.0015,.007,dz));
     int k=clamp(y+dy*pen*4,0,H-1)*W+clamp(x+dx*pen*4,0,W-1);
     if(id[k])ao+=sm(.005,.03,(depth[k]-depth[i])/height);
    }
    col=col*(1-.037f*ao);
    float ink=outline?.96f:max(.74f*sm(close?.002f:.008f,close?.006f:.024f,step),seam*.43f);
    if(eye&&!outline)ink*=.35f;
    V line=mix({.076,.047,.094},col,.105f);
    sum=sum+mix(col,line,ink);
  }
  int p=(y0*w+x0)*3;V c=sum/(ss*ss);
  out[p]=lroundf(255*sat(c.x));out[p+1]=lroundf(255*sat(c.y));out[p+2]=lroundf(255*sat(c.z));
 }
 if(fill<100)throw runtime_error("empty pose");
 if(cut)cerr<<"border: "<<path<<" "<<cut<<"px\n";
 ofstream f(path,ios::binary);f<<"P6\n"<<w<<" "<<h<<"\n255\n";f.write((char*)out.data(),out.size());if(!f)throw runtime_error("write failed");
}
int main(int argc,char**argv){
 try{
  if(argc<7)throw runtime_error("cel input.arc prefix mode width height angle [ss]");
  string mode=argv[3];int w=stoi(argv[4]),h=stoi(argv[5]);float a=stof(argv[6]);int ss=argc>7?stoi(argv[7]):2;
  if(w<8||h<8||ss<1||ss>4||int64_t(w)*h*ss*ss>45000000)throw runtime_error("size");
  ifstream in(argv[1],ios::binary);if(!in)throw runtime_error(argv[1]);Scene s;int n=0;
  while(s.load(in))for(unsigned i=0;i<s.nf;i++){
    s.read(in);char k[80];snprintf(k,sizeof k,"%03d.ppm",n);
    if(mode=="turn"){
      if(n||s.nf!=1)throw runtime_error("turn expects one standing pose");
      for(int j=0;j<24;j++){
        snprintf(k,sizeof k,"%03d.ppm",j);
        render(s,string(argv[2])+k,w,h,a+15.f*j,ss,"plain",j);
      }
      n+=24;continue;
    }
    float ang=a;
    if(mode=="move")ang=a+56.f*sm(0,47,n);
    if(mode=="look")ang=a+15.f*sm(0,77,n);
    render(s,string(argv[2])+k,w,h,ang,ss,mode,n);n++;
  }
  if(!n)throw runtime_error("empty");
 }catch(exception&e){cerr<<e.what()<<"\n";return 1;}
}
