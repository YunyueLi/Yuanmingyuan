// SPDX-License-Identifier: GPL-3.0-or-later
// Digital intermediate for the 3840 x 1608 Rec.709 camera negative.
// Usage: print FIRST_FRAME COUNT EXPOSURE SATURATION TEMPERATURE TINT CARDS
// Pipe one unbroken shot, in uncompressed 8-bit YUV420 studio range.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;
constexpr int W=3840,H=1608,N=W*H;
float sat(float x){return min(1.f,max(0.f,x));}
float fade(float x){x=sat(x);return x*x*(3-2*x);}
B code(float x){return B(clamp(int(x+.5f),0,255));}
struct Title {
 int first,last,rise,fall,x,y,w,h;
 vector<B> rgba;
 float alpha(int t)const{return fade((t-first+.5)/rise)*fade((last-t-.5)/fall);}
 void composite(B *p,int t)const{
    float a=alpha(t)/255.f;
    if(!a)return;
    for(int j=0;j<h;j+=2)for(int i=0;i<w;i+=2){
       int uv=N+(y+j)/2*(W/2)+(x+i)/2;
       float cb=p[uv],cr=p[uv+N/4],u=0,v=0;
       for(int q=0;q<4;q++){
          int dx=i+(q&1),dy=j+(q>>1),pos=(y+dy)*W+x+dx;
          auto c=&rgba[(dy*w+dx)*4];float k=c[3]*a;
          if(!k)continue;
          float z=c[0]*.2126f+c[1]*.7152f+c[2]*.0722f;
          p[pos]=code(p[pos]+k*(16+z*(219.f/255)-p[pos]));
          u+=k*(128+.4734f*(c[2]-z)-cb);v+=k*(128+.5578f*(c[0]-z)-cr);
       }
       p[uv]=code(cb+.25f*u);p[uv+N/4]=code(cr+.25f*v);
    }
 }
};
int main(int argc,char**argv){
 if(argc!=8)return 1;
 int start=atoi(argv[1]),n=atoi(argv[2]);
 float ev=atof(argv[3]),saturation=atof(argv[4]),warmth=atof(argv[5]),tint=atof(argv[6]);
 ifstream cfg(argv[7]); if(!cfg)return 2;
 Title card;string path;vector<Title> cards;
 while(cfg>>card.first>>card.last>>card.rise>>card.fall>>card.x>>card.y>>card.w>>card.h>>path){
    if(card.last<=start||card.first>=start+n)continue;
    if((card.x|card.y|card.w|card.h)&1||card.x<0||card.y<0||card.x+card.w>W||card.y+card.h>H)return 3;
    card.rgba.resize(card.w*card.h*4);
    if(!ifstream(path,ios::binary).read((char*)card.rgba.data(),card.rgba.size()))return 4;
    cards.push_back(card);
 }
 // Soft toe with distinct cool shadow dye, gentle straw-coloured highlights.
 // Exposure operates on the odds of the tone-mapped negative, keeping both ends finite.
 float y[256],c[256],u[256],v[256],halo[256],gr[256];
 for(int i=0;i<256;i++){
    float x=sat((i-16)/219.f);
    float gain=exp2f(ev*1.48f);
    x=x*gain/(1.f+x*(gain-1.f));
    float l=x*.82f+fade(x)*.18f;
    float lo=(1.f-fade((l-.055f)/.47f))*fade((l+.045f)/.18f);
    float hi=fade((l-.24f)/.55f),mid=4*l*(1-l);
    y[i]=16.f+219*(.016f+.927f*l+.025f*mid);
    c[i]=saturation*(.94f+.085f*mid-.18f*hi);
    u[i]=3.4f*lo-2.5f*hi-warmth*(mid+.5f*hi);
    v[i]=-4.2f*lo+2.3f*hi+.62f*warmth*mid+tint;
    halo[i]=max(0.f,l-.666f)*27;
    gr[i]=.69f+mid*.68f;
 }
 // Spatially filtered halation from the moving negative. No image plates,
 // feedback, temporal smoothing, exposure meter or random light changes.
 constexpr int S=12,X=W/S,Y=H/S;
 static_assert(X*S==W && Y*S==H);
 float field[X*Y],tmp[X*Y],vx[W],vy[H];int kk[W];
 for(int i=0;i<W;i++){
   float q=float(i+.5f)/W-.5f;vx[i]=q*q*.32f;
   kk[i]=clamp(int((i+.5f)/S-.5f),0,X-2);
 }
 for(int i=0;i<H;i++){
   float q=float(i+.5f)/H-.5f;vy[i]=q*q*.17f+.049f*fade((-q-.07f)*2.33f);
 }
 vector<B> pix(N*3/2);
 for(int frame=start;frame<start+n;frame++){
    if(fread(pix.data(),1,pix.size(),stdin)!=pix.size())return 5;
    float f=fade((frame+.25f)/21.f)*(.135f+.865f*fade((2096.f-frame)/22.f))*fade((2151.75f-frame)/38.f);
    if(frame>=2016 && frame<2040)f*=.41f+.59f*fade((2040.f-frame)/24.f);
    float textShade=0;
    for(const auto& q:cards)if(q.y>1100)textShade=max(textShade,q.alpha(frame));
    fill(field,field+X*Y,0.f);
    for(int j=0;j<H;j++)for(int i=0;i<W;i++)field[(j/S)*X+i/S]+=halo[pix[j*W+i]]/(S*S);
    for(int j=0;j<Y;j++)for(int i=0;i<X;i++){
       float sum=0;for(int k=-4;k<=4;k++)sum+=field[j*X+clamp(i+k,0,X-1)]*(5-abs(k));tmp[j*X+i]=sum*.04f;
    }
    for(int j=0;j<Y;j++)for(int i=0;i<X;i++){
       float sum=0;for(int k=-4;k<=4;k++)sum+=tmp[clamp(j+k,0,Y-1)*X+i]*(5-abs(k));field[j*X+i]=sum*.04f;
    }
    uint32_t seed=uint32_t(frame+7)*0x9e3779b9;
    for(int j=0;j<H;j+=2){
      float ry=(j+1.f)/S-.5f;int h=clamp(int(ry),0,Y-2);ry=sat(ry-h);
      float row[X];
      for(int i=0;i<X;i++)row[i]=field[h*X+i]*(1-ry)+field[(h+1)*X+i]*ry;
      for(int i=0;i<W;i+=2){
        int k=j*W+i,b=N+(j/2)*(W/2)+i/2;
        int idx=(pix[k]+pix[k+1]+pix[k+W]+pix[k+W+1]+2)>>2;
        float r=sat((i+1.f)/S-.5f-kk[i]);
        float fog=row[kk[i]]+r*(row[kk[i]+1]-row[kk[i]]);
        float scale=1-vx[i]-vy[j]-.27f*textShade*fade((j-1080)/354.f);
        float cb=pix[b]-128,cr=pix[b+N/4]-128;
        // Tame vivid leaves and acid yellows without cooling red lacquer.
        float green=sat((-cr-9)*.0625f)*sat((-cb+6)*.06f);
        float chroma=c[idx]*(1-.215f*green);
        pix[b]=code(128+f*(cb*chroma+u[idx]+green*3.f-.16f*fog));
        pix[b+N/4]=code(128+f*(cr*chroma+v[idx]+.16f*fog));
        for(int off:{0,1,W,W+1}){
           seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
           float noise=((int(seed&255)+int((seed>>8)&255))-255)*(.0042f);
           int a=pix[k+off];
           float val=(y[a]-16)*scale+fog+gr[a]*noise;
           pix[k+off]=code(16+f*clamp(val,0.f,219.f));
        }
      }
    }
    for(const auto& item:cards)item.composite(pix.data(),frame);
    if(fwrite(pix.data(),1,pix.size(),stdout)!=pix.size())return 6;
 }
 return fgetc(stdin)==EOF?0:7;
}
