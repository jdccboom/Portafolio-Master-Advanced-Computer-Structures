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

// ===============================
// Supabase REST API
// ===============================
// No publicar la anon key real en Git ni en el proyecto público de Wokwi.
const char* supabaseApiKey = "REEMPLAZAR_SUPABASE_ANON_KEY";
const char* supabaseUrl = "https://dkkvlkgzpopfqcojtzgw.supabase.co/rest/v1/BIUEstacionMetrodologicaSupabase";

constexpr unsigned long MEASUREMENT_INTERVAL_MS = 20000;
constexpr unsigned long WIFI_TIMEOUT_MS = 15000;

void connectToWiFi();
void enviarThingSpeak(float Temperatura, float Humeda);
void enviarSupabase(float Temperatura, float Humeda);

void setup() {
  Serial.begin(115200);
  dhtSensor.setup(DHT_PIN, DHTesp::DHT22);
  connectToWiFi();
  Serial.println("Estacion meteorologica IoT iniciada");
}

void loop() {
  const TempAndHumidity data = dhtSensor.getTempAndHumidity();
  const float Temperatura = data.temperature;
  const float Humeda = data.humidity;

  if (isnan(Temperatura) || isnan(Humeda)) {
    Serial.println("Error leyendo DHT22");
    delay(MEASUREMENT_INTERVAL_MS);
    return;
  }

  Serial.println("====================");
  Serial.printf("Temperatura: %.2f C\n", Temperatura);
  Serial.printf("Humeda: %.2f %%\n", Humeda);

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi desconectado; intentando reconectar");
    connectToWiFi();
  }

  if (WiFi.status() == WL_CONNECTED && String(thingSpeakApiKey) != "REEMPLAZAR_API_KEY") {
    enviarThingSpeak(Temperatura, Humeda);
  } else if (String(thingSpeakApiKey) == "REEMPLAZAR_API_KEY") {
    Serial.println("ThingSpeak omitido: falta configurar la API key");
  }

  if (WiFi.status() == WL_CONNECTED && String(supabaseApiKey) != "REEMPLAZAR_SUPABASE_ANON_KEY") {
    enviarSupabase(Temperatura, Humeda);
  } else if (String(supabaseApiKey) == "REEMPLAZAR_SUPABASE_ANON_KEY") {
    Serial.println("Supabase omitido: falta configurar la anon key");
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

void enviarThingSpeak(float Temperatura, float Humeda) {
  WiFiClientSecure client;
  client.setInsecure(); // Solo para la simulación de Wokwi.

  HTTPClient http;
  String url = String(thingSpeakUrl) + "?api_key=" + thingSpeakApiKey +
               "&field1=" + String(Temperatura, 2) +
               "&field2=" + String(Humeda, 2);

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

void enviarSupabase(float Temperatura, float Humeda) {
  WiFiClientSecure client;
  client.setInsecure(); // Solo para la simulación de Wokwi.

  HTTPClient http;
  if (!http.begin(client, supabaseUrl)) {
    Serial.println("No se pudo iniciar la conexión con Supabase");
    return;
  }

  http.addHeader("apikey", supabaseApiKey);
  http.addHeader("Authorization", String("Bearer ") + supabaseApiKey);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("Prefer", "return=minimal");

  // Columnas esperadas: temperature, humidity y measured_at con valor por defecto.
  const String payload = String("{\"temperature\":") + String(Temperatura, 2) +
                         String(",\"humidity\":") + String(Humeda, 2) + "}";
  const int httpCode = http.POST(payload);

  Serial.print("Supabase HTTP Code: ");
  Serial.println(httpCode);

  if (httpCode == HTTP_CODE_CREATED || httpCode == HTTP_CODE_OK) {
    Serial.println("Registro guardado en Supabase");
  } else {
    Serial.print("Supabase respuesta: ");
    Serial.println(http.getString());
  }

  http.end();
}
