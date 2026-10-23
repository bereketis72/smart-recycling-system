#pragma once
#include <stdint.h>
#include <cmath>
#include <cstring>

namespace btu {
enum class State { Idle, Classifying, Positioning, Releasing, Closing, Homing, WaitClear };
enum class Reason { None, Accepted, LowScore, CameraTimeout, CameraError, BinFull, SensorInvalid, NotCalibrated };
struct Settings {
  float scoreThreshold=.8f, fullThreshold=90.f;
  uint32_t cameraTimeout=5000, sensorMaxAge=3000, positionMs=700, releaseMs=600, closeMs=500, homeMs=700;
  bool calibrated=false;
};
struct BinReading { float fill=0; uint32_t at=0; bool valid=false; };
struct Actions { bool request=false, route=false, open=false, close=false, home=false, completed=false; };
class Control {
 public:
  Settings settings;
  State state=State::Idle;
  Reason reason=Reason::None;
  BinReading bins[5];
  Actions actions;
  char event[37]={0};
  int category=-1;
  float score=0;
  uint32_t since=0;
  void resetActions() { actions=Actions{}; }
  static uint32_t elapsed(uint32_t now,uint32_t then) { return now-then; }
  void start(const char* id,uint32_t now) {
    resetActions();
    if(state!=State::Idle || !id || std::strlen(id)!=36) return;
    std::memcpy(event,id,37); category=-1; score=0; reason=Reason::None;
    state=State::Classifying; since=now; actions.close=true; actions.request=true;
  }
  void reading(int bin,float fill,bool valid,uint32_t now) {
    if(bin<0 || bin>=5) return;
    bins[bin]={fill,now,valid && std::isfinite(fill) && fill>=0 && fill<=100};
  }
  bool targetReady(uint32_t now) {
    if(!settings.calibrated) { reason=Reason::NotCalibrated; return false; }
    if(category<0 || category>=5 || !bins[category].valid || elapsed(now,bins[category].at)>settings.sensorMaxAge) {
      reason=Reason::SensorInvalid; return false;
    }
    if(bins[category].fill>=settings.fullThreshold) { reason=Reason::BinFull; return false; }
    return true;
  }
  void block(Reason why,uint32_t now) {
    reason=why; actions.close=true;
    if(state==State::Positioning) { state=State::Homing; since=now; actions.home=true; }
    else { state=State::WaitClear; actions.completed=true; }
  }
  void prediction(const char* id,int label,float confidence,uint32_t now,bool cameraOk=true) {
    resetActions();
    if(state!=State::Classifying) return;
    if(elapsed(now,since)>=settings.cameraTimeout) { block(Reason::CameraTimeout,now); return; }
    if(!id || std::strcmp(id,event)!=0) return;
    if(!cameraOk) { block(Reason::CameraError,now); return; }
    if(label<0 || label>=5 || !std::isfinite(confidence) || confidence<0 || confidence>1) return;
    category=label; score=confidence;
    if(score<settings.scoreThreshold) { block(Reason::LowScore,now); return; }
    if(!targetReady(now)) { block(reason,now); return; }
    reason=Reason::Accepted; state=State::Positioning; since=now; actions.route=true;
  }
  void tick(uint32_t now,bool stableClear) {
    resetActions();
    switch(state) {
      case State::Classifying:
        if(elapsed(now,since)>=settings.cameraTimeout) block(Reason::CameraTimeout,now);
        break;
      case State::Positioning:
        // Recheck immediately before opening: a reading can become stale or full while moving.
        if(!targetReady(now)) { block(reason,now); break; }
        if(elapsed(now,since)>=settings.positionMs) { state=State::Releasing; since=now; actions.open=true; }
        break;
      case State::Releasing:
        if(elapsed(now,since)>=settings.releaseMs) { state=State::Closing; since=now; actions.close=true; }
        break;
      case State::Closing:
        if(elapsed(now,since)>=settings.closeMs) { state=State::Homing; since=now; actions.home=true; }
        break;
      case State::Homing:
        if(elapsed(now,since)>=settings.homeMs) { state=State::WaitClear; actions.completed=true; }
        break;
      case State::WaitClear:
        if(stableClear) state=State::Idle;
        break;
      default: break;
    }
  }
};
inline const char* reasonName(Reason r) {
  switch(r) {
    case Reason::Accepted:return "accepted"; case Reason::LowScore:return "low_score";
    case Reason::CameraTimeout:return "camera_timeout"; case Reason::CameraError:return "camera_error";
    case Reason::BinFull:return "bin_full"; case Reason::SensorInvalid:return "sensor_invalid";
    case Reason::NotCalibrated:return "not_calibrated"; default:return "none";
  }
}
}
