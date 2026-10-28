#include "../shared/control_core.h"
#include "../shared/envelope.h"
#include <cassert>
#include <cstdio>
#include <limits>
const char* ID="f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dc";
const char* WRONG="f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dd";
btu::Control ready(uint32_t now=0) {
  btu::Control c; c.settings.calibrated=true;
  for(int i=0;i<5;i++) c.reading(i,10,true,now);
  c.start(ID,now); assert(c.actions.request && c.actions.close); return c;
}
int main() {
  assert(btu::uuidValid(ID));assert(!btu::uuidValid("zzzzzzzz-6289-4cf8-ac3b-952ef5d3f5dc"));
  const char* good="{\"score\":0.9,\"type\":\"prediction\"}";
  assert(btu::uniqueFlatKeys(good,strlen(good)));
  const char* duplicate="{\"score\":0.9,\"score\":0.1}";assert(!btu::uniqueFlatKeys(duplicate,strlen(duplicate)));
  for(int label=0;label<5;label++) {
    auto c=ready(); c.prediction(ID,label,.9f,100); assert(c.actions.route && !c.actions.open);
    c.tick(800,false); assert(c.actions.open);
    c.prediction(ID,label,.9f,801); assert(!c.actions.open);
    c.tick(1400,false); assert(c.actions.close);
    c.tick(1900,false); assert(c.actions.home);
    c.tick(2600,false); assert(c.actions.completed);
    c.start(WRONG,2601); assert(!c.actions.request);
    c.tick(2602,true); assert(c.state==btu::State::Idle);
  }
  { auto c=ready(); c.prediction(WRONG,0,.9f,1); assert(c.state==btu::State::Classifying);
    c.tick(5000,false); assert(c.reason==btu::Reason::CameraTimeout && c.actions.close); }
  { auto c=ready(); c.prediction(ID,0,.9f,5000); assert(c.reason==btu::Reason::CameraTimeout); }
  { auto c=ready(); c.prediction(ID,0,.3f,1); assert(c.reason==btu::Reason::LowScore && !c.actions.open); }
  { auto c=ready(); c.prediction(ID,0,.9f,1,false); assert(c.reason==btu::Reason::CameraError); }
  { auto c=ready(); c.reading(0,90,true,1); c.prediction(ID,0,.9f,2); assert(c.reason==btu::Reason::BinFull); }
  { auto c=ready(); c.reading(0,0,false,1); c.prediction(ID,0,.9f,2); assert(c.reason==btu::Reason::SensorInvalid); }
  { auto c=ready(); c.prediction(ID,0,.9f,3100); assert(c.reason==btu::Reason::SensorInvalid); }
  { auto c=ready(); c.prediction(ID,0,.9f,1); c.reading(0,100,true,2); c.tick(701,false);
    assert(c.actions.close && c.actions.home && !c.actions.open); }
  { auto c=ready(); c.settings.calibrated=false; c.prediction(ID,0,.9f,1); assert(c.reason==btu::Reason::NotCalibrated); }
  // A target can become invalid or stale after routing but before release.
  { auto c=ready(); c.prediction(ID,0,.9f,2900); assert(c.actions.route);
    c.tick(3600,false); assert(c.reason==btu::Reason::SensorInvalid && c.actions.close && c.actions.home && !c.actions.open); }
  { auto c=ready(); c.prediction(ID,0,.9f,1); c.reading(0,0,false,2); c.tick(701,false);
    assert(c.reason==btu::Reason::SensorInvalid && c.actions.close && c.actions.home && !c.actions.open); }
  // An early clear signal never starts a second cycle during gate movement.
  { auto c=ready(); c.prediction(ID,0,.9f,1); c.tick(701,true); assert(c.actions.open);
    c.start(WRONG,702); assert(!c.actions.request && !c.actions.open);
    c.tick(1301,true); assert(c.actions.close && c.state==btu::State::Closing);
    c.tick(1801,true); assert(c.actions.home && !c.actions.open);
    c.tick(2501,true); assert(c.actions.completed && c.state==btu::State::WaitClear);
    c.start(WRONG,2502); assert(!c.actions.request);
    c.tick(2503,true); assert(c.state==btu::State::Idle);
    c.start(WRONG,2504); assert(c.actions.request && !c.actions.open); }
  { auto c=ready(); c.prediction(ID,0,std::numeric_limits<float>::quiet_NaN(),1); assert(c.state==btu::State::Classifying); }
  { uint32_t start=UINT32_MAX-100; auto c=ready(start); c.tick(start+5000,false);
    assert(c.reason==btu::Reason::CameraTimeout); }
  std::puts("C++ control safety scenarios passed");
}
