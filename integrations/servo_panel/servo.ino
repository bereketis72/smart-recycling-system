// Not: Bu klasordeki SERVO_EKRANI_BASLAT.cmd dosyasina cift tikladiginizda
// ESP32'ye yazilim otomatik yuklenir ve tarayicida canli kontrol ekrani acilir!
// Arduino IDE acmaniza gerek yoktur.

#include <Arduino.h>

const int SERVO_PIN = 26;     // ESP32 P26 (GPIO 26)
int KAPALI_ACI = 126;          // Kapali aci
int ACIK_ACI = 55;          // Acik aci (Olu noktaya girmemesi icin sinirlandirilmis)
