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
// Authored tones are display-referred sRGB. Soft cel lighting, directional shadow,
// grazing key, screen-space contours and two-scale contact shading.
inline float ease(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
inline float hash1(int i){uint32_t n=i;n=(n^(n>>16))*0x7feb352du;n=(n^(n>>15))*0x846ca68bu;return (n^(n>>16))*(1.f/4294967296.f);}
inline float noise(float x){int i=floorf(x);float f=x-i;float a=hash1(i);return a+(hash1(i+1)-a)*f*f*(3-2*f);}
inline V sky(float a,float b,float pan,float h,float tim,int bg){
 if(bg==1)return {0.934f,0.867f,0.75f};
 if(bg==2)return mix({.104,.185,.20},{.52,.66,.61},sat(1.12f-b*1.19f));
 float x=a+.14f*pan,y=b;
 float u=x-.278f,v=y-.277f;
 float r=sqrtf(u*u+v*v);
 V col=mix({.324f,.302f,.463f},{.977f,.635f,.495f},ease(-.215f,.443f,y));
 col=mix(col,{1.f,.825f,.6f},ease(.25f,.726f,y));
 float cloud=noise(x*6+y*23+45)*.46+noise(x*16-y*49)*.3+noise(x*21+y*60)*.14;
 col=mix(col,{1,.724f,.64f},.155f*ease(.45f,.75f,cloud)*ease(.11,.45,y));
 col=mix(col,{1.f,.807f,.55f},.84f*expf(-r*4.4f));
 col+=V{.266f,.255f,.197f}*expf(-r*11.f);
 col=mix(col,{1.04f,1.02f,.856f},.92f*ease(.094f,.089f,r));
 for(int j=0;j<4;j++){
  float p=x*(1.35f+.14f*j)+17.3217f*j;
  float m=.418f+.103f*j+.195f*(noise(p*3)-.5f)+.062f*(noise(p*8)-.5f)+.041f*(noise(p*18)-.5f)+.014f*(noise(p*43)-.5f)+.007f*(noise(p*105)-.5f);
  if(j>1)m-=.021f*(noise(p*77+.1f)+noise(41.f*p))*ease(.1,.9,noise(p*6));
  V c=mix({.842f,.529f,.483f},{.242f,.241f,.32f},j/3.f);
  c=mix(c,{1.f,.681f,.444f},.36f*expf(-fabsf(u)*4.f)+.35f*ease(m,m+.165f,y));
  float sm=.0019f+j*.00165f+.0012f/h;
  col=mix(col,c,ease(m-sm,m+sm,y));
 }
 col=mix(col,{.632f,.396f,.341f},ease(.823f,1.11f,y)*.76f);
 if(h>1.25f){
  float g=ease(.865,.876,b);
  V ground=mix({.87,.616,.464},{.482,.298,.29},ease(.872f,1.086f,b));
  ground+=V{.022,.023,.024}*(noise(y*215+x*2)+noise(x*14+y*75)-1.f);
  col=mix(col,ground,g);
  float dz=b-.915f;
  col=col*(1.f-.44f*expf(-(a*a/.015f+dz*dz/.000115f))-.18f*expf(-((a+.092f)*(a+.092f)/.022f+(dz-.005f-a*.135f)*(dz-.005f-a*.135f)/.000145f)));
 }
 return col;
}
extern "C" void draw_frame_three(int W,int H,int nv,int nf,const V*P,const V*C,const Tri*T,const float*cam,const V*threeProjected,unsigned char*img){
 V eye{cam[0],cam[1],cam[2]},look{cam[3],cam[4],cam[5]},front=norm(look-eye);
 V right=norm(cross(front,{0,0,1})),up=norm(cross(right,front));
 float height=cam[6],dist=sqrtf(dot(look-eye,look-eye)),focal=H*dist/height;
 V light=norm(V{-.49,-.83,.59}),rim=norm(V{.96,.51,.43}),lr=norm(cross(light,{0,0,1})),lu=cross(light,lr);
 vector<V>N(nv),Q(nv),R(nv);
 const int S=H>=1760?2048:1024;
 const V centre=look;const float zoom=S/max(.48f,height*1.21f);
 for(int i=0;i<nv;i++){
  auto p=P[i],a=p-eye;
  float depth=dot(a,front);
  if(depth>.001f){float k=1.f/depth;Q[i]={W*.5f-.5f+dot(a,right)*k*focal,H*.5f-.5f-dot(a,up)*k*focal,k};}
  auto rel=p-centre;R[i]={S*.5f+dot(rel,lr)*zoom,S*.5f+dot(rel,lu)*zoom,4+dot(rel,light)};
 }
 for(int i=0;i<nv;i++)Q[i]=threeProjected[i];
 for(int j=0;j<nf;j++){
  auto t=T[j];V s=cross(P[t.b]-P[t.a],P[t.c]-P[t.a]);N[t.a]+=s;N[t.b]+=s;N[t.c]+=s;
 }
 for(int i=0;i<nv;i++)N[i]=norm(N[i]);
 vector<float>shadow(S*S),z(W*H);
 vector<Pixel>buf(W*H);
 draw<true>(S,S,R.data(),nf,T,shadow.data(),nullptr);
 draw<false>(W,H,Q.data(),nf,T,z.data(),buf.data());
 int step=max(1,int(round(H/1100.f))),farstep=max(2,int(H*.0044f));
 float pan=cam[7],tim=cam[8];int bg=int(cam[9]);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int j=y*W+x;float d=z[j],xx=(x-W*.5f)/H,yy=float(y)/H;
  V col;float edge=0,ao=0;
  if(d>0){
   Pixel b=buf[j];const Tri&t=T[b.face];float u=b.u,v=b.v,a=1.f-u-v;
   auto interp=[&](const V*data){return data[t.a]*a+data[t.b]*u+data[t.c]*v;};
   V pos=interp(P),n=norm(interp(N.data())),view=norm(eye-pos);int mode=t.mode;
   if(dot(n,view)<0)n=n*(-1);
   V base=interp(C);
   float nl=dot(n,light),ndv=sat(dot(n,view)),nr=sat(dot(n,rim));
   float shad=0;
   if(mode!=3){
    V sh=interp(R.data());int ix=floorf(sh.x),iy=floorf(sh.y);
    if(ix>2&&ix<S-3&&iy>2&&iy<S-3){
     float eps=(1.2f+2.8f*(1-sat(nl)))/zoom+.00038f;
     for(int l=-1;l<=2;l++)for(int i=-1;i<=2;i++){
      float w=(2-fabsf(sh.x-ix-i))*(2-fabsf(sh.y-iy-l))*.0625f;
      shad+=w*sat((shadow[(iy+l)*S+ix+i]-sh.z-eps)*zoom*.44f);
     }
    }
   }
   for(int l=0;l<8;l++){
    int dx=(l%3)-1,dy=(l/3)-1;if(l>=4){dx=(l+1)%3-1;dy=(l+1)/3-1;}
    int X=x+dx*step,Y=y+dy*step;
    if((unsigned)X<W&&(unsigned)Y<H){
     float zz=z[Y*W+X];float diff=(d-zz)/(d*d);
     edge=max(edge,ease(.0026f+height*.0014f,.010f+height*.005f,diff));
    }
    X=x+farstep*dx;Y=y+farstep*dy;
    if((unsigned)X<W&&(unsigned)Y<H){
     float zz=z[Y*W+X],dd=(zz-d)/(d*d);
     ao+=ease(height*.002f,height*.009f,dd)*(1-ease(.017f,.059f,dd));
    }
   }
   float l=.1f+.215f*ease(-.62,.28,nl)+.385f*ease(.025,.177,nl)+.28f*ease(.27,1.,nl);
   l*=1-.68f*shad;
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
    col=col*(1-.028f*ao);
   }
   col=mix(col,{.105f,.049f,.107f},edge*(mode==3?.23f:.75f));
  }else col=sky(xx,yy,pan,height,tim,bg);
  col=col*(1-.20f*(xx*xx+(yy-.42f)*(yy-.42f)));
  float grain=(hash1(j)-.5f)*(d>0?.008f:.016f);
  img[j*3]=uint8_t(sat(col.x+grain)*255+.5f);img[j*3+1]=uint8_t(sat(col.y+grain)*255+.5f);img[j*3+2]=uint8_t(sat(col.z+grain)*255+.5f);
 }
}
