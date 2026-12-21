# Advanced Computer Structures

<div align="center">

### Portafolio de proyectos · Maestría en Ingeniería de Software

Construcción de soluciones conectadas, arquitecturas IoT y sistemas inteligentes mediante prototipos prácticos, datos y servicios cloud.

![Estado](https://img.shields.io/badge/estado-en%20construcción-f59e0b?style=for-the-badge)
![Enfoque](https://img.shields.io/badge/enfoque-IoT%20%7C%20Cloud%20%7C%20IA-2563eb?style=for-the-badge)
![Programa](https://img.shields.io/badge/programa-Maestría%20en%20Ingeniería%20de%20Software-111827?style=for-the-badge)

</div>

## Sobre este portafolio

Este repositorio reúne los proyectos, experimentos y aprendizajes desarrollados en la materia **Advanced Computer Structures**, dentro de la Maestría en Ingeniería de Software con concentración en Inteligencia Artificial.

La idea es convertir cada semana de estudio en una evidencia concreta: un prototipo funcional, una arquitectura explicada y una reflexión sobre las decisiones técnicas tomadas.

## Ruta de aprendizaje

| Semana | Tema / práctica | Evidencia esperada | Estado |
|:---:|---|---|:---:|
| 01 | Fundamentos y caso de estudio de arquitectura IoT | Análisis del problema y diseño inicial | 🟡 En progreso |
| 02 | ESP32, DHT22, Wokwi y ThingSpeak | Estación meteorológica conectada | 🟡 En progreso |
| 03 | Backendless, Supabase y Arduino Cloud | Integración con servicios cloud | 🟡 En progreso |
| 04 | GPS, Firebase y Google Maps | Geolocalización y visualización de datos | 🟡 En progreso |
| 07 | Dashboard React para estación meteorológica | Lecturas públicas, gráficos y tabla histórica | 🟡 En progreso |
| 09 | IoT integrado con FastMCP y LLM | Consolidación, consultas analíticas, Horizon y cliente LLM | 🟡 En progreso |

> La carpeta de cada semana contiene el material de referencia y las guías. Los entregables implementados se organizan en este repositorio como proyectos independientes.

## Proyectos

Los proyectos se organizan como entregables independientes y se desarrollan en ramas `feature` propias.

| Proyecto | Descripción | Tecnologías |
|---|---|---|
| [Estación meteorológica ESP32](projects/estacion-meteorologica-esp32/) | Lectura de temperatura y humedad con publicación en ThingSpeak | ESP32 · DHT22 · Wokwi · ThingSpeak |
| [Semana 05 · Estación meteorológica en la nube](semana-05/) | ESP32 y DHT22 con visualización en Arduino Cloud | ESP32 · DHT22 · Wokwi · Arduino Cloud |
| [Semana 07 · Dashboard meteorológico](semana-07/) | Dashboard React para consultas públicas de FastAPI y Supabase/PostgreSQL | React · TypeScript · MUI · Recharts · FastAPI |
| [Semana 09 · WeatherPulse + MCP](semana-09/) | Consolidación y plan de integración con herramientas MCP; aún en desarrollo | Wokwi · FastAPI · React · Supabase |

## Flujo de trabajo estándar

Este es el flujo que seguiremos para cada proyecto de la materia:

1. **Estudiar:** revisar el material y la guía de la semana correspondiente.
2. **Planificar:** definir el objetivo, alcance, arquitectura y criterios de validación.
3. **Crear rama:** trabajar en `feature/<nombre-del-proyecto>`; no desarrollar directamente en `main`.
4. **Construir:** implementar el prototipo manteniendo código, documentación, datos y evidencias organizados.
5. **Validar:** ejecutar pruebas o una demostración manual y registrar los resultados.
6. **Documentar:** completar el README del proyecto con arquitectura, instalación, uso, resultados y aprendizajes.
7. **Revisar:** comprobar que el proyecto se entienda y pueda reproducirse desde cero.
8. **Integrar:** hacer commit con un mensaje descriptivo y fusionar la rama en `main` cuando el proyecto esté validado.

La carpeta del proyecto debe conservar la evidencia suficiente para entender qué se hizo, por qué se tomaron las decisiones técnicas y cómo repetir la demostración.

## Tecnologías exploradas

`ESP32` · `DHT22` · `Wokwi` · `ThingSpeak` · `Supabase` · `Arduino Cloud` · `Firebase Realtime Database` · `Google Maps`

## Cómo navegar el repositorio

Cada proyecto tendrá su propia carpeta y README. La documentación seguirá esta estructura:

```text
proyecto/
├── README.md              # contexto, arquitectura y guía de uso
├── src/                   # código fuente
├── docs/                  # diagramas, decisiones y evidencias
├── data/                  # datos de prueba, si aplica
└── .env.example           # variables requeridas, sin secretos
```

## Mi enfoque

> Aprender construyendo: conectar dispositivos, entender los datos y explicar las decisiones que convierten un prototipo en una solución reproducible.

## Próximos pasos

- [ ] Crear la primera carpeta de proyecto dentro del portafolio.
- [x] Definir el flujo estándar de trabajo.
- [x] Crear la ficha inicial del proyecto de la Semana 2.
- [ ] Añadir el diagrama de arquitectura y las instrucciones de ejecución.
- [ ] Documentar resultados y aprendizajes por semana.
- [ ] Incorporar pruebas, capturas y enlaces a demostraciones.

---

<div align="center">

Hecho como parte de la Maestría en Ingeniería de Software · Concentración en Inteligencia Artificial

</div>
