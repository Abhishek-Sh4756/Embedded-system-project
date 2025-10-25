#include <DHT.h>

#define DHTPIN 2       
#define DHTTYPE DHT11
#define LEDPIN 5     

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  pinMode(LEDPIN, OUTPUT);
  dht.begin();
  Serial.println("Nano Ready");
}

void loop() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd == "ON") {
      analogWrite(LEDPIN, 255);  
      Serial.println("LED_ON");
    } else if (cmd == "OFF") {
      analogWrite(LEDPIN, 0);   
      Serial.println("LED_OFF");
    } else if (cmd == "TEMP") {
      float temp = dht.readTemperature();
      if (isnan(temp)) {
        Serial.println("TEMP_ERROR");
      } else {
        Serial.print("TEMP:");
        Serial.println(temp);  // e.g., TEMP:24.0
      }
    } else if (cmd.startsWith("DIM:")) {
      int brightness = cmd.substring(4).toInt();
      if (brightness >= 0 && brightness <= 255) {
        analogWrite(LEDPIN, brightness);
        Serial.println("DIM_OK");
      } else {
        Serial.println("DIM_ERROR");
      }
    } else {
      Serial.println("UNKNOWN_COMMAND");
    }
  }
}