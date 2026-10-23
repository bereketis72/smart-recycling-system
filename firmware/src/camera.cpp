#include <Arduino.h>
#include <ArduinoJson.h>
#include <esp_camera.h>
#include <img_converters.h>
#include <esp_heap_caps.h>
#include "../shared/preprocess.h"
#include "../shared/envelope.h"
#if BTU_LOCAL_INFERENCE
#include <TensorFlowLite_ESP32.h>
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/micro_error_reporter.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "btu_model.h"
#include "model_config.h"
tflite::MicroInterpreter* interpreter=nullptr;
TfLiteTensor* modelInput=nullptr; TfLiteTensor* modelOutput=nullptr;
#endif
HardwareSerial controllerLink(1);
bool cameraReady=false, modelReady=false;
char frame[513]; size_t used=0; bool discard=false;
char cachedId[37]={0}; String cachedReply;

bool initCamera() {
  if(!psramFound()) return false;
  camera_config_t c={}; c.ledc_channel=LEDC_CHANNEL_0; c.ledc_timer=LEDC_TIMER_0;
  // AI Thinker ESP32-CAM profile; microSD unused so UART can use 14/15.
  c.pin_d0=5;c.pin_d1=18;c.pin_d2=19;c.pin_d3=21;c.pin_d4=36;c.pin_d5=39;c.pin_d6=34;c.pin_d7=35;
  c.pin_xclk=0;c.pin_pclk=22;c.pin_vsync=25;c.pin_href=23;c.pin_sccb_sda=26;c.pin_sccb_scl=27;
  c.pin_pwdn=32;c.pin_reset=-1;c.xclk_freq_hz=20000000;
  c.pixel_format=PIXFORMAT_JPEG;c.frame_size=FRAMESIZE_QVGA;c.jpeg_quality=12;c.fb_count=1;
  if(esp_camera_init(&c)!=ESP_OK) return false;
  sensor_t* sensor=esp_camera_sensor_get();
  if(sensor && sensor->id.PID==OV5640_PID) {
    if(sensor->set_special_effect(sensor,0) || sensor->set_saturation(sensor,0) ||
       sensor->set_whitebal(sensor,1) || sensor->set_awb_gain(sensor,1) ||
       sensor->set_wb_mode(sensor,1) || sensor->set_lenc(sensor,0) || sensor->set_colorbar(sensor,0)) return false;
  }
  return true;
}
bool initModel() {
#if BTU_LOCAL_INFERENCE
  static tflite::MicroErrorReporter reporter;
  static tflite::MicroMutableOpResolver<6> resolver;
  if(resolver.AddConv2D()!=kTfLiteOk || resolver.AddDepthwiseConv2D()!=kTfLiteOk || resolver.AddPad()!=kTfLiteOk ||
     resolver.AddMean()!=kTfLiteOk || resolver.AddFullyConnected()!=kTfLiteOk || resolver.AddSoftmax()!=kTfLiteOk) return false;
  const tflite::Model* model=tflite::GetModel(btu_model);
  if(model->version()!=TFLITE_SCHEMA_VERSION) return false;
  // Trial arena, not a measured requirement. Allocation failure returns not_ready.
  constexpr size_t ARENA_BYTES=2*1024*1024;
  uint8_t* arena=(uint8_t*)heap_caps_malloc(ARENA_BYTES,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
  if(!arena) return false;
  static tflite::MicroInterpreter runner(model,resolver,arena,ARENA_BYTES,&reporter);
  interpreter=&runner;
  if(interpreter->AllocateTensors()!=kTfLiteOk) return false;
  modelInput=interpreter->input(0);modelOutput=interpreter->output(0);
  return modelInput->type==kTfLiteInt8 && modelOutput->type==kTfLiteInt8 &&
    modelInput->dims->size==4 && modelInput->dims->data[0]==1 &&
    modelInput->dims->data[1]==MODEL_INPUT_SIZE && modelInput->dims->data[2]==MODEL_INPUT_SIZE &&
    modelInput->dims->data[3]==3 && modelInput->bytes==MODEL_INPUT_SIZE*MODEL_INPUT_SIZE*3 &&
    modelOutput->bytes==5 && std::isfinite(modelInput->params.scale) && modelInput->params.scale>0;
#else
  return false;
#endif
}
void reply(const char* id) {
  if(!strcmp(id,cachedId)) { controllerLink.println(cachedReply); return; }
  JsonDocument result;result["schema_version"]=1;result["event_id"]=id;
  const char* error=nullptr;
  unsigned long before=millis();
  if(!cameraReady || !modelReady) error="not_ready";
#if BTU_LOCAL_INFERENCE
  if(!error) {
    // Discard cached frames, as in the USB test, before classifying a new object.
    for(int i=0;i<8;i++) { camera_fb_t* old=esp_camera_fb_get(); if(old) esp_camera_fb_return(old); delay(80); }
    camera_fb_t* fb=esp_camera_fb_get();
    if(!fb) error="capture_failed";
    else {
      if(fb->width!=320 || fb->height!=240 || fb->format!=PIXFORMAT_JPEG) error="capture_failed";
      size_t rgbBytes=fb->width*fb->height*3;
      uint8_t* rgb=error?nullptr:(uint8_t*)heap_caps_malloc(rgbBytes,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
      uint8_t* tmp=error?nullptr:(uint8_t*)heap_caps_malloc(240*MODEL_INPUT_SIZE*3,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
      uint8_t* resized=error?nullptr:(uint8_t*)heap_caps_malloc(MODEL_INPUT_SIZE*MODEL_INPUT_SIZE*3,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
      if(!rgb || !tmp || !resized) error="inference_failed";
      if(!error && !fmt2rgb888(fb->buf,fb->len,fb->format,rgb)) error="capture_failed";
      if(!error) {
        // ESP32 camera JPEG conversion supplies BGR; model expects RGB.
        for(size_t i=0;i<rgbBytes;i+=3) { uint8_t t=rgb[i];rgb[i]=rgb[i+2];rgb[i+2]=t; }
        btu::resizeRgb(rgb,320,240,tmp,resized,MODEL_INPUT_SIZE);
        for(int i=0;i<MODEL_INPUT_SIZE*MODEL_INPUT_SIZE*3;i++) modelInput->data.int8[i]=btu::quantize(resized[i],modelInput->params.scale,modelInput->params.zero_point);
        if(interpreter->Invoke()!=kTfLiteOk) error="inference_failed";
        else {
          int best=0;
          for(int i=1;i<5;i++) if(modelOutput->data.int8[i]>modelOutput->data.int8[best]) best=i;
          float score=(modelOutput->data.int8[best]-modelOutput->params.zero_point)*modelOutput->params.scale;
          result["type"]="prediction";result["category"]=MODEL_LABELS[best];result["score"]=score;
          result["model_version"]=MODEL_VERSION;result["inference_ms"]=millis()-before;
        }
      }
      free(rgb);free(tmp);free(resized);esp_camera_fb_return(fb);
    }
  }
#endif
  if(error) { result["type"]="camera_error";result["reason"]=error; }
  cachedReply="";serializeJson(result,cachedReply);strlcpy(cachedId,id,sizeof(cachedId));controllerLink.println(cachedReply);
}
void setup() {
  Serial.begin(115200);controllerLink.begin(115200,SERIAL_8N1,14,15);
  cameraReady=initCamera();modelReady=initModel();
  Serial.printf("Camera ready=%d model ready=%d; device validation pending\n",cameraReady,modelReady);
}
void loop() {
  while(controllerLink.available()) {
    int ch=controllerLink.read();
    if(ch=='\n') {
      if(!discard) {
        frame[used]=0;JsonDocument request;
        if(btu::uniqueFlatKeys(frame,used) && !deserializeJson(request,frame,used) && request["schema_version"].is<int>() && request["schema_version"].as<int>()==1 &&
            !strcmp(request["type"]|"","classify_request")) {
          const char* id=request["event_id"]|"";
          if(btu::uuidValid(id)) reply(id);
        }
      }
      used=0;discard=false;
    } else if(!discard) { if(used==512) { used=0;discard=true; } else frame[used++]=char(ch); }
  }
}
