#include <Arduino.h>
#include <ArduinoJson.h>
#include <esp_system.h>
#include "../shared/control_core.h"
#include "../shared/settings.h"
#include "../shared/envelope.h"
#include "../shared/telemetry.h"

btu::Control control;
HardwareSerial camera(2);
constexpr const char* LABELS[5]={"glass","metal","plastic","paper","other"};
char frame[513]; size_t used=0; bool discard=false;
uint32_t lastPing=0; int sensor=0, presentCount=0, clearCount=0;
bool entryClear=false;
bool startupComplete=false;uint32_t startupAt=0;
char modelVersion[81]="unknown";

void servoWrite(int channel,int angle) {
#if !BTU_DRY_RUN
  uint32_t pulse=500+uint32_t(constrain(angle,0,180))*2000/180;
  ledcWrite(channel,pulse*65535/20000);
#endif
}
void uuid(char* out) {
  uint8_t b[16]; esp_fill_random(b,sizeof(b)); b[6]=(b[6]&15)|64; b[8]=(b[8]&63)|128;
  snprintf(out,37,"%02x%02x%02x%02x-%02x%02x-%02x%02x-%02x%02x-%02x%02x%02x%02x%02x%02x",
    b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8],b[9],b[10],b[11],b[12],b[13],b[14],b[15]);
}
void apply() {
  auto a=control.actions;
  if(a.close) servoWrite(1,GATE_CLOSED);
  if(a.home) servoWrite(0,HOME_ANGLE);
  if(a.route) servoWrite(0,ROUTE_ANGLES[control.category]);
  if(a.open) servoWrite(1,GATE_OPEN);
  if(a.request) {
    JsonDocument request; request["type"]="classify_request"; request["schema_version"]=1; request["event_id"]=control.event;
    serializeJson(request,camera); camera.println();
  }
  if(a.completed) {
    JsonDocument event; event["schema_version"]=1; event["event_id"]=control.event;
    event["device_id"]="btu-control-01"; event["timestamp"]=nullptr;
    event["source"]=BTU_DRY_RUN ? "simulation" : "hardware";
    if(control.category>=0) { event["category"]=LABELS[control.category]; event["score"]=control.score; }
    else { event["category"]=nullptr; event["score"]=nullptr; }
    event["model_version"]=modelVersion;
    bool sorted=control.reason==btu::Reason::Accepted;
    event["status"]=sorted ? "sorted" : "blocked"; event["reason"]=btu::reasonName(control.reason);
    if(sorted) event["target_bin"]=LABELS[control.category]; else event["target_bin"]=nullptr;
    serializeJson(event,Serial); Serial.println();
    char body[768];serializeJson(event,body,sizeof(body));enqueueApi("events",body,true);
  }
}
void receive(uint32_t now) {
  while(camera.available()) {
    int ch=camera.read();
    if(ch=='\n') {
      if(!discard) {
        frame[used]=0; JsonDocument doc;
        if(btu::uniqueFlatKeys(frame,used) && !deserializeJson(doc,frame,used) && doc["schema_version"].is<int>() && doc["schema_version"].as<int>()==1) {
          const char* type=doc["type"]|""; const char* id=doc["event_id"]|"";
          if(!btu::uuidValid(id)) { used=0;discard=false;continue; }
          if(!strcmp(type,"camera_error")) { control.prediction(id,-1,0,now,false); apply(); }
          else if(!strcmp(type,"prediction") && !doc["score"].is<bool>() && doc["score"].is<float>() &&
                  doc["inference_ms"].is<unsigned long>() && doc["model_version"].is<const char*>()) {
            const char* category=doc["category"]|""; int label=-1;
            for(int i=0;i<5;i++) if(!strcmp(category,LABELS[i])) label=i;
            const char* version=doc["model_version"];
            if(strlen(version)>0 && strlen(version)<=80 && doc["inference_ms"].as<unsigned long>()<=120000) {
              bool pending=control.state==btu::State::Classifying && !strcmp(id,control.event);
              control.prediction(id,label,doc["score"].as<float>(),now);
              if(pending && control.category>=0) strlcpy(modelVersion,version,sizeof(modelVersion));
              apply();
            }
          }
        }
      }
      used=0; discard=false;
    } else if(!discard) {
      if(used==512) { used=0; discard=true; } else frame[used++]=char(ch);
    }
  }
}
void sample(uint32_t now) {
  if(now-lastPing<60) return;
  lastPing=now;
  digitalWrite(TRIG[sensor],LOW); delayMicroseconds(2);
  digitalWrite(TRIG[sensor],HIGH); delayMicroseconds(10); digitalWrite(TRIG[sensor],LOW);
  // Bounded 25 ms echo wait. Other sensors remain silent.
  unsigned long duration=pulseIn(ECHO[sensor],HIGH,25000);
  float distance=duration*.0343f/2;
  bool valid=duration>0 && distance>0 && distance<=400;
  if(sensor==0) {
    if(valid && distance<ENTRY_PRESENT_CM) { presentCount++; clearCount=0; entryClear=false; }
    else if(valid && distance>ENTRY_CLEAR_CM) { clearCount++; presentCount=0; entryClear=clearCount>=3; }
    else { presentCount=0; clearCount=0; entryClear=false; }
    presentCount=min(presentCount,3); clearCount=min(clearCount,3);
    if(presentCount>=3 && control.state==btu::State::Idle) {
      char id[37]; uuid(id); strlcpy(modelVersion,"unknown",sizeof(modelVersion)); control.start(id,millis()); apply();
    }
  } else {
    int bin=sensor-1; float span=BIN_EMPTY_CM[bin]-BIN_FULL_CM[bin];
    float fill=span>0 ? constrain(100*(BIN_EMPTY_CM[bin]-distance)/span,0.f,100.f) : 0;
    control.reading(bin,fill,valid && span>0,millis());
    static uint32_t lastTelemetry[5]={0};
    if(now-lastTelemetry[bin]>=5000) {
      lastTelemetry[bin]=now;char id[37];uuid(id);JsonDocument record;
      record["measurement_id"]=id;record["schema_version"]=1;record["device_id"]="btu-control-01";
      record["timestamp"]=nullptr;record["source"]=BTU_DRY_RUN?"simulation":"hardware";
      record["category"]=LABELS[bin];record["sensor_ok"]=control.bins[bin].valid && CALIBRATION_CONFIRMED;
      if(record["sensor_ok"].as<bool>()) { record["distance_cm"]=distance;record["fill_pct"]=fill; }
      else { record["distance_cm"]=nullptr;record["fill_pct"]=nullptr; }
      char body[768];serializeJson(record,body,sizeof(body));enqueueApi("telemetry",body,false);
    }
  }
  sensor=(sensor+1)%6;
}
void setup() {
  Serial.begin(115200); camera.begin(UART_BAUD,SERIAL_8N1,UART_RX,UART_TX);
  control.settings.calibrated=CALIBRATION_CONFIRMED;
  for(int i=0;i<6;i++) { pinMode(TRIG[i],OUTPUT); digitalWrite(TRIG[i],LOW); pinMode(ECHO[i],INPUT); }
#if !BTU_DRY_RUN
  ledcSetup(0,50,16); ledcSetup(1,50,16); ledcAttachPin(ROUTE_PIN,0); ledcAttachPin(GATE_PIN,1);
#endif
  control.state=btu::State::WaitClear;
  servoWrite(1,GATE_CLOSED);startupAt=millis();
  Serial.println(BTU_DRY_RUN ? "BTU dry run: motor output disabled" : "BTU hardware: calibration required for release");
  startNetwork();
}
void loop() {
  if(!startupComplete) {
    // Give the gate its configured closing time before moving the chute on boot.
    if(millis()-startupAt<control.settings.closeMs) return;
    servoWrite(0,HOME_ANGLE);startupComplete=true;
  }
  receive(millis()); control.tick(millis(),entryClear); apply(); sample(millis());
}
