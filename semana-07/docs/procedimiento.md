# Procedimiento de la práctica

1. Crear la rama `feature/dashboard-meteorologico` desde la rama de trabajo del portafolio.
2. Arrancar FastAPI y comprobar los endpoints públicos en `/docs`.
3. Configurar `frontend/.env` con la URL de la API y el sensor.
4. Ejecutar `npm install` y `npm run dev`.
5. Capturar las tarjetas, los tres gráficos, la tabla paginada y las pruebas de filtros.
6. En Postman repetir las consultas sin JWT y conservar las respuestas como evidencia.
7. Registrar una lectura mediante el endpoint protegido desde Wokwi; comparar la lectura con la tabla datos_sensor de Supabase (PostgreSQL) y refrescar el dashboard.
8. Exportar este documento a PDF incorporando las capturas y la contribución de cada integrante.

## Matriz de pruebas

| Prueba | Resultado esperado |
|---|---|
| GET público sin JWT | HTTP 200 y solo campos de medición |
| POST/PUT sin JWT | Rechazo 401/403 |
| Fecha sin lecturas | Mensaje informativo y tabla vacía |
| API detenida | Error de conexión con opción de reintento |
| Cambio de sensor/fecha | Cards, gráficos y tabla cambian juntos |
| Ventana móvil | Grid adaptable sin desbordamiento horizontal |
