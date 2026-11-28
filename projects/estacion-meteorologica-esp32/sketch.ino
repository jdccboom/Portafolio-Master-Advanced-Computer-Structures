#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <DHTesp.h>

// ===============================
// Wi-Fi de Wokwi
// ===============================
const char* ssid = "Wokwi-GUEST";
const char* password = "";

// ===============================
// Sensor DHT22
// ===============================
constexpr uint8_t DHT_PIN = 15;
DHTesp dhtSensor;

// ===============================
// ThingSpeak
// ===============================
// Reemplazar localmente. No publicar claves reales en Wokwi ni Git.
const char* thingSpeakApiKey = "REEMPLAZAR_API_KEY";
const char* thingSpeakUrl = "https://api.thingspeak.com/update";

constexpr unsigned long MEASUREMENT_INTERVAL_MS = 20000;
constexpr unsigned long WIFI_TIMEOUT_MS = 15000;

void connectToWiFi();
void enviarThingSpeak(float temperature, float humidity);

void setup() {
  Serial.begin(115200);
  dhtSensor.setup(DHT_PIN, DHTesp::DHT22);
  connectToWiFi();
  Serial.println("Estacion meteorologica IoT iniciada");
}

void loop() {
  const TempAndHumidity data = dhtSensor.getTempAndHumidity();
  const float temperature = data.temperature;
  const float humidity = data.humidity;

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("Error leyendo DHT22");
    delay(MEASUREMENT_INTERVAL_MS);
    return;
  }

  Serial.println("====================");
  Serial.printf("Temperatura: %.2f C\n", temperature);
  Serial.printf("Humedad: %.2f %%\n", humidity);

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi desconectado; intentando reconectar");
    connectToWiFi();
  }

  if (WiFi.status() == WL_CONNECTED && String(thingSpeakApiKey) != "REEMPLAZAR_API_KEY") {
    enviarThingSpeak(temperature, humidity);
  } else if (String(thingSpeakApiKey) == "REEMPLAZAR_API_KEY") {
    Serial.println("ThingSpeak omitido: falta configurar la API key");
  }

  delay(MEASUREMENT_INTERVAL_MS);
}

void connectToWiFi() {
  WiFi.begin(ssid, password);
  Serial.print("Conectando a WiFi");

  const unsigned long startedAt = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - startedAt < WIFI_TIMEOUT_MS) {
    delay(500);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi conectado");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nNo fue posible conectar al WiFi");
  }
}

void enviarThingSpeak(float temperature, float humidity) {
  WiFiClientSecure client;
  client.setInsecure(); // Solo para la simulación de Wokwi.

  HTTPClient http;
  String url = String(thingSpeakUrl) + "?api_key=" + thingSpeakApiKey +
               "&field1=" + String(temperature, 2) +
               "&field2=" + String(humidity, 2);

  if (!http.begin(client, url)) {
    Serial.println("No se pudo iniciar la conexión con ThingSpeak");
    return;
  }

  http.setTimeout(10000);
  const int httpCode = http.GET();
  Serial.print("ThingSpeak HTTP Code: ");
  Serial.println(httpCode);

  if (httpCode > 0) {
    const String response = http.getString();
    Serial.print("ThingSpeak respuesta: ");
    Serial.println(response);

    if (httpCode == HTTP_CODE_OK && response != "0") {
      Serial.println("Datos enviados correctamente");
    } else {
      Serial.println("ThingSpeak no guardó la lectura");
    }
  } else {
    Serial.println("Error de conexión con ThingSpeak");
  }

  http.end();
}
