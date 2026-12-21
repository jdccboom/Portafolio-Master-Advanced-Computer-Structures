#include <WiFi.h>
#include <esp_system.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <DHTesp.h>
#include <ArduinoJson.h>
#include "secrets.h"

const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASSWORD = "";
const char* API_URL = "https://biuestacionmetrodologicabackend.onrender.com";
constexpr int DHT_PIN = 15;
constexpr int SENSOR_ID = 1;
constexpr bool USE_SYNTHETIC_READINGS = true;
constexpr unsigned long INTERVAL_MS = 10000UL;
constexpr unsigned long TOKEN_REFRESH_MS = 3599000UL; // 59:59
constexpr unsigned long LOGIN_RETRY_MS = 10000UL;

DHTesp dht;
String accessToken;
unsigned long lastSend = 0;
unsigned long issuedAt = 0;
unsigned long tokenLifetimeMs = TOKEN_REFRESH_MS;
unsigned long lastLoginAttempt = 0;
bool attemptedLogin = false;
bool sentOnce = false;

int postJson(const String& path, const String& payload, bool authenticated, String& response) {
    WiFiClientSecure client;
    // Solo Wokwi: antes de desplegar un dispositivo real, usar un certificado CA.
    client.setInsecure();
    HTTPClient http;
    if (!http.begin(client, String(API_URL) + path)) return -1;
    http.setTimeout(20000);
    http.addHeader("Content-Type", "application/json");
    if (authenticated) http.addHeader("Authorization", "Bearer " + accessToken);
    int status = http.POST(payload);
    if (status > 0) response = http.getString();
    else response = HTTPClient::errorToString(status);
    http.end();
    return status;
}

bool login(bool force = false) {
    unsigned long now = millis();
    if (!force && attemptedLogin && now - lastLoginAttempt < LOGIN_RETRY_MS) return false;
    attemptedLogin = true;
    lastLoginAttempt = now;
    accessToken = "";

    JsonDocument body;
    body["email"] = API_EMAIL;
    body["password"] = API_PASSWORD;
    String payload, response;
    serializeJson(body, payload);
    int status = postJson("/api/login", payload, false, response);
    if (status != 200) {
        // No imprimir cuerpos de autenticación ni credenciales.
        Serial.printf("Login HTTP %d\n", status);
        return false;
    }

    JsonDocument session;
    if (deserializeJson(session, response) || !session["access_token"].is<const char*>()) {
        Serial.println("Login: respuesta sin access_token");
        return false;
    }
    accessToken = session["access_token"].as<String>();
    if (accessToken.isEmpty()) return false;

    // Usar el inicio del login como referencia conservadora, sin desbordar millis().
    issuedAt = now;
    tokenLifetimeMs = TOKEN_REFRESH_MS;
    if (session["expires_in"].is<unsigned long>()) {
        unsigned long seconds = session["expires_in"].as<unsigned long>();
        if (seconds > 0 && seconds <= TOKEN_REFRESH_MS / 1000UL) {
            tokenLifetimeMs = seconds > 1 ? (seconds - 1) * 1000UL : 1000UL;
        }
    }
    Serial.println("Autenticacion exitosa");
    Serial.printf("Proxima renovacion: %lu segundos\n", tokenLifetimeMs / 1000UL);
    return true;
}

bool ensureToken() {
    if (!accessToken.isEmpty() && millis() - issuedAt < tokenLifetimeMs) return true;
    return login();
}

void sendReading(float temperature, float humidity) {
    if (!ensureToken()) return;
    JsonDocument body;
    body["temp"] = temperature;
    body["humedad"] = humidity;
    body["id_sensor"] = SENSOR_ID;
    String payload, response;
    serializeJson(body, payload);

    int status = postJson("/api/datos_sensor", payload, true, response);
    if (status == 401) {
        accessToken = "";
        if (login(true)) status = postJson("/api/datos_sensor", payload, true, response);
        if (status == 401) accessToken = "";
    }
    if (status == 201) {
        Serial.println("Medicion registrada correctamente");
        Serial.printf("Lectura HTTP %d: %s\n", status, response.c_str());
    } else if (status == 403) {
        Serial.println("HTTP 403: permisos insuficientes; no renovar token por este motivo.");
    } else {
        Serial.printf("Lectura HTTP %d\n", status);
    }
}

void setup() {
    Serial.begin(115200);
    dht.setup(DHT_PIN, DHTesp::DHT22);
    randomSeed(esp_random());
    WiFi.mode(WIFI_STA);
    WiFi.setAutoReconnect(true);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD, 6);

    Serial.print("Conectando a WiFi");
    unsigned long start = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - start < 20000UL) {
        delay(250);
        Serial.print(".");
    }
    Serial.println(WiFi.status() == WL_CONNECTED ? "\nWiFi conectado" : "\nWiFi pendiente");
    Serial.println(USE_SYNTHETIC_READINGS ? "Modo datos sinteticos (Wokwi)" : "Modo sensor DHT22");
    Serial.println("Estacion meteorologica IoT iniciada");
}

void loop() {
    unsigned long now = millis();
    if (WiFi.status() != WL_CONNECTED) {
        if (now - lastSend >= INTERVAL_MS) {
            lastSend = now;
            WiFi.reconnect();
        }
        delay(250);
        return;
    }
    // Renovar la sesión en cuanto sea necesario, sin depender de una lectura válida.
    if (!ensureToken()) {
        delay(250);
        return;
    }
    if (!sentOnce || now - lastSend >= INTERVAL_MS) {
        sentOnce = true;
        lastSend = millis();
        float temperature;
        float humidity;
        if (USE_SYNTHETIC_READINGS) {
            temperature = random(2000, 3201) / 100.0f;
            humidity = random(4500, 8501) / 100.0f;
        } else {
            TempAndHumidity reading = dht.getTempAndHumidity();
            temperature = reading.temperature;
            humidity = reading.humidity;
        }
        if (isnan(temperature) || isnan(humidity)) {
            Serial.println("Error leyendo DHT22");
        } else {
            Serial.printf("Temperatura: %.2f C | Humedad: %.2f %%\n", temperature, humidity);
            sendReading(temperature, humidity);
        }
    }
    delay(250);
}
