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
- Persistir las lecturas en Supabase mediante su API REST.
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

En ThingSpeak, `field1` corresponde a `Temperatura` y `field2` corresponde a `Humeda`.

Supabase utiliza el endpoint REST de la tabla `BIUEstacionMetrodologicaSupabase`. El firmware envía `temperature` y `humidity`; la columna `measured_at` debe tener un valor por defecto basado en la hora actual.

## Organización del entorno

El proyecto se desarrollará únicamente en **Wokwi Online**. La simulación pública será la fuente de verdad para el circuito, el firmware, las librerías y las evidencias del informe.

### Entorno de trabajo: Wokwi Online

Wokwi permitirá validar el circuito y el comportamiento del programa sin depender de hardware físico. La configuración se mantendrá dentro del proyecto público:

```text
estacion-meteorologica-esp32/
├── README.md
├── sketch.ino              # programa del ESP32 en Wokwi
├── diagram.json            # circuito ESP32 + DHT22
├── libraries.txt           # librerías usadas por Wokwi
├── docs/                   # arquitectura, capturas y resultados
└── .env.example            # parámetros de configuración sin secretos
```

## Dependencias

### Software

- Wokwi para la simulación.
- Wokwi Online.
- Git para control de versiones y registro del proyecto.
- Postman, únicamente para validar o consultar la API de ThingSpeak si resulta necesario.

### Librerías del firmware

- `DHT sensor library`, para leer temperatura y humedad.
- `Adafruit Unified Sensor`, dependencia de la librería DHT.
- `WiFi`, incluida en el core ESP32.
- `HTTPClient`, incluida en el core ESP32, para publicar datos mediante HTTP.

`libraries.txt` conserva las librerías que Wokwi debe instalar para compilar el sketch online.

## Flujo de ejecución en Wokwi

1. Abrir el [proyecto público de Wokwi](https://wokwi.com/projects/481969178598931457).
2. Revisar `sketch.ino`, `diagram.json` y `libraries.txt` dentro del editor online.
3. Iniciar la simulación con el control de reproducción de Wokwi.
4. Observar el circuito y el monitor serial.
5. Modificar los valores del DHT22 y registrar las lecturas para el informe.

Los archivos de PlatformIO que existen en la carpeta se conservan como historial de una configuración anterior, pero no forman parte del flujo activo ni son necesarios para ejecutar el proyecto en Wokwi Online.

## Configuración y secretos

La configuración debe separar valores públicos de credenciales:

| Parámetro | Uso | ¿Se versiona? |
|---|---|:---:|
| Nombre de red Wi-Fi de simulación | Conectar el ESP32 en Wokwi | Sí, si no es una credencial real |
| Contraseña de Wi-Fi real | Conectar hardware físico | No |
| `THINGSPEAK_CHANNEL_ID` | Identificar el canal | Sí, si se considera público |
| `THINGSPEAK_WRITE_API_KEY` | Publicar lecturas | No |
| `SUPABASE_ANON_KEY` | Insertar lecturas mediante REST | No |
| `SUPABASE_REST_URL` | Endpoint REST de la tabla | Sí |
| Intervalo de envío | Controlar la frecuencia de publicación | Sí |

No se deben escribir claves reales en `sketch.ino`, capturas, colecciones de Postman ni commits. Se preparará un `.env.example` con nombres de variables y valores ficticios, y los archivos locales con secretos deberán quedar fuera del control de versiones.

## Decisiones pendientes antes de implementar

- [ ] Confirmar los pines del DHT22 y el modelo exacto de placa ESP32.
- [ ] Definir el intervalo de lectura y el intervalo de publicación a ThingSpeak.
- [ ] Decidir si la publicación se hará por HTTP directo desde el ESP32 o mediante una API intermedia.
- [ ] Confirmar los campos del canal: temperatura, humedad y, si aplica, estado de conexión.
- [ ] Definir el comportamiento ante lecturas inválidas o pérdida de Wi-Fi.
- [ ] Fijar versiones del core ESP32 y de las librerías.
- [x] Crear el proyecto público y la configuración inicial de Wokwi.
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
- [ ] Configurar la anon key de Supabase únicamente durante la validación, sin subirla a Git.
- [ ] Validar las lecturas y documentar evidencias.
- [ ] Actualizar el estado del proyecto con resultados reales.

## Validación

Pendiente. Se documentará aquí la prueba ejecutada, los datos observados y cualquier limitación encontrada.
