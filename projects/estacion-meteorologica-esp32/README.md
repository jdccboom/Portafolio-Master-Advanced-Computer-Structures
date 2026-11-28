# Estación meteorológica ESP32

Proyecto piloto de la Semana 2: construir una estación meteorológica con un ESP32 y un sensor DHT22, simular el circuito en Wokwi y publicar las lecturas en ThingSpeak.

## Estado

🟡 En planificación

Esta ficha inicia el proyecto y sirve como primera aplicación del flujo estándar del portafolio. Los resultados y evidencias se agregarán después de validar el circuito y la integración.

## Objetivo

Capturar temperatura y humedad, procesar las lecturas en el ESP32 y enviarlas a una plataforma IoT para su consulta y visualización.

## Alcance inicial

- Simular el circuito ESP32 + DHT22 en Wokwi.
- Leer temperatura y humedad en intervalos definidos.
- Configurar el envío de datos a ThingSpeak.
- Validar que los datos lleguen correctamente al canal.
- Documentar la arquitectura, configuración y resultados.

## Arquitectura prevista

```text
DHT22 ──> ESP32 ── Wi-Fi ──> ThingSpeak
  │          │                  │
  └──────────┴── Wokwi          └── Gráficas y consulta
```

## Tecnologías

- ESP32
- Sensor DHT22
- Wokwi
- ThingSpeak
- Arduino IDE o entorno compatible

## Organización del entorno

El proyecto tendrá dos formas de ejecución, con Wokwi como referencia reproducible:

### Entorno principal: Wokwi

Wokwi permitirá validar el circuito y el comportamiento del programa sin depender inicialmente de hardware físico. La configuración deberá quedar dentro del proyecto:

```text
estacion-meteorologica-esp32/
├── README.md
├── platformio.ini          # placa, framework y versiones de librerías
├── src/main.cpp            # programa del ESP32
├── diagram.json            # circuito ESP32 + DHT22 en Wokwi
├── wokwi.toml              # firmware compilado que ejecuta Wokwi
├── libraries.txt           # librerías usadas por Wokwi
├── docs/                   # arquitectura, capturas y resultados
└── .env.example            # parámetros de configuración sin secretos
```

### Entorno local: PlatformIO

PlatformIO será el compilador local de referencia. La configuración queda declarada en `platformio.ini`, incluyendo la plataforma ESP32, la placa `esp32dev`, el framework Arduino, la velocidad del monitor serial y las versiones de las librerías. También permitirá compilar y cargar el programa cuando exista hardware físico.

Arduino IDE o Arduino CLI pueden utilizarse como alternativas, pero cualquier diferencia de versiones o configuración deberá documentarse.

## Dependencias

### Software

- Wokwi para la simulación.
- PlatformIO para VS Code o PlatformIO CLI para compilación local.
- Core de placas ESP32 para Arduino.
- Git para control de versiones.
- Postman, únicamente para validar o consultar la API de ThingSpeak si resulta necesario.

### Librerías del firmware

- `DHT sensor library`, para leer temperatura y humedad.
- `Adafruit Unified Sensor`, dependencia de la librería DHT.
- `WiFi`, incluida en el core ESP32.
- `HTTPClient`, incluida en el core ESP32, para publicar datos mediante HTTP.

Las versiones están fijadas inicialmente en `platformio.ini`. `libraries.txt` conserva los nombres de las mismas librerías para que Wokwi pueda resolverlas al trabajar con su flujo de compilación.

## Comandos de trabajo

Ejecutar desde la carpeta del proyecto:

```bash
pio run                         # compilar el firmware
pio run -t clean                # limpiar artefactos locales
pio device monitor -b 115200   # monitor serial con hardware físico
```

Después de compilar, iniciar el simulador desde VS Code con **Wokwi: Start Simulator** y seleccionar `diagram.json`. Wokwi no compila el programa: carga el firmware indicado por `wokwi.toml`, por eso la compilación debe realizarse antes de iniciar la simulación.

## Configuración y secretos

La configuración debe separar valores públicos de credenciales:

| Parámetro | Uso | ¿Se versiona? |
|---|---|:---:|
| Nombre de red Wi-Fi de simulación | Conectar el ESP32 en Wokwi | Sí, si no es una credencial real |
| Contraseña de Wi-Fi real | Conectar hardware físico | No |
| `THINGSPEAK_CHANNEL_ID` | Identificar el canal | Sí, si se considera público |
| `THINGSPEAK_WRITE_API_KEY` | Publicar lecturas | No |
| Intervalo de envío | Controlar la frecuencia de publicación | Sí |

No se deben escribir claves reales en `sketch.ino`, capturas, colecciones de Postman ni commits. Se preparará un `.env.example` con nombres de variables y valores ficticios, y los archivos locales con secretos deberán quedar fuera del control de versiones.

## Decisiones pendientes antes de implementar

- [ ] Confirmar los pines del DHT22 y el modelo exacto de placa ESP32.
- [ ] Definir el intervalo de lectura y el intervalo de publicación a ThingSpeak.
- [ ] Decidir si la publicación se hará por HTTP directo desde el ESP32 o mediante una API intermedia.
- [ ] Confirmar los campos del canal: temperatura, humedad y, si aplica, estado de conexión.
- [ ] Definir el comportamiento ante lecturas inválidas o pérdida de Wi-Fi.
- [ ] Fijar versiones del core ESP32 y de las librerías.
- [x] Crear la configuración inicial de PlatformIO y Wokwi.
- [x] Crear el circuito inicial ESP32 + DHT22.
- [ ] Compilar y ejecutar la primera simulación.
- [ ] Verificar el cableado y la lectura del sensor.
- [ ] Decidir qué evidencias se conservarán: serial monitor, gráficas de ThingSpeak, capturas y respuestas de API.

## Criterios de validación

El proyecto podrá pasar de planificación a implementación validada cuando:

1. El circuito compile y simule correctamente en Wokwi.
2. El monitor serial muestre lecturas válidas de temperatura y humedad.
3. ThingSpeak reciba datos en el canal configurado.
4. Se documente al menos una evidencia de cada validación.
5. El proyecto pueda ejecutarse siguiendo únicamente este README y el archivo `.env.example`.

## Informe académico

La plantilla exige evidencias de Wokwi, ThingSpeak y Supabase, además de un diagrama de arquitectura y una prueba de integración. El borrador del informe se encuentra en [`docs/informe/Informe_Semana_2.md`](docs/informe/Informe_Semana_2.md) y se completará con capturas reales y enlaces públicos después de validar el flujo completo.

## Material de referencia

El material de estudio se encuentra en la carpeta `Semana 2/` del espacio de trabajo:

- Guía práctica del circuito ESP32 + DHT22 en Wokwi.
- Arquitectura IoT con ThingSpeak.
- Colección de Postman para la estación IoT.

## Próximos pasos

- [ ] Revisar la guía práctica y definir el circuito.
- [ ] Preparar `diagram.json`, `libraries.txt` y `.env.example`.
- [ ] Crear el código inicial del ESP32.
- [ ] Ejecutar la simulación en Wokwi.
- [ ] Configurar el canal y las credenciales de ThingSpeak mediante variables seguras.
- [ ] Validar las lecturas y documentar evidencias.
- [ ] Actualizar el estado del proyecto con resultados reales.

## Validación

Pendiente. Se documentará aquí la prueba ejecutada, los datos observados y cualquier limitación encontrada.
