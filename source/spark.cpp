// SPDX-License-Identifier: GPL-3.0-or-later
// One uninterrupted shot per invocation, stdin and stdout are raw YUV420P8.
// clang++ -std=c++17 -O3 source/spark.cpp -o .work/spark
//
// Temporal impulses are very different from moving highlights. A seed must
// be new in BOTH neighbouring frames, including a spatial search along the
// path a moving detail could follow. Its own surroundings must look like
// the background. A five-frame ABABA test admits smaller repeated pulses.
// Correct only the exceptional polarity and a small connected halo around
// a qualified seed. Never feed corrected frames back into the detector.
#include <algorithm>
#include <array>
#include <cerrno>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

namespace {
using Byte = std::uint8_t;
using Frame = std::vector<Byte>;
using std::min;
using std::max;
struct Box { int x, y, w, h; };
struct Stats {
    int tests=0, reversals=0, seeds=0, repeated=0, bright=0, dark=0, chroma=0;
    int peak=0, after=0, x=-1, y=-1;
    long long absChange=0;
};
struct Images {
    const Byte *a,*b,*c,*d,*e;
    bool past2, future2;
    int w,h;
};

[[noreturn]] void error(const char *message) {
    std::fprintf(stderr,"spark: %s\n",message);
    std::exit(2);
}

int dimension(const char* str) {
    char *end;
    long n=std::strtol(str,&end,10);
    if (*end || n<2 || n>16384 || n%2) error("dimensions must be even integers from 2 to 16384");
    return int(n);
}

// A moving edge often makes a very bright pixel a few pixels away in the
// preceding/following frame. Reject it before modifying anything. For dark
// pulses invert the comparison without altering the original samples.
template<int sign>
bool stationary(const Images& f,int x,int y,int i,int contrast,bool repeating) {
    const int center=sign*f.c[i];
    if (std::abs(f.b[i]-f.d[i])>28) return false;
    const int nearMargin = repeating ? 15 : 25;
    const int farMargin = repeating ? 7 : 11;
    // Probe the smallest neighbourhood first; the full search is rare.
    for(int r : {2,9,22}) {
        const int bound=center-(r==2?nearMargin:r==9?farMargin:5);
        const int dy0=max(-r,-y),dy1=min(r,f.h-1-y);
        for(int dy=dy0;dy<=dy1;++dy) {
            int j=i+dy*f.w+max(-r,-x),end=i+dy*f.w+min(r,f.w-1-x);
            for(;j<=end;++j) {
                if (sign*f.b[j]>bound || sign*f.d[j]>bound) return false;
            }
        }
    }
    // Preserve solitary pinpoints, compression noise and thin decorative
    // edges. Real transient water glints occupy multiple adjacent samples.
    int support=0;
    for(int yy=max(0,y-2);yy<=min(f.h-1,y+2);++yy)
        for(int xx=max(0,x-2);xx<=min(f.w-1,x+2);++xx) {
            int j=yy*f.w+xx;
            support+=sign*f.c[j]-max(sign*f.b[j],sign*f.d[j])>=24;
        }
    if(support<4) return false;
    // Reject broad light changes, moving shadows, and large changing objects.
    // The surrounding ring must still resemble the adjacent-frame background.
    int matched=0,total=0;
    for(int dy=-18;dy<=18;dy+=6) for(int dx=-18;dx<=18;dx+=6) {
        if (max(std::abs(dx),std::abs(dy))<12 || x+dx<0 || x+dx>=f.w || y+dy<0 || y+dy>=f.h) continue;
        int j=i+dy*f.w+dx;
        int rise=sign*f.c[j]-max(sign*f.b[j],sign*f.d[j]);
        matched+=rise<min(22,contrast/3);
        ++total;
    }
    return total>=8 && matched*4>=total*3;
}

// Expand only into a contiguous same-polarity footprint. Restrict the halo
// to tiny distances from a proven core and respect the exact ROI boundary.
template<int sign>
void paint(const Images &f,Box roi,int x,int y,Frame &result) {
    const int W=f.w;
    for(int dy=-3;dy<=3;++dy) for(int dx=-3;dx<=3;++dx) {
        int px=x+dx,py=y+dy;
        if(px<roi.x || py<roi.y || px>=roi.x+roi.w || py>=roi.y+roi.h) continue;
        int j=py*W+px;
        if(result[j]!=f.c[j]) continue;
        int bg=max(sign*f.b[j],sign*f.d[j]),cur=sign*f.c[j];
        if(cur-bg<=12 || std::abs(f.b[j]-f.d[j])>30) continue;
        int steps=max(std::abs(dx),std::abs(dy));
        bool connected=true;
        for(int s=1;s<steps;++s) {
            int q=(y+dy*s/steps)*W+x+dx*s/steps;
            if(sign*f.c[q]-max(sign*f.b[q],sign*f.d[q])<=10){connected=false;break;}
        }
        if (!connected) continue;
        int local=bg;
        for(int yy=max(0,py-1);yy<=min(f.h-1,py+1);++yy)
            for(int xx=max(0,px-1);xx<=min(W-1,px+1);++xx){
                int q=yy*W+xx;
                local=max(local,max(sign*f.b[q],sign*f.d[q]));
            }
        // Keep some texture even inside a glint. Don't use the absolute
        // local maximum as a replacement, which can introduce bright trails.
        if(steps && cur-local<9) continue;
        int target=bg+7+min(6,(local-bg)/4);
        if(cur>target) result[j]=Byte(sign*target);
    }
}

Stats inspect(const Images &f,Box roi,Frame &result,bool basin) {
    Stats t;
    for(int y=roi.y;y<roi.y+roi.h;++y) {
        for(int x=roi.x,i=y*f.w+x;x<roi.x+roi.w;++i,++x) {
            int b=f.b[i],c=f.c[i],d=f.d[i];
            int high=c-max(b,d),low=min(b,d)-c;
            int contrast=max(high,low);
            if(contrast<34) continue;
            bool bright=high>0;
            // Include first/last pulses in a train by accepting a confirmed
            // neighbour two frames away on either side. Report only full
            // five-frame reversals in the unrestricted diagnostic column.
            auto phase=[&](int q){
                return bright ? q-max(b,d)>=34 : min(b,d)-q>=34;
            };
            bool past=f.past2 && phase(f.a[i]), future=f.future2 && phase(f.e[i]);
            t.reversals+=past && future;
            bool repeating=(past && std::abs(c-f.a[i])<28) || (future && std::abs(c-f.e[i])<28);
            if(!repeating && contrast<(bright?54:64)) continue;
            ++t.tests;
            if (!(bright ? stationary<1>(f,x,y,i,contrast,repeating) :
                           stationary<-1>(f,x,y,i,contrast,repeating))) continue;
            ++t.seeds;
            t.repeated+=repeating;
            if (bright) paint<1>(f,roi,x,y,result);
            else paint<-1>(f,roi,x,y,result);
            if(contrast>t.peak){t.peak=contrast;t.x=x;t.y=y;}
            t.after=max(t.after,contrast-std::abs(result[i]-c));
        }
    }
    // In shot 18 some specular impulses have an adjacent dark fringe.
    // Within the known pool strip only, limit both polarities to a small
    // margin beyond the range of the two neighbouring exposures.
    if(basin && f.w==3840 && f.h==1608){
        for(int y=max(1060,roi.y);y<min(1350,roi.y+roi.h);++y)
        for(int x=max(750,roi.x);x<min(3060,roi.x+roi.w);++x){
            int i=y*f.w+x,c=result[i],b=f.b[i],d=f.d[i];
            if(c<=max(b,d)+31 && c>=min(b,d)-31)continue;
            int lo=255,hi=0;
            for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
                int j=i+dy*f.w+dx;
                lo=min(lo,int(min(f.b[j],f.d[j])));
                hi=max(hi,int(max(f.b[j],f.d[j])));
            }
            int z=std::clamp(c,lo-20,hi+20);
            if(z!=c){++t.seeds;result[i]=Byte(z);}
        }
    }
    if(t.seeds==0) return t;
    // Chroma is subsampled. Only touch a chroma sample if all four
    // associated luma samples changed and both temporal neighbours agree.
    const int luma=f.w*f.h;
    for(int y=roi.y & ~1;y<roi.y+roi.h;y+=2) for(int x=roi.x & ~1;x<roi.x+roi.w;x+=2){
        int i=y*f.w+x;
        if(result[i]==f.c[i] && result[i+1]==f.c[i+1] &&
           result[i+f.w]==f.c[i+f.w] && result[i+f.w+1]==f.c[i+f.w+1]) continue;
        int changed=0;
        for(int j : {i,i+1,i+f.w,i+f.w+1}) {
            int delta=result[j]-f.c[j];
            t.bright+=delta<0;t.dark+=delta>0;t.absChange+=std::abs(delta);
            changed+=delta!=0;
        }
        if(changed!=4) continue;
        int k=luma+(y/2)*(f.w/2)+x/2;
        for(int j : {k,k+luma/4}) {
            int mean=(f.b[j]+f.d[j]+1)/2;
            if(std::abs(f.b[j]-f.d[j])<=6 && std::abs(mean-f.c[j])>7) {
                result[j]=Byte(mean); ++t.chroma;
            }
        }
    }
    return t;
}
} // namespace

