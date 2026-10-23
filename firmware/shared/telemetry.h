#pragma once
#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <algorithm>
#if __has_include("secrets.h")
#include "secrets.h"
#else
constexpr const char* BTU_WIFI_SSID="";
constexpr const char* BTU_WIFI_PASSWORD="";
constexpr const char* BTU_API_URL="";
constexpr const char* BTU_DEVICE_KEY="";
#endif
struct ApiMessage { char endpoint[16]; char body[768]; };
static QueueHandle_t eventQueue=nullptr, sensorQueue=nullptr;
static void networkTask(void*) {
  ApiMessage current={};bool pending=false;unsigned failures=0;uint32_t reconnectAt=0;
  WiFi.mode(WIFI_STA);
  for(;;) {
    uint32_t now=millis();
    if(WiFi.status()!=WL_CONNECTED) {
      if(now-reconnectAt>=10000 || reconnectAt==0) { reconnectAt=now;WiFi.begin(BTU_WIFI_SSID,BTU_WIFI_PASSWORD); }
      vTaskDelay(pdMS_TO_TICKS(250));continue;
    }
    if(!pending) {
      pending=xQueueReceive(eventQueue,&current,0)==pdTRUE;
      if(!pending) pending=xQueueReceive(sensorQueue,&current,0)==pdTRUE;
    }
    if(pending) {
      HTTPClient http;String url=String(BTU_API_URL)+"/api/v1/"+current.endpoint;
      http.setConnectTimeout(1500);http.setTimeout(1500);
      int status=-1;
      if(http.begin(url)) { http.addHeader("Content-Type","application/json");http.addHeader("X-Device-Key",BTU_DEVICE_KEY);status=http.POST((uint8_t*)current.body,strlen(current.body));http.end(); }
      if(status>=200 && status<300) { pending=false;failures=0; }
      else if(status>=400 && status<500) { Serial.printf("API rejected record: %d\n",status);pending=false;failures=0; }
      else { failures=std::min(failures+1,6u);vTaskDelay(pdMS_TO_TICKS(250u*(1u<<failures))); }
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
}
inline void startNetwork() {
  if(!strlen(BTU_WIFI_SSID) || !strlen(BTU_API_URL) || !strlen(BTU_DEVICE_KEY)) { Serial.println("Telemetry disabled: local secrets not configured");return; }
  eventQueue=xQueueCreate(8,sizeof(ApiMessage));sensorQueue=xQueueCreate(12,sizeof(ApiMessage));
  if(!eventQueue || !sensorQueue) { Serial.println("Telemetry queue allocation failed");return; }
  if(xTaskCreatePinnedToCore(networkTask,"btu-network",6144,nullptr,1,nullptr,0)!=pdPASS) { eventQueue=nullptr;sensorQueue=nullptr;Serial.println("Telemetry task failed"); }
}
inline void enqueueApi(const char* endpoint,const char* body,bool event) {
  QueueHandle_t queue=event?eventQueue:sensorQueue;
  if(!queue) return;
  if(strlen(body)>=sizeof(ApiMessage::body)) { Serial.println("Telemetry record too large");return; }
  ApiMessage message={};strlcpy(message.endpoint,endpoint,sizeof(message.endpoint));strlcpy(message.body,body,sizeof(message.body));
  if(xQueueSend(queue,&message,0)!=pdTRUE) Serial.println(event?"EVENT_QUEUE_FULL: record dropped":"TELEMETRY_QUEUE_FULL: sample dropped");
}
