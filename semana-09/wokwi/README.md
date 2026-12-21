# Estación WeatherPulse: Wokwi + FastAPI

Firmware reproducible para la entrega final, reconstruido a partir del código y las evidencias de la semana 7. Conserva el proyecto de semana 5 sin modificaciones; no se afirma identidad byte a byte con el sketch remoto.

1. Crear/abrir un proyecto ESP32 en Wokwi; copiar `sketch.ino`, `diagram.json` y `libraries.txt`.
2. Crear `secrets.h` a partir de `secrets.example.h` con una cuenta de prueba autorizada. No subir ese archivo al repositorio ni hacerlo visible en proyectos públicos.
3. Verificar la URL del backend y el `SENSOR_ID`.
4. Ejecutar. El modo sintético genera temperatura (20–32 °C) y humedad (45–85 %) aproximadamente cada 10 s; no representa observaciones físicas. Para el sensor real, desactivar `USE_SYNTHETIC_READINGS` y adaptar red y TLS.
5. La renovación se programa a 3599 s cuando el servidor lo permite, antes si reporta una vigencia menor; HTTP 401 admite un único reintento con nuevo login. HTTP 403 no activa una renovación.
6. Confirmar HTTP 201, ID, timestamp y aparición en el dashboard.

**Seguridad:** `setInsecure()` es exclusivamente para la simulación. Para hardware real no usar ese modo; instalar la CA de confianza y validar TLS. No usar contraseñas de producción para una simulación. El sketch no imprime tokens ni respuestas de autenticación.

Prueba original aportada por el estudiante: https://wokwi.com/projects/483968335601072129 (no se verificó el contenido actual del proyecto remoto).
