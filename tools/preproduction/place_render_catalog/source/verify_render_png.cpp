// Independent C++17 PNG container verifier. Pixel decode and render inspection remain separate.
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <filesystem>
#include <unordered_set>
#include <iomanip>
#include <cstdint>
#include <algorithm>
using namespace std;
uint32_t be(const vector<unsigned char>& v,size_t i){return (uint32_t(v.at(i))<<24)|(uint32_t(v.at(i+1))<<16)|(uint32_t(v.at(i+2))<<8)|v.at(i+3);}
uint32_t crc32(const unsigned char* buf,size_t n){uint32_t c=0xffffffff;for(size_t j=0;j<n;j++){c^=buf[j];for(int k=0;k<8;k++)c=(c>>1)^((c&1)?0xedb88320:0);}return ~c;}
uint64_t fnv(const vector<unsigned char>&v){uint64_t h=14695981039346656037ull;for(auto c:v){h^=c;h*=1099511628211ull;}return h;}
int main(int argc,char**argv){
 if(argc!=3){cerr<<"Usage: verify_render_png expected.tsv png_directory\n";return 2;}
 ifstream in(argv[1]);string key,kind;int ew,eh;size_t good=0,bad=0;unordered_set<uint64_t> hashes;
 cout<<"id,kind,width,height,chunks,unique_container,pass\n";
 while(in>>key>>kind>>ew>>eh){
  ifstream f(filesystem::path(argv[2])/(key+".png"),ios::binary);vector<unsigned char> v((istreambuf_iterator<char>(f)),{});
  bool ok=v.size()>=33&&equal(v.begin(),v.begin()+8,vector<unsigned char>{137,80,78,71,13,10,26,10}.begin());bool ih=false,id=false,end=false;int w=0,h=0;size_t i=8,n=0;
  while(ok&&i+12<=v.size()){
   auto len=be(v,i);if(size_t(len)>v.size()-i-12){ok=false;break;}
   string type(v.begin()+i+4,v.begin()+i+8);
   if(crc32(v.data()+i+4,4+len)!=be(v,i+8+len)){ok=false;break;}
   if(type=="IHDR"){if(ih||n||len!=13){ok=false;break;}ih=true;w=be(v,i+8);h=be(v,i+12);}
   if(type=="IDAT")id=true;
   if(type=="IEND"){if(len!=0){ok=false;break;}end=true;i+=12;n++;break;}
   i+=12+len;n++;
  }
  auto unique=hashes.insert(fnv(v)).second;
  ok=ok&&ih&&id&&end&&w==ew&&h==eh&&unique&&i==v.size();
  cout<<key<<","<<kind<<","<<w<<","<<h<<","<<n<<","<<unique<<","<<ok<<"\n";
  if(ok)good++;else bad++;
 }
 cerr<<"PASS "<<good<<" FAIL "<<bad<<" UNIQUE "<<hashes.size()<<"\n";return (good==324&&bad==0)?0:1;
}
