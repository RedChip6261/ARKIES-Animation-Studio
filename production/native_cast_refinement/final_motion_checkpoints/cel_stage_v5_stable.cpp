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
int main(int argc,char**argv){
    try{
        if(argc!=5 && argc!=6)throw runtime_error("cel_render mesh.bin angle output.ppm full|portrait [stable_bounds.txt]");
        ifstream f(argv[1],ios::binary);char magic[4];uint32_t count=0;f.read(magic,4);f.read((char*)&count,4);
        if(string(magic,4)!="ARC2"||count<1||count>5000000)throw runtime_error("invalid mesh");
        vector<Tri> tris;tris.reserve(count);V lo{1e20f,1e20f,1e20f},hi{-1e20f,-1e20f,-1e20f};
        for(uint32_t i=0;i<count;i++){
            float v[28];uint32_t oid;f.read((char*)v,sizeof(v));f.read((char*)&oid,4);if(!f)throw runtime_error("truncated mesh");Tri t;
            for(int k=0;k<3;k++){t.p[k]={v[9*k],v[9*k+1],v[9*k+2]};t.n[k]=norm({v[9*k+3],v[9*k+4],v[9*k+5]});t.col[k]={v[9*k+6],v[9*k+7],v[9*k+8]};V p=t.p[k];lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};}
            t.metal=v[27];t.oid=oid;tris.push_back(t);
        }
        if(argc==6){ifstream fixed(argv[5]);fixed>>lo.x>>lo.y>>lo.z>>hi.x>>hi.y>>hi.z;if(!fixed||hi.x<=lo.x||hi.y<=lo.y||hi.z<=lo.z)throw runtime_error("invalid fixed camera bounds");}
        V center=(lo+hi)*.5f;const float height=hi.z-lo.z;float span=max({hi.x-lo.x,hi.y-lo.y,height});if(span<=0)throw runtime_error("empty bounds");
        float a=stof(argv[2])*3.14159265f/180;V view=norm(V{sin(a),-cos(a),.115f}),right=norm(cross(V{0,0,1},view)),up=norm(cross(view,right));
        const bool portrait=string(argv[4])=="portrait";int W=840,H=1280;float width=0;for(auto&t:tris)for(auto&p:t.p)width=max(width,fabs(dot(p-center,right))*2);
        if(argc==6)width=sqrtf((hi.x-lo.x)*(hi.x-lo.x)+(hi.y-lo.y)*(hi.y-lo.y));
        float scale=min(H*.85f/max(height,.001f),W*.82f/max(width,.001f));if(portrait && height>0.75f){center.z=lo.z+height*.86f;scale=min(H*.84f/(height*.34f),W*.83f/max(width*.68f,.15f));}
        Camera c{center,right,up,view,scale,W,H};V light=norm(V{-.72f,-.82f,1.25f});
        Camera lc{(lo+hi)*.5f,norm(cross(V{0,0,1},light)),{},light,1024.f/(span*1.9f),1024,1024};lc.up=norm(cross(light,lc.right));
        float NEG=-numeric_limits<float>::infinity();vector<float> shadow(lc.w*lc.h,NEG);
        for(auto&t:tris)raster(lc,t,[&](int i,float,float,float,float d){shadow[i]=max(shadow[i],d);});
        vector<float> depth(W*H,NEG);vector<V> colors(W*H),normals(W*H);vector<uint32_t> ids(W*H);
        for(auto&t:tris)raster(c,t,[&](int i,float u,float v,float w,float d){
            if(d<=depth[i])return;V p=t.p[0]*u+t.p[1]*v+t.p[2]*w,n=norm(t.n[0]*u+t.n[1]*v+t.n[2]*w);
            float nd=max(0.f,dot(n,light)), vis=1;Proj sp=lc.project(p);int sx=int(sp.x),sy=int(sp.y);float lit=0,total=0;float bias=span*(.0055f+.008f*(1-nd));
            for(int yy=-2;yy<=2;yy++)for(int xx=-2;xx<=2;xx++){int x=sx+xx,y=sy+yy;if(x>=0&&x<lc.w&&y>=0&&y<lc.h){lit+=shadow[y*lc.w+x]<=sp.d+bias;total++;}}
            if(total>0)vis=lit/total;float diffuse=nd*(.46f+.54f*vis);
            // Recipe #136: visibility before stepped light bands at .184/.689; soften tiny edges to prevent shimmer.
            float fill=max(0.f,dot(n,norm(V{.72f,-.87f,.48f})));float bounced=.20f*fill+.80f*diffuse;float bands=.40f*sm(.19f,.28f,bounced)+.60f*sm(.56f,.65f,bounced);float l=.68f*bands+.32f*bounced;
            V authored=t.col[0]*u+t.col[1]*v+t.col[2]*w;
            float luminance=dot(authored,V{.2126f,.7152f,.0722f}); authored=mix(V{luminance,luminance,luminance},authored,1.035f);
            V shade=mult(authored,V{.68f,.66f,.78f})+V{.032f,.028f,.036f};
            V lighttone=mult(authored,V{1.10f,1.065f,1.00f})+V{.033f,.020f,.012f};
            V col=mix(shade,lighttone,l);float rim=powf(1-sat(dot(n,view)),3)*max(0.f,dot(n,light))*.16f;
            col=col+V{1.f,.77f,.49f}*rim;
            if(t.metal>.5f){V half=norm(light+view);float h=powf(sat(dot(n,half)),18);col=mix(col,V{1,.94f,.79f},.72f*sm(.56f,.62f,h)*vis);}
            depth[i]=d;colors[i]=col;normals[i]=n;ids[i]=t.oid;
        });
        vector<V> image(W*H);
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float q=float(y)/H,rad=powf((x-W*.5f)/(W*.7f),2);
            V sky=mix(V{.56f,.45f,.56f},V{.98f,.78f,.54f},sm(0.f,.70f,q))-V{.038f,.031f,.029f}*rad;
            // Ground shadow is derived from the same real mesh depth map.
            V base=c.center+c.right*((x+.5f-W*.5f)/c.scale)+c.up*((H*.5f-y-.5f)/c.scale);
            float gd=(lo.z-.004f-base.z)/c.view.z;V ground=base+c.view*gd;
            float nearfloor=sm(-height*3.2f,-height*.7f,gd);Proj sp=lc.project(ground);int sx=int(sp.x),sy=int(sp.y);float lightvis=0,nn=0;
            for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X=sx+dx,Y=sy+dy;if(X>=0&&Y>=0&&X<lc.w&&Y<lc.h){lightvis+=shadow[Y*lc.w+X]<=sp.d+span*.003f;nn++;}}
            lightvis=nn?lightvis/nn:1.f;
            V floor=mix(V{.37f,.26f,.34f},V{.76f,.55f,.44f},.36f+.64f*lightvis);
            float grain=.006f*sinf(ground.x*52.f)*sinf(ground.y*57.f);floor=floor+V{grain,grain,grain};
            V bg=mix(sky,floor,nearfloor);
            if(!ids[i]){image[i]=bg;continue;}
            float crease=0,discontinuity=0;bool silhouette=false;for(auto [dx,dy]:array<array<int,2>,4>{{{{1,0}},{{-1,0}},{{0,1}},{{0,-1}}}}){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=W||Y>=H)continue;int j=Y*W+X;if(!ids[j])silhouette=true;else {discontinuity=max(discontinuity,depth[i]-depth[j]); if(ids[i]==ids[j] && fabs(depth[i]-depth[j])<span*.009f) crease=max(crease,1-sat(dot(normals[i],normals[j])));}}
            float ink=silhouette?.94f:max(.82f*sm(span*.0028f,span*.009f,discontinuity),.58f*sm(.22f,.58f,crease));
            V line=mix(V{.095f,.075f,.11f},colors[i],.18f);
            image[i]=mix(colors[i],line,ink);
        }
        ofstream out(argv[3],ios::binary);out<<"P6\n"<<W/2<<" "<<H/2<<"\n255\n";
        size_t filled=0;for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2){V col=(image[y*W+x]+image[y*W+x+1]+image[(y+1)*W+x]+image[(y+1)*W+x+1])*.25f;char rgb[3]={char(lroundf(sat(col.x)*255)),char(lroundf(sat(col.y)*255)),char(lroundf(sat(col.z)*255))};out.write(rgb,3);filled+=ids[y*W+x]!=0;}
        if(filled<500)throw runtime_error("blank model");
        cout<<"Rendered "<<count<<" triangles, foreground "<<filled<<" pixels\n";
    }catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
}

