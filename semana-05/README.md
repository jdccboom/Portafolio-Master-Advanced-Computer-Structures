# Semana 05 · Estación meteorológica en la nube

El ESP32 simulado en Wokwi lee temperatura y humedad de un DHT22 conectado al GPIO 15. El firmware toma una muestra cada cinco segundos, registra su hora UTC y actualiza las cuatro variables del Thing `BIUEstacionMetrodologicaThing`.

```mermaid
flowchart LR
  DHT22 -->|GPIO 15| ESP32
  ESP32 -->|Wi-Fi| Cloud[Arduino Cloud]
  Cloud --> Dashboard
```

## Ejecutar

1. En `wokwi/`, copia `arduino_secrets.example.h` a `arduino_secrets.h` y completa `SECRET_DEVICE_ID` y `SECRET_DEVICE_KEY` con los datos del dispositivo asociado al Thing.
2. Compila con `pio run -d wokwi`. El proyecto usa PlatformIO, Espressif32 6.9.0 y las bibliotecas ArduinoIoTCloud 2.10.0 y Adafruit DHT 1.4.6. Si Windows limita la longitud de las rutas, define `PLATFORMIO_LIBDEPS_DIR` con una ruta local corta antes de compilar.
3. Abre `wokwi/` en VS Code y ejecuta **Wokwi: Start Simulator**. Abre el monitor serial y el dashboard de Arduino Cloud.
4. Cambia temperatura y humedad en el DHT22. Compara el monitor serial con `Temperatura`, `Humeda`, `idSensor` y `fechaMedicion` en el Thing. Las variables están configuradas para actualizarse cuando cambia su valor.

## Evidencias

- [Circuito Wokwi](docs/evidencias/wokwi-circuito.png).
- [Dispositivo registrado](docs/evidencias/arduino-devices.png).
- [Variables del Thing](docs/evidencias/arduino-thing.png).
- [Dashboard antes de la prueba](docs/evidencias/arduino-dashboard-inicial.png).

- [Compilación exitosa en PlatformIO](docs/evidencias/compilacion-platformio.txt).
- [Prueba del DHT22 en Wokwi](docs/evidencias/wokwi-prueba-dht22.png), con [lecturas del monitor serial](docs/evidencias/wokwi-serial.txt) y [sketch de diagnóstico](docs/evidencias/prueba-dht22.ino).

El firmware de la estación compiló para el ESP32. En Wokwi, con el mismo circuito y un sketch de diagnóstico dedicado al sensor, el monitor serial registró 24.0 °C y 55.0 %, y luego 27.5 °C y 65.0 % al cambiar el DHT22. El dashboard tiene indicadores y gráficas de temperatura y humedad. Al revisar el dashboard todavía no había telemetría. Quedan pendientes la comprobación de Arduino Cloud con el firmware completo, la integración con Firebase Realtime Database y el informe.
