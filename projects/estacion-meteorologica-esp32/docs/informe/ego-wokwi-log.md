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

### Paso 05 — Compilación local con PlatformIO

- Se ejecutó `pio run` desde la carpeta del proyecto.
- PlatformIO detectó la placa `esp32dev`, el framework Arduino y las librerías DHT.
- Resultado: compilación exitosa.
- Artefactos generados: `.pio/build/esp32dev/firmware.bin` y `.pio/build/esp32dev/firmware.elf`.
- Uso de memoria: RAM 6.6%; Flash 20.7%.
- Nota: fue necesario permitir el acceso de PlatformIO a su caché global porque está fuera del espacio de trabajo.

### Decisión — Wokwi Online como único entorno activo

- PlatformIO queda fuera del flujo de trabajo del proyecto.
- La ejecución, compilación, simulación y captura de evidencias se realizarán únicamente en Wokwi Online.
- Los archivos de PlatformIO se conservan como historial, pero no son requisito para continuar.

### Paso 06 — Inicio del paso 3 del informe

- Objetivo: ejecutar la simulación pública, validar el circuito y capturar el monitor serial.
- Estado: en progreso.

### Paso 07 — Primer intento de compilación en Wokwi Online

- La simulación llegó al compilador de Wokwi.
- Error encontrado: falta la librería `DHTesp.h`.
- Wokwi ofreció instalar `DHT sensor library for ESPx`.
- Antes de instalarla se detectó una clave de escritura de ThingSpeak dentro del sketch público.
- Acción de seguridad: se detuvo la instalación y recompilación para no transmitir una credencial expuesta.
- Pendiente: rotar la clave en ThingSpeak, retirar la credencial del código público y definir una configuración segura para la integración.

### Paso 08 — Revisión de variables ThingSpeak

- La clave de escritura todavía aparece visible dentro del sketch público de Wokwi.
- Se entregó el control al usuario para retirarla o reemplazarla.
- No se continuará con instalación de librerías ni ejecución hasta que la credencial deje de estar expuesta.

### Paso 09 — Sketch Wokwi corregido

- Se agregó `sketch.ino` como fuente local de referencia para Wokwi.
- Se cambió la dependencia a `DHT sensor library for ESPx`, compatible con `DHTesp.h`.
- Se agregó timeout de Wi-Fi para evitar ciclos infinitos.
- Se agregaron prototipos y validaciones para la conexión HTTP con ThingSpeak.
- La API key quedó como `REEMPLAZAR_API_KEY`; no se almacenan credenciales reales.
- Las variables del sketch se ajustaron a `Temperatura` y `Humeda`; se envían como `field1` y `field2`.

### Paso 10 — Simulación Wokwi funcionando y evidencia

- El proyecto público compiló y ejecutó correctamente en Wokwi Online.
- El ESP32 se conectó a `Wokwi-GUEST` y el monitor serial confirmó la conexión Wi-Fi.
- El DHT22 entregó `Temperatura: 24.00 C` y `Humeda: 55.00 %`.
- ThingSpeak respondió con código HTTP `200` y aceptó las lecturas (`ThingSpeak respuesta: 7` durante la captura).
- Evidencia final recortada, sin el editor ni la credencial visible: `evidencias/wokwi-evidencia-monitor-serial-recortada.png`.
- Evidencias auxiliares del estado completo: `evidencias/wokwi-evidencia-estado-actual.png` y `evidencias/wokwi-monitor-serial-funcionando.png`.
- Nota de seguridad: la clave de ThingSpeak aún aparece en el sketch público observado en Wokwi. Debe rotarse y reemplazarse por un mecanismo seguro antes de publicar la versión definitiva.

### Paso 11 — Crear proyecto Wokwi separado para Supabase

- Se creó un segundo proyecto público para separar la validación de Supabase del proyecto base.
- Nombre: `Estacion Meteorologica ESP32 Supabase`.
- URL pública: https://wokwi.com/projects/481974682365171713
- El proyecto quedó creado desde la plantilla ESP32 y se continuará con la carga del circuito DHT22, las librerías y el firmware de persistencia.
- No se cargaron API keys durante la creación.

### Paso 12 — Configurar firmware y circuito del proyecto Supabase

- Se cargaron `sketch.ino` y `diagram.json` desde la configuración local segura.
- Se instaló mediante Library Manager la librería `DHT sensor library for ESPx`.
- Se generó `libraries.txt` dentro del proyecto Wokwi.
- La anon key permanece como `REEMPLAZAR_SUPABASE_ANON_KEY` en el código público.
- Se entregó el control al usuario para que configure la clave directamente en Wokwi y ejecute la validación REST.

### Paso 13 — Evidencia y primera versión del informe

- Se retomó la ejecución del segundo proyecto público en Wokwi.
- Wi-Fi: conectado a `Wokwi-GUEST`.
- DHT22: `Temperatura: 24.00 C` y `Humeda: 55.00 %`.
- ThingSpeak: HTTP `200`, lectura aceptada.
- Supabase: HTTP `-1` sin cuerpo de respuesta; queda como incidencia técnica pendiente.
- Evidencia capturada: `evidencias/wokwi-supabase-running-v1.png`.
- El informe fue actualizado como primera versión, diferenciando validaciones confirmadas y pendientes.
