#include <Arduino.h>

#define IR_PIN A1
#define DIODE_PIN 2

const unsigned long TIME = 30; // [ms]
unsigned long lastswitch = 0;

void setup() {
  Serial.begin(115200);
  pinMode(DIODE_PIN, OUTPUT);
  pinMode(IR_PIN, INPUT);

  digitalWrite(DIODE_PIN, HIGH);
}

void loop() {
  if (millis() - lastswitch >= TIME) {
    lastswitch = millis();
    Serial.println(analogRead(IR_PIN));
  }
}
