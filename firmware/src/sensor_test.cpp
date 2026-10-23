#include <Arduino.h>

// Single HC-SR04 bench test. ECHO must pass through the 1k/2k divider.
constexpr int TRIG_PIN = 13;
constexpr int ECHO_PIN = 34;

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, LOW);
  pinMode(ECHO_PIN, INPUT);
  delay(300);
  Serial.println("BTU_SENSOR_TEST trig=13 echo=34 motors=disabled");
}

void loop() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(3);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long duration = pulseIn(ECHO_PIN, HIGH, 30000);
  if (duration == 0) Serial.println("SENSOR timeout: no echo");
  else {
    float cm = duration * 0.0343f / 2.0f;
    Serial.printf("SENSOR distance_cm=%.1f echo_us=%lu valid=%d\n", cm, duration,
                  cm >= 2 && cm <= 400);
  }
  delay(500);
}
