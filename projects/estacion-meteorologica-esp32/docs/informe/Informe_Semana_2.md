# CSE6012 – Advanced Computer Structures

## Asignación 1 – Perfil del caso de estudio

**Estudiante:** Juan David Cortes Cortes  
**Fecha de entrega:** 28 de noviembre de 2026  
**Proyecto:** Estación meteorológica IoT con ESP32, DHT22, ThingSpeak y Supabase  
**Estado:** Versión 1 — Wokwi y ThingSpeak validados; Supabase en diagnóstico

> Este documento es el borrador de trabajo del informe PDF. Las capturas y enlaces se incorporarán únicamente después de validar el proyecto desarrollado.

## 1. Descripción breve del proyecto

### Objetivo

Desarrollar una estación meteorológica IoT capaz de capturar temperatura y humedad mediante un ESP32 y un sensor DHT22, publicar las mediciones en ThingSpeak y almacenarlas en Supabase para su consulta y análisis.

### Tecnologías utilizadas

- ESP32 y sensor DHT22.
- Wokwi Online para la simulación, compilación y ejecución reproducible.
- Wi-Fi para la comunicación del dispositivo.
- ThingSpeak para visualización pública.
- Supabase para persistencia de registros.

## 2. Diagrama de arquitectura

El diagrama editable fue elaborado en draw.io e incluye:

```text
DHT22 → ESP32 → Wi-Fi → ThingSpeak
                    └→ Supabase
```

**Archivo editable:** [arquitectura.drawio](../arquitectura/arquitectura.drawio).

El ESP32 ejecuta el programa dentro de Wokwi Online, lee el DHT22 y transmite las mediciones por Wi-Fi. ThingSpeak recibe los campos `Temperatura` y `Humeda` para visualización; Supabase queda destinado a la persistencia histórica con fecha y hora.

## 3. Simulación en Wokwi

### Procedimiento

1. Abrir el proyecto público en Wokwi Online.
2. Revisar `sketch.ino`, `diagram.json` y `libraries.txt`.
3. Ejecutar la simulación desde el editor de Wokwi.
4. Modificar los valores simulados del DHT22.
5. Registrar las lecturas en el monitor serial.

**URL pública del proyecto Wokwi:** https://wokwi.com/projects/481969178598931457  
**Captura del circuito y monitor serial:** [wokwi-evidencia-monitor-serial-recortada.png](evidencias/wokwi-evidencia-monitor-serial-recortada.png). La evidencia muestra el ESP32 conectado al DHT22, Wi-Fi conectado y lecturas seriales de `24.00 C` y `55.00 %`.

**Evidencia de la integración Supabase:** [wokwi-supabase-running-v1.png](evidencias/wokwi-supabase-running-v1.png). La captura registra ThingSpeak `HTTP 200` y el intento de Supabase `HTTP -1`.

> Incidencia de seguridad: la simulación funcional fue validada, pero la clave de escritura de ThingSpeak todavía aparece en el sketch público observado. Antes de la publicación definitiva se debe rotar la clave y retirarla del código público.

## 4. Código fuente

El informe final debe incluir como texto, sin secretos:

- `sketch.ino`.
- `diagram.json`.
- `libraries.txt`.
- Cualquier archivo adicional utilizado.

Las claves Wi-Fi, ThingSpeak y Supabase deben reemplazarse por placeholders o excluirse.

## 5. ThingSpeak

### Configuración requerida

- Canal público creado.
- Campo de temperatura.
- Campo de humedad.
- Al menos 10 mediciones generadas por este proyecto.

**URL pública del canal:** pendiente.  
**Captura de configuración:** pendiente.  
**Captura de gráficos con 10 mediciones:** pendiente.

## 6. Supabase

### Tabla propuesta

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | `bigint` | Identificador del registro |
| `temperature` | `numeric` | Temperatura en grados Celsius |
| `humidity` | `numeric` | Humedad relativa en porcentaje |
| `measured_at` | `timestamptz` | Fecha y hora de la medición |

**Captura de la tabla y sus campos:** pendiente.  
**Captura con mínimo 10 registros:** pendiente.

**Endpoint REST configurado:** `https://dkkvlkgzpopfqcojtzgw.supabase.co/rest/v1/BIUEstacionMetrodologicaSupabase`.

El firmware enviará `temperature` y `humidity` mediante `POST`; `measured_at` se deja a cargo del valor por defecto de la tabla. La anon key se configura únicamente durante la ejecución y no se versiona.

**Resultado de la primera ejecución:** Supabase devolvió `HTTP -1` sin cuerpo de respuesta. La conexión Wi-Fi sí fue exitosa y ThingSpeak respondió correctamente. Este resultado queda como incidencia técnica pendiente de revisar —endpoint, permisos RLS, clave utilizada o conectividad TLS— antes de afirmar la persistencia.

## 7. Prueba de integración

La prueba debe demostrar la siguiente secuencia:

```text
Cambio de valores DHT22 en Wokwi
              ↓
Lectura visible en monitor serial
              ↓
Nuevo punto en ThingSpeak
              ↓
Nuevo registro en Supabase
```

| Prueba | Resultado esperado | Evidencia |
|---|---|---|
| Cambiar temperatura en Wokwi | ThingSpeak refleja el nuevo valor | En progreso |
| Cambiar humedad en Wokwi | ThingSpeak refleja el nuevo valor | En progreso |
| Enviar una medición | Supabase almacena temperatura, humedad y fecha | Bloqueada por HTTP -1 |
| Enviar 10 mediciones | Ambas plataformas muestran datos del proyecto | Pendiente |

## 8. Conclusiones

La primera versión valida la simulación en Wokwi, la lectura del DHT22 y la publicación en ThingSpeak. La persistencia en Supabase todavía requiere diagnóstico porque el endpoint devuelve `HTTP -1`; no se considera completada hasta observar una respuesta HTTP válida y registros en la tabla.

## 9. Matriz de evidencias

| Requisito de la plantilla | Archivo o captura | Estado |
|---|---|:---:|
| Portada | Este informe | 🟡 |
| Descripción del proyecto | Sección 1 | ✅ |
| Arquitectura draw.io | `docs/arquitectura/arquitectura.drawio` | ✅ |
| Circuito Wokwi | `evidencias/wokwi-evidencia-monitor-serial-recortada.png` | ✅ |
| Monitor serial | `evidencias/wokwi-evidencia-monitor-serial-recortada.png` | ✅ |
| Código fuente | Archivos del proyecto | 🟡 |
| ThingSpeak con 10 mediciones | Captura + URL pública | 🟡 |
| Supabase con 10 registros | Captura | 🔴 |
| Prueba de integración | Capturas comparativas | 🔴 |
| Enlaces públicos | Wokwi + ThingSpeak | 🔴 |
| Conclusiones | Sección 8 | 🔴 |

**Leyenda:** ✅ completo · 🟡 en progreso · 🔴 pendiente.
