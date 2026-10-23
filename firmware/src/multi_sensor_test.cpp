#include <Arduino.h>
#include "../shared/settings.h"

// Physical bins 1..5 use settings indices 1..5; entry index 0 is reserved.
// No servo, network, routing or camera code is started by this test.
void setup() {
  Serial.begin(115200);
  for (int i = 1; i <= 5; ++i) {
    pinMode(TRIG[i], OUTPUT);
    digitalWrite(TRIG[i], LOW);
    pinMode(ECHO[i], INPUT);
  }
  delay(300);
  Serial.println("BTU_MULTI_SENSOR_TEST bins=5 motors=disabled");
}

void loop() {
  for (int i = 1; i <= 5; ++i) {
    digitalWrite(TRIG[i], LOW);
    delayMicroseconds(3);
    digitalWrite(TRIG[i], HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG[i], LOW);
    unsigned long duration = pulseIn(ECHO[i], HIGH, 30000);
    if (!duration) Serial.printf("BIN %d timeout: no echo\n", i);
    else {
      float cm = duration * 0.0343f / 2.0f;
      Serial.printf("BIN %d distance_cm=%.1f echo_us=%lu valid=%d\n",
                    i, cm, duration, cm >= 2 && cm <= 400);
    }
    // Only one transmitter active; allow echoes to decay before the next bin.
    delay(80);
  }
}
