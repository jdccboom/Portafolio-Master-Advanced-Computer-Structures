#include <Arduino.h>
#include <DHT.h>

namespace {
constexpr uint8_t DHT_PIN = 15;
constexpr uint8_t DHT_TYPE = DHT22;
constexpr unsigned long READ_INTERVAL_MS = 2000;

DHT sensor(DHT_PIN, DHT_TYPE);
unsigned long lastReadAt = 0;
}

void setup() {
  Serial.begin(115200);
  sensor.begin();
  Serial.println("Estacion meteorologica ESP32 iniciada");
}

void loop() {
  const unsigned long now = millis();
  if (now - lastReadAt < READ_INTERVAL_MS) {
    return;
  }
  lastReadAt = now;

  const float humidity = sensor.readHumidity();
  const float temperature = sensor.readTemperature();

  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("Error: no se pudo leer el sensor DHT22");
    return;
  }

  Serial.printf("Temperatura: %.1f C | Humedad: %.1f %%\n", temperature, humidity);
}
