const task = await taskSpace(2);
const page = task.page("p1");
const editor = 'textarea[aria-label="Editor content;Press Alt+F1 for Accessibility Options."]';
const sketch = `#include <DHT.h>

constexpr uint8_t DHT_PIN = 15;
constexpr uint8_t DHT_TYPE = DHT22;
constexpr unsigned long READ_INTERVAL_MS = 2000;

DHT sensor(DHT_PIN, DHT_TYPE);
unsigned long lastReadAt = 0;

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

  Serial.printf("Temperatura: %.1f C | Humedad: %.1f %%\\n", temperature, humidity);
}`;
const diagram = `{
  "version": 1,
  "author": "Juan David Cortes Cortes",
  "editor": "wokwi",
  "parts": [
    { "type": "board-esp32-devkit-c-v4", "id": "esp", "top": 0, "left": 0, "attrs": {} },
    { "type": "wokwi-dht22", "id": "dht1", "top": -40, "left": 180, "attrs": { "temperature": "24", "humidity": "55" } }
  ],
  "connections": [
    [ "esp:3V3", "dht1:VCC", "red", [ "h0" ] ],
    [ "esp:GND.1", "dht1:GND", "black", [ "h0" ] ],
    [ "esp:15", "dht1:SDA", "green", [ "h0" ] ]
  ],
  "dependencies": {}
}`;
await page.fill(editor, sketch);
await page.click("@132", { label: "open diagram editor" });
await page.waitForTimeout(500);
await page.fill(editor, diagram);
await page.waitForTimeout(1000);
console.log(await page.snapshot({ scope: "full_page" }));
