// SPDX-License-Identifier: GPL-3.0-or-later
#include <cmath>
// Reuse the grading, roll-off and type compositor of the first 90 seconds.
#define main print_negative
#include "print.cpp"
#undef main
// A small locator for actual mouse motion. All buttons and panels belong to the app.
int main(int argc,char**argv){
 if(argc!=5)return 1;
 const int start=atoi(argv[1]),n=atoi(argv[2]);
 ifstream cfg(argv[3]),moves(argv[4]);if(!cfg||!moves)return 2;
 Title q;vector<Title> cards;string path;
 while(cfg>>q.first>>q.last>>q.rise>>q.fall>>q.x>>q.y>>q.w>>q.h>>path){
    if(q.last<=start||q.first>=start+n)continue;
    if((q.x|q.y|q.w|q.h)&1||q.x<0||q.y<0||q.x+q.w>W||q.y+q.h>H)return 3;
    q.rgba.resize(q.w*q.h*4);
    if(!ifstream(path,ios::binary).read((char*)q.rgba.data(),q.rgba.size()))return 4;
    cards.push_back(q);
 }
 float x0,y0,amp,age;
 for(int i=0;i<start;i++)moves>>x0>>y0>>amp>>age;
 vector<B> pix(N*3/2);
 // Preserve white on rice paper and finely engraved highlights. Use a restrained
 // cyan foot, soft photographic shoulder and a warm midtone on shadowed wood.
 float tone[256],u[256],v[256],colour[256];
 for(int i=0;i<256;++i){
  float x=sat((i-16)/219.f),m=x*(1-x)*4.f;
  tone[i]=16+219*(.012+.965*x+.028*m+.104*(fade(x)-x));
  u[i]=1.7*(1-fade(x*3))-.8*m;v[i]=-1.9*(1-fade(x*3))+.9*m;
  colour[i]=.932+.027*m-.08*fade((x-.64f)/.36f);
 }
 for(int f=start;f<start+n;++f){
   if(!fread(pix.data(),pix.size(),1,stdin)||!(moves>>x0>>y0>>amp>>age))return 5;
   float gain=fade((f+.5f)/12)*(1-.71f*fade((f-2232.f)/37))*fade((2302.f-f)/16);
   // Open the shadow detail of the wheelhouse, with one locked curve
   // across the entire interior. The HUD whites and black point stay put.
   float lift[256];
   const bool wheel=f>=68*24&&f<72*24;
   for(int i=0;i<256;i++){
     const float l=sat((tone[i]-16)/219.f);
     lift[i]=16+gain*219*(wheel?l+1.18f*l*(1-l)*(1-l)*(1-l):l);
   }
   for(int a=0;a<N;a++)pix[a]=code(lift[pix[a]]);
   for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2){
     int i=N+(y*W/4)+x/2,j=i+N/4,l=pix[y*W+x];
     pix[i]=code(128+gain*((pix[i]-128)*colour[l]+u[l]));
     pix[j]=code(128+gain*((pix[j]-128)*colour[l]+v[l]));
   }
   for(auto& c:cards)c.composite(pix.data(),f);
   if(amp>.005){
     float xx=x0*2.4f,yy=y0*2.4f,h=age<13?age/13:1,r=22+48*h;
     for(int y=max(0,int(yy)-77);y<min(H,int(yy)+78);++y)for(int x=max(0,int(xx)-77);x<min(W,int(xx)+78);++x){
      float a=x-xx,b=y-yy,d=sqrtf(a*a+b*b);
      float diamond=abs(a)+abs(b),ring=sat(2.5f-abs(d-21)),pt=sat(11.f-diamond);
      float light=max(max(ring*.89f,pt),sat(3.f-abs(d-r))*(1-h));
      float shade=max(sat(1.3f-abs(d-21)*.11f),sat(1.45f-d/16))*.75f;
      int j=y*W+x;
      float z=pix[j]+(18.f-pix[j])*amp*shade;
      pix[j]=code(z+amp*light*(228.f-z));
      if((x|y)&1)continue;
      int k=N+y*W/4+x/2;
      pix[k]=code(pix[k]+amp*light*(80.f-pix[k]));
      pix[k+N/4]=code(pix[k+N/4]+amp*light*(143.f-pix[k+N/4]));
     }
   }
   if(fwrite(pix.data(),1,pix.size(),stdout)!=pix.size())return 6;
 }
 return 0;
}
