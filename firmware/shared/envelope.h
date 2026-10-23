#pragma once
#include <cstring>
#include <cctype>
namespace btu {
inline bool uuidValid(const char* id) {
  if(!id || std::strlen(id)!=36) return false;
  for(int i=0;i<36;i++) {
    if(i==8 || i==13 || i==18 || i==23) { if(id[i]!='-') return false; }
    else if(!((id[i]>='0' && id[i]<='9') || (id[i]>='a' && id[i]<='f'))) return false;
  }
  return true;
}
// Flat protocol object only. Reject duplicate or escaped keys before ArduinoJson can overwrite them.
inline bool uniqueFlatKeys(const char* data,size_t length) {
  char keys[12][32]; int count=0,depth=0;
  bool quoted=false,escape=false;size_t start=0;
  for(size_t i=0;i<length;i++) {
    char ch=data[i];
    if(quoted) {
      if(escape) { escape=false;continue; }
      if(ch=='\\') { escape=true;continue; }
      if(ch=='"') {
        quoted=false;size_t next=i+1;while(next<length && std::isspace((unsigned char)data[next])) next++;
        if(next<length && data[next]==':') {
          size_t n=i-start;
          if(depth!=1 || n==0 || n>=32 || count>=12) return false;
          for(size_t k=start;k<i;k++) if(data[k]=='\\') return false;
          char key[32];std::memcpy(key,data+start,n);key[n]=0;
          for(int k=0;k<count;k++) if(!std::strcmp(keys[k],key)) return false;
          std::strcpy(keys[count++],key);
        }
      }
    } else if(ch=='"') { quoted=true;start=i+1; }
    else if(ch=='{') { if(++depth!=1) return false; }
    else if(ch=='}') { if(--depth!=0) return false; }
    else if(ch=='[' || ch==']') return false;
  }
  return !quoted && depth==0 && count>0;
}
}
