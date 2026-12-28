#include <algorithm>
#include <cmath>
using namespace std;
const int W=432,H=768;
static float depth[H*W],rgb[H*W*3];
extern "C" void clearbuf(){fill(depth,depth+H*W,99.f);}
extern "C" void draw(int n,int m,float *p,float *no,float *col,int *tri,float height,float angle){
 float ca=cos(angle),sa=sin(angle),scale=H/height;
 for(int i=0;i<n;i++){
  float *v=p+3*i,x=v[0],y=v[1],z=v[2];
  v[0]=(ca*x+sa*y)*scale+W*.5f;v[1]=H*.952f-z*scale;v[2]=-sa*x+ca*y;
  float *l=no+3*i,d=-.52*l[0]-.64*l[1]+.56*l[2],a=fabs(sa*l[0]-ca*l[1]);
  float b=d<.08?.55:d<.46?.78:d<.84?.99:1.08;
  if(a<.15)b*=.28;
  for(int c=0;c<3;c++)l[c]=col[4*i+c]*b*(c==1?.94f:c==2?.91f:1);
 }
 for(int j=0;j<m;j++){
  int i=tri[3*j]*3,k=tri[3*j+1]*3,l=tri[3*j+2]*3;
  float *a=p+i,*b=p+k,*c=p+l;
  float x=b[0]-a[0],y=b[1]-a[1],u=c[0]-a[0],v=c[1]-a[1],det=x*v-y*u;
  if(fabs(det)<.00001)continue;
  int x0=max(0,(int)ceilf(min({a[0],b[0],c[0]}))),x1=min(W-1,(int)max({a[0],b[0],c[0]}));
  int y0=max(0,(int)ceilf(min({a[1],b[1],c[1]}))),y1=min(H-1,(int)max({a[1],b[1],c[1]}));
  for(int r=y0;r<=y1;r++)for(int s=x0;s<=x1;s++){
   float h=s-a[0],w=r-a[1],B=(h*v-u*w)/det,C=(x*w-h*y)/det,A=1-B-C;
   if(A<0||B<0||C<0)continue;
   int q=r*W+s;float z=A*a[2]+B*b[2]+C*c[2];
   if(z>=depth[q])continue;
   depth[q]=z;for(int e=0;e<3;e++)rgb[3*q+e]=A*no[i+e]+B*no[k+e]+C*no[l+e];
  }
 }
}
extern "C" void finish(unsigned char *out){
 for(int i=0;i<W*H;i++)for(int j=0;j<3;j++){
  float c=rgb[3*i+j];bool edge=i>W&&i<W*(H-1)&&depth[i]+.039<max({depth[i-1],depth[i+1],depth[i-W],depth[i+W]});
  out[3*i+j]=depth[i]>90?239-8*j:clamp(int(255*powf(max(0.f,c*(edge?.22f:1.f)),.454545f)),0,255);
 }
}
