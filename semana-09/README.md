# Semana 09 — WeatherPulse, IoT y MCP

Objetivo: consolidar la estación meteorológica desplegada, integrar un servicio FastMCP independiente que consuma la API pública, desplegarlo en Horizon y demostrar el análisis con un cliente LLM.

## Plan SDD

| Especificación | Alcance | Estado |
|---|---|---|
| [SDD-004](specs/004-consolidacion-tecnica.md) | Consolidación de consultas, dashboard y firmware | Implementación preparada para validación |
| SDD-005 | FastMCP: seis herramientas analíticas de solo lectura | Pendiente de aprobación |
| SDD-006 | CI/CD y despliegue | A cargo del estudiante |
| SDD-007 | Cliente LLM | Pendiente |
| SDD-008 | Validación de integración | Pendiente |
| SDD-009 | Informe, DAFO y Gantt | Pendiente |

Se reutilizan [backend y dashboard de semana 7](../semana-07/dashboard-meteorologico/). El [firmware final de referencia](wokwi/) es una versión reproducible para Wokwi, elaborada a partir de la evidencia aportada. No se duplican los servicios de semanas previas.

La implementación actual utiliza Render y Supabase/PostgreSQL (no AWS Elastic Beanstalk/MySQL); la equivalencia académica está pendiente de acuerdo con el docente. No se publican credenciales.
