// Small CPU review path. Input is evaluated Blender geometry in metres.
#include <vector>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <array>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V b) const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b) const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V&operator+=(V b){*this=*this+b;return *this;}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V norm(V a){return a*(1.f/sqrtf(1e-30f+dot(a,a)));}
inline float sat(float x){return min(1.f,max(0.f,x));}
inline V mix(V a,V b,float w){return a+(b-a)*w;}
struct Tri{int a,b,c,mode;V rgb;};
struct Pixel{int face;float u,v;};
inline float ease(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
static const int S=832;
static inline float linear(float x){float sq=sat((x-.005f)/1.055f);sq*=sq;return sq/(1.f-.24f*sq);}
extern "C" void lift(V *pos,const V *deformed,const int *ids,const float *weights,int n){
 for(int i=0;i<n;++i){
  V d{};
  for(int j=6*i;j<6*i+6;++j)d+=deformed[ids[j]]*weights[j];
  pos[i]+=d;
 }
}
template<bool light> static inline void draw(int w,int h,const V*pro,int n,const Tri*t,float*z,Pixel*buf){
 for(int j=0;j<n;j++){
  auto a=pro[t[j].a],b=pro[t[j].b],c=pro[t[j].c];
  if(a.z<=0||b.z<=0||c.z<=0)continue;
  float xmin=min(a.x,min(b.x,c.x)),xmax=max(a.x,max(b.x,c.x));
  if(xmin>=w||xmax<0)continue;
  float ymin=min(a.y,min(b.y,c.y)),ymax=max(a.y,max(b.y,c.y));
  if(ymin>=h||ymax<0)continue;
  int l=max(0,(int)ceilf(xmin)),r=min(w-1,(int)xmax),u=max(0,(int)ceilf(ymin)),d=min(h-1,(int)ymax);
  if(l>r||u>d)continue;
  auto ab=b-a,ac=c-a;float det=ab.x*ac.y-ab.y*ac.x;
  if(fabsf(det)<1.e-9f)continue;
  float inv=1.f/det,bx=ac.y*inv,by=-ac.x*inv,cx=-ab.y*inv,cy=ab.x*inv;
  for(int y=u;y<=d;y++){
   int row=y*w;float sy=y-a.y;float b0=by*sy,c0=cy*sy;
   for(int x=l;x<=r;x++){
    float sx=x-a.x,f=bx*sx+b0,g=cx*sx+c0;
    if(f<-0.00001f||g<-0.00001f||f+g>1.00001f)continue;
    float dist=a.z+ab.z*f+ac.z*g;
    if(dist>z[row+x]){
     z[row+x]=dist;if constexpr(!light)buf[row+x]={j,f*b.z/dist,g*c.z/dist};
    }
   }
  }
 }
}
static inline unsigned char channel(float c){float t=max(c,0.f);float a=sqrtf(t/(1.f+.24f*t));return (unsigned char)(255.f*sat((a-.40f)*1.055f+.427f)+.5f);}
static const int OFF[12][2]={{-1,0},{0,-1},{1,0},{0,1},{6,3},{-3,6},{-6,-3},{3,-6},{10,-11},{11,10},{-10,11},{-11,-10}};
extern "C" void paint(int W,int H,int nv,int nf,const V*P,const V*C,const Tri*T,const float*cam,const unsigned char*portrait,int tw,int th,unsigned char*img){
 V eye{cam[0],cam[1],cam[2]},look{cam[3],cam[4],cam[5]},front=norm(look-eye);
 V right=norm(cross(front,{0,0,1})),up=norm(cross(right,front));
 V light=norm(V{-.56f,-.61f,.95f}),lr=norm(cross(light,{0,0,1})),lu=cross(light,lr);
 float focal=H*cam[6],pulse=cam[7],warm=cam[8];V spot{cam[9],cam[10],cam[11]};
 vector<V>N(nv),Q(nv),R(nv);
 const V centre{-.11f,-.3f,.88f};const float zoom=S/2.65f;
 for(int i=0;i<nv;i++){
  auto p=P[i];auto a=p-eye;
  if(p.z< -100){Q[i]=R[i]={0,0,-1};continue;}
  float depth=dot(a,front);
  if(depth>.012f){float k=1.f/depth;Q[i]={W*.5f-.5f+dot(a,right)*k*focal,H*.5f-.5f-dot(a,up)*k*focal,k};}
  else Q[i]={0,0,-1};
  auto rel=p-centre;R[i]={S*.5f+dot(rel,lr)*zoom,S*.5f+dot(rel,lu)*zoom,4+dot(rel,light)};
 }
 for(int j=0;j<nf;j++){
  auto t=T[j];V s=cross(P[t.b]-P[t.a],P[t.c]-P[t.a]);N[t.a]+=s;N[t.b]+=s;N[t.c]+=s;
 }
 for(int i=0;i<nv;i++)N[i]=norm(N[i]);
 vector<float>shadow(S*S),z(W*H);
 vector<Pixel>buf(W*H);
 draw<true>(S,S,R.data(),nf,T,shadow.data(),nullptr);
 draw<false>(W,H,Q.data(),nf,T,z.data(),buf.data());
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int j=y*W+x;float d=z[j];V col{.87f,.78f,.56f};
  if(d>0){
   Pixel b=buf[j];const Tri&t=T[b.face];float u=b.u,v=b.v,a=1.f-u-v;
   auto lerp=[&](const V*data){return data[t.a]*a+data[t.b]*u+data[t.c]*v;};
   V pos=lerp(P);int mode=t.mode;
   V n=norm(lerp(N.data())),view=norm(eye-pos);
   if(mode&128)n=norm(cross(P[t.b]-P[t.a],P[t.c]-P[t.a]));
   if(dot(n,view)<0)n=n*(-1);
   V base=(mode&1)?lerp(C):t.rgb;
   if(mode&2){
    V uv=lerp(C);int ix=int(sat(uv.x)*float(tw-1)+.5f),iy=int(sat(1.f-uv.y)*float(th-1)+.5f);
    auto tex=portrait+3*(iy*tw+ix);base=V{tex[0]/255.f,tex[1]/255.f,tex[2]/255.f};base=base*base;
   }
   float nl=dot(n,light),ndv=sat(dot(n,view)),ao=0,edge=0;
   if(x>=12&&x<W-12&&y>=12&&y<H-12){
    for(int k=0;k<12;k++){
     float zz=z[j+OFF[k][0]+OFF[k][1]*W];float delta=(zz-d)/d;
     if(k<4){edge=max(edge,sat((-delta-.018f)*14));}
     else if(delta>.003f && delta<.25f)ao+=sat((delta-.003f)*48)*sat(1.f-delta*4.0f);
    }
   }
   auto sh=lerp(R.data());int xx=(int)sh.x,yy=(int)sh.y;float shadowed=0;
   if(xx>3&&xx<S-4&&yy>3&&yy<S-4){
    float eps=.0023f+.005f*(1-sat(nl));
    float sx=sh.x-xx,sy=sh.y-yy;
    for(int j1=-1;j1<=2;j1++)for(int i=-1;i<=2;i++){
     float w=(2-fabsf(i-sx))*(2-fabsf(j1-sy))*.0625f;
     shadowed+=w*sat((shadow[(yy+j1)*S+xx+i]-sh.z-eps)*185.f);
    }
   }
   if(mode&256){
    float shad=shadowed;
    const V rim=norm(V{.92f,.39f,.75f});
    float nr=sat(dot(n,rim));
    V light=norm(V{-.56f,-.70f,.77f});
    nl=dot(n,light);
    int mode=(t.mode>>10)&7;
    edge=max(edge,.8f*(1.f-ease(.003f,.107f,ndv)));
    float l=.1f+.215f*ease(-.62,.28,nl)+.385f*ease(.025,.177,nl)+.28f*ease(.27,1.,nl);
    l*=1-.43f*shad;
    V shadowTone=mode==1?V{.77f,.554f,.575f}:V{.546,.505,.649};
    V tint=mix(shadowTone,{1.055f,1.02f,.971f},l);
    float sp=powf(sat(dot(n,norm(light+view))),mode==2?27:51);
    col=base*tint+V{.051f,.027f,.060f}*(1-l);
    if(mode==3)col=base;
    else{
     col+=V{1.f,.844f,.555f}*((mode==2?.67f:mode==4?.145f:mode==1?.026f:.039f)*(.32f*sp+.68f*ease(.33f,.64f,sp)));
     float gv=(.18f+.82f*ease(.48,.7,nr))*ease(.12,.75,nr)*powf(1-ndv,1.43f);
     col+=V{1,.605,.238}*(gv*(mode==4?.97f:.75f));
     col+=V{.054,.089,.175}*(sat(n.z)*powf(1-ndv,2.3));
     col=col*(1-.019f*ao);
    }
    col=mix(col,{.105f,.049f,.107f},edge*(mode==3?.19f:.61f));
    col=V{linear(col.x),linear(col.y),linear(col.z)};
   } else {
   float sun=.85f*(.14f+.86f*sat(nl*.88f+.12f))*(1-.66f*shadowed);
   float sky=.52f+.13f*n.z+.125f*ndv;
   V tint=V{1.035f,.989f,.997f}*sky+V{1.05f,.91f,.79f}*sun;
   float rim=sat(.95f-ndv);float gloss=sat(dot(n,norm(light+view)));gloss*=gloss;gloss*=gloss;gloss*=gloss;
   float spec=gloss*gloss*(mode&8?.135f:mode&32?.03f:.012f);
   col=base*tint+V{1.f,.94f,.78f}*(spec*(1-.8f*shadowed)+rim*rim*(.007f+.054f*sat(n.z*.7f+.25f-n.x*.7f)));
   if(mode&4)col=base*1.6f+V{.5f,.16f,.014f};
   if(mode&64)col=base*(1.12f+.34f*sat(nl));
   if(mode&2)col=base*(1.24f-.22f*shadowed);
   if(mode&16){float q=.98f+.018f*sinf(141*pos.z+5*sinf(20*pos.x)+8*pos.y)+.026f*sinf(24*pos.z+4*pos.x+2*pos.y);col=col*q;}
   col=col*(1-.049f*ao)*(1-edge*(mode&16?.20f:.29f));
   }
   if(pulse>0){V df=pos-spot;float q=1.f/(1.f+dot(df,df)*1950);col+=V{1.6f,.36f,.05f}*(pulse*q*q*1.5f);}
   if(warm>0){V delta=pos-V{.105f,-.695f,.67f};col+=V{.23f,.082f,.022f}*(warm/(1.f+dot(delta,delta)*14.f));}
   float haze=sat((1.f/d-1.8f)*.057f);
   col=mix(col,V{.62f,.49f,.38f},haze*.7f);
  }
  float a=x/float(W)-.5f,b=y/float(H)-.49f;col=col*(1.f-.48f*(a*a+b*b));
  img[3*j]=channel(col.x);img[3*j+1]=channel(col.y);img[3*j+2]=channel(col.z);
 }
}
