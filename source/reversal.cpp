// SPDX-License-Identifier: GPL-3.0-or-later
// Scan luminance at decoded native resolution. A five-frame sawtooth is an
// inspection cue, not evidence of a particular defect or a medical criterion.
#include <cstdint>
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cstdlib>
using namespace std;
static int response(int a,int b,int c,int d,int e){
    const int hi=min(a,min(c,e))-max(b,d);
    const int lo=min(b,d)-max(a,max(c,e));
    return max(hi,lo)>32;
}
int main(int argc,char **argv){
 if(argc<4)return 2;
 const int w=atoi(argv[1]),h=atoi(argv[2]),tile=64,cols=(w+tile-1)/tile;
 vector<uint8_t> img[5];
 for(auto& f:img)f.resize(w*h);
 int first=0;
 printf("shot,frame,triggered,largest64,x,y\n");
 for(int s=3;s<argc;s++){
    const int n=atoi(argv[s]);
    for(int i=0;i<n;i++){
       if(fread(img[i%5].data(),1,w*h,stdin)!=size_t(w*h))return 3;
       if(i<4)continue;
       auto a=img[(i+1)%5].data(), b=img[(i+2)%5].data(),c=img[(i+3)%5].data(),d=img[(i+4)%5].data(),e=img[i%5].data();
       int total=0,peak=0,bx=0,by=0;
       vector<int> counts(cols);
       for(int y=0;y<h;y++){
         for(int x=0;x<w;x+=tile){
           int t=0;
           for(int j=y*w+x;j<y*w+min(x+tile,w);j++)
             t+=response(a[j],b[j],c[j],d[j],e[j]);
           counts[x/tile]+=t;total+=t;
         }
         if((y+1)%tile==0||y+1==h){
            for(int k=0;k<cols;k++){
               if(counts[k]>peak){peak=counts[k];bx=k*tile;by=y-y%tile;}
               counts[k]=0;
            }
         }
       }
       printf("%d,%d,%d,%d,%d,%d\n",s-2,first+i-1,total,peak,bx,by);
    }
    first+=n;
 }
 return fgetc(stdin)==EOF?0:4;
}
