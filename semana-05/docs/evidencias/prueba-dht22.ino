#include <DHT.h>

DHT dht(15, DHT22);

void setup() {
  Serial.begin(115200);
  dht.begin();
  Serial.println("Prueba DHT22 en GPIO 15 (solo sensor)");
}

void loop() {
  delay(5000);
  const float humidity = dht.readHumidity();
  const float temperature = dht.readTemperature();
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("DHT22: lectura invalida");
    return;
  }
  Serial.printf("sensor=1 | %.1f C | %.1f %%\n", temperature, humidity);
}
