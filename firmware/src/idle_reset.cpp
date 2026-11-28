#include <Arduino.h>

// Passive reset image: no PWM, movement, sensors or network.
void setup() {
  pinMode(25, OUTPUT);
  pinMode(26, OUTPUT);
  digitalWrite(25, LOW);
  digitalWrite(26, LOW);
  Serial.begin(115200);
  Serial.println("BTU_IDLE_RESET motion=disabled");
}

void loop() {
  if (Serial.available()) {
    while (Serial.available()) Serial.read();
    Serial.println("BTU_IDLE_RESET motion=disabled");
  }
  delay(20);
}
