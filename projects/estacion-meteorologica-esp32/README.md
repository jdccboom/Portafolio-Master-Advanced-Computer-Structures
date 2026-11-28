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

## Material de referencia

El material de estudio se encuentra en la carpeta `Semana 2/` del espacio de trabajo:

- Guía práctica del circuito ESP32 + DHT22 en Wokwi.
- Arquitectura IoT con ThingSpeak.
- Colección de Postman para la estación IoT.

## Próximos pasos

- [ ] Revisar la guía práctica y definir el circuito.
- [ ] Crear el código inicial del ESP32.
- [ ] Ejecutar la simulación en Wokwi.
- [ ] Configurar el canal y las credenciales de ThingSpeak mediante variables seguras.
- [ ] Validar las lecturas y documentar evidencias.
- [ ] Actualizar el estado del proyecto con resultados reales.

## Validación

Pendiente. Se documentará aquí la prueba ejecutada, los datos observados y cualquier limitación encontrada.
