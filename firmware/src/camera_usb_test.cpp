#include <Arduino.h>
#include <esp_camera.h>
#include "../shared/wifi_connectivity.h"
bool ready=false;
String command;
unsigned long flashUntil=0;
void setFlash(bool enabled) {
  digitalWrite(4,enabled?HIGH:LOW);
  flashUntil=enabled?millis()+15000:0;
}
void reportStatus() {
  BtuWifi::serialStatus();
  sensor_t* s=ready?esp_camera_sensor_get():nullptr;
  Serial.printf("BTU_STATUS ready=%d psram=%d bytes=%u fw=usb_flash_20261019 flash=%d",ready,psramFound(),ESP.getPsramSize(),flashUntil!=0);
  if(s) Serial.printf(" pid=0x%x ver=0x%x awb=%d awb_gain=%d wb_mode=%d effect=%d saturation=%d frame_size=%d quality=%d hmirror=%d vflip=%d",s->id.PID,s->id.VER,s->status.awb,s->status.awb_gain,s->status.wb_mode,s->status.special_effect,s->status.saturation,s->status.framesize,s->status.quality,s->status.hmirror,s->status.vflip);
  Serial.println();
  if(s) Serial.printf("BTU_ISP lenc=%d dcw=%d colorbar=%d\n",s->status.lenc,s->status.dcw,s->status.colorbar);
}
void setup() {
  Serial.begin(115200);
  pinMode(4,OUTPUT); digitalWrite(4,LOW);
  camera_config_t c={};
  c.ledc_channel=LEDC_CHANNEL_0;c.ledc_timer=LEDC_TIMER_0;
  c.pin_d0=5;c.pin_d1=18;c.pin_d2=19;c.pin_d3=21;
  c.pin_d4=36;c.pin_d5=39;c.pin_d6=34;c.pin_d7=35;
  c.pin_xclk=0;c.pin_pclk=22;c.pin_vsync=25;c.pin_href=23;
  c.pin_sccb_sda=26;c.pin_sccb_scl=27;c.pin_pwdn=32;c.pin_reset=-1;
  c.xclk_freq_hz=20000000;c.pixel_format=PIXFORMAT_JPEG;
  // Improve detail without simultaneously changing colour, compression or buffering.
  c.frame_size=psramFound()?FRAMESIZE_VGA:FRAMESIZE_QVGA;
  c.jpeg_quality=12;c.fb_count=1;
  c.grab_mode=CAMERA_GRAB_WHEN_EMPTY;
  c.fb_location=psramFound()?CAMERA_FB_IN_PSRAM:CAMERA_FB_IN_DRAM;
  esp_err_t err=esp_camera_init(&c);ready=err==ESP_OK;
  BtuWifi::begin("camera");
#if defined(BTU_WIFI_CONNECTIVITY) && defined(BTU_WIFI_FULL)
  BtuWifi::http().on("/flash",HTTP_POST,[](){
    if(!BtuWifi::checkAuth()) return;
    bool en=BtuWifi::http().arg("enabled")=="1" || BtuWifi::http().arg("plain").indexOf("true")>=0 || BtuWifi::http().arg("plain").indexOf("1")>=0;
    setFlash(en);
    BtuWifi::http().send(200,"application/json",String("{\"enabled\":")+(en?"true":"false")+"}");
  });
  BtuWifi::http().on("/capture",HTTP_GET,[](){
    if(!BtuWifi::checkAuth()) return;
    if(!ready){
      BtuWifi::http().send(503,"application/json","{\"error\":\"camera_not_ready\"}");
      return;
    }
    sensor_t* s=esp_camera_sensor_get();
    if(s){
      if(BtuWifi::http().hasArg("wb_mode")){
        int mode=BtuWifi::http().arg("wb_mode").toInt();
        if(mode>=0 && mode<=4){
          s->set_special_effect(s,0);s->set_saturation(s,0);
          s->set_whitebal(s,1);s->set_awb_gain(s,1);s->set_wb_mode(s,mode);
        }
      }
      if(BtuWifi::http().hasArg("lenc")){
        int lenc=BtuWifi::http().arg("lenc").toInt();
        if(lenc==0 || lenc==1) s->set_lenc(s,lenc);
      }
      s->set_colorbar(s,0);
    }
    bool tempFlash=BtuWifi::http().arg("flash")=="1";
    bool keepFlash=(flashUntil!=0);
    if(tempFlash) digitalWrite(4,HIGH);
    for(int i=0;i<8;i++){
      camera_fb_t* old=esp_camera_fb_get();
      if(old) esp_camera_fb_return(old);
      delay(80);
    }
    camera_fb_t* fb=esp_camera_fb_get();
    if(tempFlash && !keepFlash) digitalWrite(4,LOW);
    if(!fb){
      BtuWifi::http().send(503,"application/json","{\"error\":\"capture_failed\"}");
      return;
    }
    char pidBuf[16]="unknown";
    if(s) snprintf(pidBuf,sizeof(pidBuf),"0x%x",s->id.PID);
    WiFiClient client=BtuWifi::http().client();
    client.print("HTTP/1.1 200 OK\r\nContent-Type: image/jpeg\r\nCache-Control: no-store\r\nX-Sensor-Pid: ");
    client.print(pidBuf);
    client.print("\r\nContent-Length: ");
    client.print(fb->len);
    client.print("\r\nConnection: close\r\n\r\n");
    size_t sent=0;
    while(sent<fb->len && client.connected()){
      size_t chunk=fb->len-sent;
      if(chunk>2048) chunk=2048;
      size_t w=client.write(fb->buf+sent,chunk);
      if(w==0) break;
      sent+=w;
    }
    client.stop();
    esp_camera_fb_return(fb);
  });
#endif
  Serial.printf("BTU_CAMERA_INIT ready=%d error=0x%x psram=%d bytes=%u\n",ready,err,psramFound(),ESP.getPsramSize());
}
void loop() {
  BtuWifi::tick();
  if(flashUntil && (long)(millis()-flashUntil)>=0) setFlash(false);
  while(Serial.available()) {
    char ch=Serial.read();
    if(ch=='\n') {
      command.trim();
      if(command=="STATUS") reportStatus();
      if(command=="FLASH 0" || command=="FLASH 1") {
        bool enabled=command=="FLASH 1";
        setFlash(enabled);
        Serial.printf("BTU_FLASH enabled=%d timeout_ms=%d error=0\n",enabled,enabled?15000:0);
      }
      if(ready && (command.startsWith("LENC ") || command.startsWith("BARS "))) {
        bool bars=command.startsWith("BARS ");
        int value=command.substring(5).toInt();
        sensor_t* s=esp_camera_sensor_get();
        int err=(value==0 || value==1)?(bars?s->set_colorbar(s,value):s->set_lenc(s,value)):-1;
        Serial.printf("BTU_CONFIG error=%d\n",err);
      }
      if(ready && command.startsWith("WB ")) {
        int mode=command.substring(3).toInt();sensor_t* s=esp_camera_sensor_get();
        if(mode>=0 && mode<=4 && s) {
          int err=0;err|=s->set_special_effect(s,0);err|=s->set_saturation(s,0);
          err|=s->set_whitebal(s,1);err|=s->set_awb_gain(s,1);err|=s->set_wb_mode(s,mode);
          Serial.printf("BTU_WB mode=%d error=%d\n",mode,err);
        } else Serial.println("BTU_ERROR invalid_mode");
      }
      if(command=="CAPTURE") {
        if(!ready) Serial.println("BTU_ERROR camera_not_ready");
        else {
          // Flush the single-buffer frame and allow automatic exposure/color to settle.
          for(int i=0;i<8;i++) {
            camera_fb_t* old=esp_camera_fb_get();
            if(old) esp_camera_fb_return(old);
            delay(80);
          }
          camera_fb_t* fb=esp_camera_fb_get();
          if(!fb) Serial.println("BTU_ERROR capture_failed");
          else {
            Serial.printf("BTU_JPEG %u %u %u\n",fb->len,fb->width,fb->height);
            Serial.write(fb->buf,fb->len);Serial.println();Serial.println("BTU_END");
            esp_camera_fb_return(fb);
          }
        }
      }
      command="";
    } else if(command.length()<32) command+=ch;
  }
  delay(2);
}