int main(int argc,char** argv) {
    int w=3840,h=1608;
    Box roi{};
    bool region=false, dry=false, basin=false;
    std::string report;
    for(int i=1;i<argc;++i) {
        std::string opt=argv[i];
        if(opt=="--basin"){basin=true;continue;}
        if(opt=="--help") {
            std::fprintf(stderr,"spark [--width 3840 --height 1608] [--roi X,Y,W,H] [--report shot.csv] [--dry-run] [--basin]\n"
                                "One shot per process, raw 8-bit planar yuv420p stdin to stdout. Frame numbers start at 1, coordinates at 0.\n");
            return 0;
        }
        if(opt=="--dry-run"){dry=true;continue;}
        if(++i==argc) error("missing option value");
        if(opt=="--width") w=dimension(argv[i]);
        else if(opt=="--height") h=dimension(argv[i]);
        else if(opt=="--report") report=argv[i];
        else if(opt=="--roi"){
            char extra;
            if(std::sscanf(argv[i],"%d,%d,%d,%d%c",&roi.x,&roi.y,&roi.w,&roi.h,&extra)!=4) error("expected --roi X,Y,W,H");
            region=true;
        } else error("unknown option, try --help");
    }
    if(!region) roi={0,0,w,h};
    if(roi.x<0||roi.y<0||roi.w<=0||roi.h<=0||roi.x>w-roi.w||roi.y>h-roi.h) error("ROI must be inside the image");
    FILE *csv=nullptr;
    if(!report.empty()){
        csv=std::fopen(report.c_str(),"w");
        if(!csv) error("cannot open CSV");
        std::fprintf(csv,"frame1,tests,reversals,seeds,repeat_seeds,bright_Y,dark_Y,changed_UV,peak_x,peak_y,peak_before,peak_after,absolute_Y_change\n");
    }
    size_t bytes=size_t(w)*h*3/2;
    std::array<Frame,5> slots;
    for(auto& slot:slots) slot.resize(bytes);
    Frame result(bytes);
    int read=0,count=0,modified=0,maxPeak=0,maxAfter=0;
    long long bright=0,dark=0,repeat=0;
    bool done=false;
    for(;;) {
        while(!done && read<=count+2) {
            Frame &next=slots[read%5];
            size_t n=std::fread(next.data(),1,bytes,stdin);
            if(n==bytes) ++read;
            else if(n || std::ferror(stdin)) error("incomplete input frame or read failure");
            else done=true;
        }
        if(count>=read) break;
        const Frame &cur=slots[count%5];
        const Byte *out=cur.data();
        Stats t;
        if(count>0 && count+1<read){
            std::memcpy(result.data(),cur.data(),bytes);
            Images f{slots[(count+3)%5].data(),slots[(count+4)%5].data(),cur.data(),
                     slots[(count+1)%5].data(),slots[(count+2)%5].data(),count>=2,count+2<read,w,h};
            t=inspect(f,roi,result,basin);
            if(!dry)out=result.data();
        }
        ++count;
        if(std::fwrite(out,1,bytes,stdout)!=bytes)error("write failed");
        modified+=(t.bright+t.dark)>0;
        bright+=t.bright;dark+=t.dark;repeat+=t.repeated;
        maxPeak=max(maxPeak,t.peak);maxAfter=max(maxAfter,t.after);
        if(csv)std::fprintf(csv,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld\n",
            count,t.tests,t.reversals,t.seeds,t.repeated,t.bright,t.dark,t.chroma,t.x,t.y,t.peak,t.after,t.absChange);
    }
    if(!count)error("no input frames");
    if(std::fflush(stdout) || (csv && std::fclose(csv)))error("output flush failed");
    std::fprintf(stderr,"spark%s: %dx%d frames=%d affected=%d brightY=%lld darkY=%lld repeatedSeeds=%lld peakBefore=%d peakAfter=%d\n",
        dry?" dry-run (proposed changes)":"",w,h,count,modified,bright,dark,repeat,maxPeak,maxAfter);
    return 0;
}
