#include <DHT.h>
#include <time.h>

#include "thingProperties.h"

constexpr uint8_t DHT_PIN = 15;
constexpr unsigned long SAMPLE_INTERVAL_MS = 5000;
constexpr int SENSOR_ID = 1;

DHT dht(DHT_PIN, DHT22);

void setup() {
  Serial.begin(115200);
  dht.begin();
  configTime(0, 0, "pool.ntp.org", "time.nist.gov");
  initProperties();
  ArduinoCloud.begin(ArduinoIoTPreferredConnection);
}

void loop() {
  ArduinoCloud.update();

  static unsigned long lastSample = 0;
  const unsigned long now = millis();
  if (now - lastSample < SAMPLE_INTERVAL_MS) {
    return;
  }
  lastSample = now;

  const float humidity = dht.readHumidity();
  const float temperature = dht.readTemperature();
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("DHT22: lectura inválida");
    return;
  }

  const time_t timestamp = time(nullptr);
  struct tm utc;
  if (timestamp < 1704067200 || !gmtime_r(&timestamp, &utc)) {
    Serial.printf("DHT22: %.1f C | %.1f %% | esperando reloj UTC\n", temperature, humidity);
    return;
  }

  char date[21];
  strftime(date, sizeof(date), "%Y-%m-%dT%H:%M:%SZ", &utc);
  Temperatura = temperature;
  Humeda = humidity;
  idSensor = SENSOR_ID;
  fechaMedicion = date;

  Serial.printf("%s | sensor=%d | %.1f C | %.1f %% | Arduino Cloud=%s\n",
                date, SENSOR_ID, temperature, humidity,
                ArduinoCloud.connected() ? "conectado" : "desconectado");
}
