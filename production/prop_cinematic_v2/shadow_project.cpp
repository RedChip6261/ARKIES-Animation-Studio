
#include <cmath>
#include <iostream>
#include <fstream>
#include <vector>
#include <array>
#include <algorithm>
#include <cstdint>
using V=std::array<float,3>;using T=std::array<uint32_t,3>;
struct P{float x,y;};
float edge(P a,P b,P c){return (c.x-a.x)*(b.y-a.y)-(c.y-a.y)*(b.x-a.x);}
int main(int argc,char**argv){
 if(argc!=3){std::cerr<<"usage: shadow_project mesh.bin shadow.pgm\n";return 2;}
 std::ifstream f(argv[1],std::ios::binary);uint32_t nv,nt;float floorz;
 f.read((char*)&nv,4);f.read((char*)&nt,4);f.read((char*)&floorz,4);
 if(!f||!nv||!nt||nv>3000000||nt>3000000)return 3;
 std::vector<V>v(nv);std::vector<T>t(nt);f.read((char*)v.data(),nv*sizeof(V));f.read((char*)t.data(),nt*sizeof(T));if(!f)return 4;
 for(auto q:t)for(auto i:q)if(i>=nv)return 5;
 // Deterministic area emitter sample directions. Direction follows the actual artist key vector (-2.6,-4,+5).
 // Pixel domain is normalized world XY [-1.65, +1.65]^2 about prop bounding-box center.
 constexpr int N=288, S=21;constexpr float D=3.3f;std::vector<float>sum(N*N,0);std::vector<unsigned char>m(N*N);
 const float gold_angle=2.399963229728653f;
 for(int s=0;s<S;s++){
    std::fill(m.begin(),m.end(),0);float r=s==0?0:std::sqrt(float(s)/float(S-1));float a=s*gold_angle;
    float dx=-.52f+.23f*r*std::cos(a),dy=-.8f+.23f*r*std::sin(a);
    std::vector<P>p(nv);
    for(size_t i=0;i<v.size();i++){float z=std::max(0.f,v[i][2]-floorz);p[i]={(v[i][0]-dx*z+D/2)*N/D,(v[i][1]-dy*z+D/2)*N/D};}
    for(auto q:t){P A=p[q[0]],B=p[q[1]],C=p[q[2]];float ar=edge(A,B,C);if(std::abs(ar)<1e-8f)continue;
      int x0=std::max(0,int(std::floor(std::min({A.x,B.x,C.x})))),x1=std::min(N-1,int(std::ceil(std::max({A.x,B.x,C.x}))));
      int y0=std::max(0,int(std::floor(std::min({A.y,B.y,C.y})))),y1=std::min(N-1,int(std::ceil(std::max({A.y,B.y,C.y}))));
      bool positive=ar>0;
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){if(m[y*N+x])continue;P Q{float(x)+.5f,float(y)+.5f};float e0=edge(A,B,Q),e1=edge(B,C,Q),e2=edge(C,A,Q);if(positive?e0>=0&&e1>=0&&e2>=0:e0<=0&&e1<=0&&e2<=0)m[y*N+x]=1;}
    }
    for(size_t i=0;i<m.size();i++)sum[i]+=float(m[i])/S;
 }
 // One-texel tent antialiasing of shadow map only. No filter applied to the actual asset render.
 std::vector<unsigned char>out(N*N);
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){float v=0,w=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int xx=std::clamp(x+i,0,N-1),yy=std::clamp(y+j,0,N-1);float k=(i==0?2.f:1.f)*(j==0?2.f:1.f);v+=sum[yy*N+xx]*k;w+=k;}out[(N-1-y)*N+x]=uint8_t(std::clamp(v/w,0.f,1.f)*255+.5f);}
 std::ofstream g(argv[2],std::ios::binary);g<<"P5\n"<<N<<" "<<N<<"\n255\n";g.write((char*)out.data(),out.size());return g?0:6;
}

