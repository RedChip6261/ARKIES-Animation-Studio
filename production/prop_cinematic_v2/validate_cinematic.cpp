
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cstdint>
#include <cmath>
#include <array>
#include <algorithm>
#include <filesystem>
namespace fs=std::filesystem;
using u32=uint32_t;
template<class T> bool read(std::istream& f,T& x){return bool(f.read(reinterpret_cast<char*>(&x),sizeof x));}
u32 be32(unsigned char* p){return (u32(p[0])<<24)|(u32(p[1])<<16)|(u32(p[2])<<8)|u32(p[3]);}
bool png(std::string path) {
 std::ifstream f(path,std::ios::binary);
 unsigned char h[24];if(!f.read((char*)h,24)) return false;
 unsigned char sig[8]={137,80,78,71,13,10,26,10};
 return std::equal(sig,sig+8,h)&&std::string((char*)h+12,4)=="IHDR"&&be32(h+16)==400&&be32(h+20)==400&&fs::file_size(path)>1000;
}
int main(int argc,char** argv){
 if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);u32 count;
 if(!read(f,count)||count>3000)return 3;size_t failed=0;
 std::cout<<"prop,sections,vertices,triangles,zero_area,invalid,preview_header_pass\n";
 for(u32 a=0;a<count;a++){
 char idbuf[5]={};u32 nsec;if(!f.read(idbuf,4)||!read(f,nsec)||nsec>10000)return 4;
 size_t nv=0,nt=0,bad=0,zero=0;
 for(u32 s=0;s<nsec;s++){
   u32 vc,tc;if(!read(f,vc)||!read(f,tc)||vc>5e6||tc>5e6)return 5;
   std::vector<std::array<float,3>> v(vc);for(auto& p:v)for(auto& c:p){if(!read(f,c))return 6;if(!std::isfinite(c)||std::abs(c)>1.4f)++bad;}
   nv+=vc;nt+=tc;
   for(u32 i=0;i<tc;i++){std::array<u32,3> t;for(auto& k:t)if(!read(f,k))return 7;if(t[0]>=vc||t[1]>=vc||t[2]>=vc){++bad;continue;}auto A=v[t[0]],B=v[t[1]],C=v[t[2]];
    double x1=B[0]-A[0],y1=B[1]-A[1],z1=B[2]-A[2],x2=C[0]-A[0],y2=C[1]-A[1],z2=C[2]-A[2];double x=y1*z2-z1*y2,y=z1*x2-x1*z2,z=x1*y2-y1*x2;if(x*x+y*y+z*z<1e-18)++zero;
   }
 }
 std::string id(idbuf);
 bool pass=png("renders/"+id+"_warm_front3q.png")&&png("renders/"+id+"_warm_reverse3q.png");
 if(bad||nv==0||nt==0||!pass)++failed;
 std::cout<<id<<","<<nsec<<","<<nv<<","<<nt<<","<<zero<<","<<bad<<","<<(pass?"yes":"no")<<"\n";
 }
 char extra;if(f.read(&extra,1))return 8;
 std::cerr<<"Checked "<<count<<" assets; "<<failed<<" failed input validity; geometric degeneracy counts separately reported. This is not visual approval.\n";
 return failed?1:0;
}

