#include "../shared/preprocess.h"
#include <fstream>
#include <vector>
#include <cstdlib>
int main(int argc,char** argv) {
  if(argc!=5 && argc!=6) return 2;
  int w=std::atoi(argv[3]),h=std::atoi(argv[4]);
  int size=argc==6?std::atoi(argv[5]):96;
  if(size!=96 && size!=128) return 3;
  if(w<=0 || h<=0 || w>4096 || h>4096) return 3;
  std::vector<uint8_t> rgb(w*h*3),tmp(h*size*3),out(size*size*3);
  std::ifstream input(argv[1],std::ios::binary);
  if(!input.read(reinterpret_cast<char*>(rgb.data()),rgb.size())) return 4;
  btu::resizeRgb(rgb.data(),w,h,tmp.data(),out.data(),size);
  std::ofstream output(argv[2],std::ios::binary);
  output.write(reinterpret_cast<char*>(out.data()),out.size());
  return output?0:5;
}
