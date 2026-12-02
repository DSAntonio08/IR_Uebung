#include <Arduino.h>

#define IR_PIN A1
#define DIODE_PIN 2

const unsigned long TIME = 30; // [ms]
const unsigned long WINDOW =
    20; // [ms] averaging window, 1 mains period at 50 Hz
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
    uint32_t sum = 0;
    uint16_t count = 0;
    const unsigned long start_time = millis();
    while (millis() - start_time < WINDOW) {
      sum += analogRead(IR_PIN);
      count++;
    }
    // Print only the avg of the 178 reads taken
    Serial.println((float)sum / count, 1);
  }
}
