# Log de trabajo con ego lite y Wokwi

Proyecto: Estación meteorológica ESP32 + DHT22  
Rama: `feature/estacion-meteorologica-esp32`  
Fecha de inicio: 28 de noviembre de 2026

Los scripts de automatización usados durante las rondas de ego se conservan en [`tools/ego/`](../../tools/ego/).

## Registro

### Paso 01 — Abrir ego lite y verificar Wokwi

- Se abrió ego lite desde `C:\Program Files\Citro Labs\ego lite\Application\ego.exe`.
- Se inició una sesión persistente de navegador para este proyecto.
- Se navegó a `https://wokwi.com/`.
- Resultado: Wokwi cargó correctamente y mostró la opción **SIGN IN**.
- Evidencia: página inicial de Wokwi observada en ego lite.

### Paso 02 — Acceso a Wokwi

- Se abrió el diálogo de acceso de Wokwi.
- Estado: pendiente de autorización manual del usuario.
- Acción requerida: seleccionar **SIGN IN** e ingresar con la cuenta del usuario.
- Restricción: no se solicitarán ni almacenarán credenciales, contraseñas o códigos MFA.

### Paso 03 — Crear proyecto público ESP32

- Se abrió la plantilla ESP32 de Wokwi.
- Se cargó el sketch de lectura del DHT22 en GPIO 15.
- Se cargó el diagrama ESP32 + DHT22.
- Se añadieron `DHT sensor library` y `Adafruit Unified Sensor`.
- Se guardó el proyecto como público.
- URL pública: https://wokwi.com/projects/481969178598931457

### Paso 04 — Intento de iniciar simulación

- Se intentó iniciar con el botón de simulación, `Ctrl + Enter` y clic visual sobre el canvas.
- Resultado observado: el panel de simulación permanece negro y no aparece monitor serial ni circuito renderizado.
- Evidencias preliminares guardadas:
  - `evidencias/wokwi-editor.png`
  - `evidencias/wokwi-diagram.png`
  - `evidencias/wokwi-simulation-attempt.png`
  - `evidencias/wokwi-after-canvas-click.png`
- Estado: incidencia pendiente; no se considera todavía una validación funcional.
