#pragma once
#include <stdint.h>
#include <cmath>
#include <algorithm>
namespace btu {
// Separable widened triangle filter, matching Pillow BILINEAR downsampling recipe.
inline void resizeRgb(const uint8_t* input,int w,int h,uint8_t* horizontal,uint8_t* output,int size=96) {
  double sx=double(w)/size, sy=double(h)/size;
  double ax=std::max(1.,sx), ay=std::max(1.,sy);
  for(int y=0;y<h;y++) for(int x=0;x<size;x++) {
    double center=(x+.5)*sx;
    int left=std::max(0,int(center-ax+.5)), right=std::min(w,int(center+ax+.5));
    for(int c=0;c<3;c++) {
      double sum=0, weight=0;
      for(int ix=left;ix<right;ix++) { double a=std::max(0.,1.-std::abs((ix+.5-center)/ax)); sum+=a*input[(y*w+ix)*3+c]; weight+=a; }
      horizontal[(y*size+x)*3+c]=uint8_t(std::floor(sum/weight+.5));
    }
  }
  for(int y=0;y<size;y++) for(int x=0;x<size;x++) {
    double center=(y+.5)*sy;
    int top=std::max(0,int(center-ay+.5)), bottom=std::min(h,int(center+ay+.5));
    for(int c=0;c<3;c++) {
      double sum=0, weight=0;
      for(int iy=top;iy<bottom;iy++) { double a=std::max(0.,1.-std::abs((iy+.5-center)/ay)); sum+=a*horizontal[(iy*size+x)*3+c]; weight+=a; }
      output[(y*size+x)*3+c]=uint8_t(std::floor(sum/weight+.5));
    }
  }
}
inline int8_t quantize(uint8_t pixel,float scale,int zero) {
  float value=(float(pixel)/127.5f-1.f)/scale+zero;
  // nearbyint follows round-to-even, as numpy.rint in the desktop exporter.
  return int8_t(std::max(-128.f,std::min(127.f,std::nearbyint(value))));
}
}
