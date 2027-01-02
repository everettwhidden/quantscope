#include <Adafruit_INA219.h>

Adafruit_INA219 ina;

const int pin = 2;

void setup() {
  Serial.begin(115200);
  
  if (!ina.begin()) {
    Serial.println("Error, sensor not detected");
    while (true) {}
  }
  pinMode(pin, INPUT);
  Serial.println("ms,volts,mA,running");
}

void loop() {
  unsigned long time = millis();
  const float voltage = ina.getBusVoltage_V();
  const float current = ina.getCurrent_mA();
  const int pin_read = digitalRead(pin);
  
  Serial.print(time);
  Serial.print(",");
  Serial.print(voltage, 3);
  Serial.print(",");
  Serial.print(current, 3);
  Serial.print(",");
  Serial.println(pin_read);
  delay(10);
}