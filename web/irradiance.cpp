// SPDX-License-Identifier: GPL-3.0-or-later
// Diffuse daylight in a local, regular probe lattice. Input is triangle geometry
// after web quantisation, including transforms of repeated architectural parts.
#include <algorithm>
#include <cmath>
#include <array>
#include <cstdint>
#include <vector>
#include <thread>
using namespace std;
struct V{
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    float span()const{return max(abs(x),max(abs(y),abs(z)));}
};
struct Cell{V pigment;float mass;};
constexpr int X=88,Y=72,Z=32,N=X*Y*Z;
static array<Cell,N> grid;
static array<float,N> light;
static array<V,N> radiance;
inline int at(int x,int y,int z){return x+X*(y+Y*z);}
inline bool valid(int x,int y,int z){return (unsigned)x<X&&(unsigned)y<Y&&(unsigned)z<Z;}
inline void mark(V a,V c){
    if(a.x<0||a.y<0||a.z<0||a.x>=X||a.y>=Y||a.z>=Z)return;
    auto &v=grid[at(int(a.x),int(a.y),int(a.z))];
    v.pigment=v.pigment+c;v.mass++;
}
extern "C" void reset(){grid.fill({});}
extern "C" void paint(const V* p,const uint32_t* idx,int count,const uint8_t *pig){
 for(int j=0;j<count;j+=3){
    unsigned h=idx[j];
    V a=p[h],b=p[idx[j+1]],c=p[idx[j+2]];
    if(min({a.x,b.x,c.x})>=X || max({a.x,b.x,c.x})<=0 ||
       min({a.y,b.y,c.y})>=Y || max({a.y,b.y,c.y})<=0 ||
       min({a.z,b.z,c.z})>=Z || max({a.z,b.z,c.z})<=0)continue;
    const auto *s=pig+4*h;
    if(s[3]==3||s[3]==4||s[3]==5)continue;
    V tone=V{float(s[0]*s[0]),float(s[1]*s[1]),float(s[2]*s[2])}*(1.f/65025.f);
    // Keep latticework permeable instead of turning all thin bars into walls.
    V u=b-a,v=c-a;
    auto area=V{u.y*v.z-u.z*v.y,u.z*v.x-u.x*v.z,u.x*v.y-u.y*v.x}.span();
    if(area<.009f)continue;
    int n=min(224,1+int(1.62f*max(u.span(),v.span())));
    for(int r=0;r<=n;r++){
      V t=a+u*(r/float(n));
      for(int k=0;k<=n-r;k++)mark(t+v*(k/float(n)),tone);
    }
 }
}
struct Hit{int surface,before;};
static vector<vector<array<int,3>>> directions;
Hit trace(int x,int y,int z,const vector<array<int,3>>& steps){
    int prev=at(x,y,z);
    for(const auto& d:steps){
        int a=x+d[0],b=y+d[1],c=z+d[2];
        if(!valid(a,b,c))break;
        int id=at(a,b,c);
        if(grid[id].mass>0)return {id,prev};
        prev=id;
    }
    return {-1,prev};
}
template<class F> void run(F fn){
    thread threads[5];
    for(int w=0;w<5;w++)threads[w]=thread([&,w](){
        for(int z=w;z<Z;z+=5)for(int y=0;y<Y;y++)for(int x=0;x<X;x++)fn(x,y,z,at(x,y,z));
    });
    for(auto &t:threads)t.join();
}
extern "C" void solve(uint8_t* out,float unit){
    const int hemi=56,lower=21;
    directions.clear();
    for(int i=0;i<hemi+lower;i++){
        float up=i<hemi?(i+.5f)/hemi:-(i-hemi+.5f)/lower;
        float r=sqrt(1-up*up),a=2.39996323*i;
        V d={r*cos(a),r*sin(a),up};
        vector<array<int,3>> path;
        for(float t=.54f;t<min(46.f,19.f/unit);t+=.49f){
            array<int,3> delta={int(round(d.x*t)),int(round(d.y*t)),int(round(d.z*t))};
            if((delta[0]||delta[1]||delta[2])&&(path.empty()||path.back()!=delta))path.push_back(delta);
        }
        directions.push_back(path);
    }
    // Clear sky visibility on the open hemisphere.
    run([&](int x,int y,int z,int i){
        if(grid[i].mass>0){light[i]=-1;return;}
        int seen=0;
        for(int d=0;d<hemi;d++)seen+=trace(x,y,z,directions[d]).surface<0;
        light[i]=float(seen)/hemi;
    });
    // One diffuse reflection, using the exposure of the incident side.
    run([&](int x,int y,int z,int i){
        if(light[i]<0){radiance[i]={};return;}
        V E={light[i],light[i],light[i]};
        for(int d=0;d<hemi+lower;d++){
            auto h=trace(x,y,z,directions[d]);if(h.surface<0)continue;
            auto &p=grid[h.surface];
            float strength=(d<hemi?.67f/hemi:.47f/lower)*(.064f+.936f*light[h.before]);
            E=E+p.pigment*(strength/p.mass);
        }
        radiance[i]=E;
    });
    // Normalise the reconstruction on the free side of blocking surfaces.
    run([&](int x,int y,int z,int i){
        V E={};float w=0;
        for(int dz=-1;dz<=1;dz++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
            if(!valid(x+dx,y+dy,z+dz))continue;
            int k=at(x+dx,y+dy,z+dz);if(light[k]<0)continue;
            float f=1.f/(1.f+2.8f*(dx*dx+dy*dy+dz*dz));w+=f;E=E+radiance[k]*f;
        }
        if(w>0)E=E*(1.f/w);
        out[4*i]=uint8_t(min(255.f,244.f*E.x+.5f));out[4*i+1]=uint8_t(min(255.f,244.f*E.y+.5f));out[4*i+2]=uint8_t(min(255.f,244.f*E.z+.5f));
        out[4*i+3]=255;
    });
}
