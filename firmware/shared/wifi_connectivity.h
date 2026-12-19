#pragma once
// Connectivity-only test: read-only authenticated health endpoint; no actuator routes.
#if defined(BTU_WIFI_CONNECTIVITY)
#include <WiFi.h>
#include <WebServer.h>
#include "wifi_credentials.h"
namespace BtuWifi {
static WebServer server(80);
static bool serverStarted=false;
static unsigned long lastAttempt=0;
static const char* deviceRole="unknown";
inline WebServer& http() { return server; }
inline bool checkAuth() {
  if(server.header("X-BTU-Key")!=BTU_WIFI_TEST_KEY){
    server.send(401,"application/json","{\"error\":\"unauthorized\"}");
    return false;
  }
  return true;
}
inline void begin(const char* role) {
  deviceRole=role;
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(BTU_WIFI_TEST_SSID,BTU_WIFI_TEST_PASSWORD);
  lastAttempt=millis();
  const char* headers[]={"X-BTU-Key"};
  server.collectHeaders(headers,1);
  server.on("/health",HTTP_GET,[](){
    if(!checkAuth()) return;
#if defined(BTU_WIFI_FULL)
    const char* connOnly="false";
#else
    const char* connOnly="true";
#endif
    String body="{\"role\":\""+String(deviceRole)+"\",\"transport\":\"wifi\",\"connectivity_only\":"+String(connOnly)+",\"uptime_ms\":"+String(millis())+"}";
    server.sendHeader("Cache-Control","no-store");
    server.send(200,"application/json",body);
  });
  server.onNotFound([](){server.send(404,"application/json","{\"error\":\"not_found\"}");});
}
inline void tick() {
  if(WiFi.status()==WL_CONNECTED){
    if(!serverStarted){server.begin();serverStarted=true;}
    server.handleClient();
  } else if(millis()-lastAttempt>=15000){lastAttempt=millis();WiFi.reconnect();}
}
inline void serialStatus() {
  Serial.print("BTU_WIFI connected=");Serial.print(WiFi.status()==WL_CONNECTED?1:0);
  Serial.print(" ip=");Serial.print(WiFi.localIP());
  Serial.print(" role=");Serial.println(deviceRole);
}
inline void appendJson() {
  Serial.print(",\"wifi_connected\":");Serial.print(WiFi.status()==WL_CONNECTED?"true":"false");
  Serial.print(",\"wifi_ip\":\"");Serial.print(WiFi.localIP());Serial.print("\"");
}
}
#else
namespace BtuWifi {
inline void begin(const char*){}
inline void tick(){}
inline void serialStatus(){}
inline void appendJson(){}
}
#endif
