## Contenido
- `docker-compose.yml`: levanta una base Postgres para el ejercicio.
- `db/init.sql`: crea tablas de staging y destino.
- `data/raw/customers.csv`: datos de ejemplo con errores y duplicados.
- `etl_bad.py`: ETL con malas practicas marcadas con "MALA PRACTICA".
- `etl_solucion.py`: version refactorizada de referencia.
- `requirements.txt`: dependencias minimas.

## Como levantar el entorno
1) Levantar la base:
```
cd etl_malas_practicas
docker compose up -d
```
2) Crear entorno y dependencias:
```
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Como ejecutar el ETL con malas practicas
```
python etl_bad.py
```

## Ejercicios
1) Identificacion: lee `etl_bad.py` y enumera al menos 12 malas practicas. Clasificalas en seguridad, calidad de datos, confiabilidad, performance y mantenibilidad.
2) Priorizacion: decide que corregir primero y justifica el orden.
3) Refactor progresivo: aplica mejoras paso a paso sin cambiar el resultado esperado de la carga.
4) Validacion: define reglas minimas de calidad de datos y evidencia que funcionan.
5) Observabilidad: agrega logging y metricas basicas para el pipeline.

## Paso a paso para resolver
1) Ejecuta `etl_bad.py` y confirma que carga datos.
2) Revisa el codigo y resalta los comentarios "MALA PRACTICA".
3) Lista las fallas y explica el riesgo de cada una.
4) Define un plan de refactor con cambios pequenos (config, validaciones, SQL parametrizado, transacciones, etc.).
5) Implementa cada cambio y valida que el resultado no cambia (mismo conteo de registros validos).
6) Agrega pruebas manuales simples: re-ejecutar el ETL y comprobar idempotencia.

## Explicacion de la solucion
La referencia esta en `etl_solucion.py`. No es perfecta, pero corrige los puntos mas visibles:
- Configuracion externa via variables de entorno (`ETL_DB_HOST`, `ETL_DB_USER`, etc.).
- Logging estructurado con conteos de filas buenas y rechazadas.
- Validaciones basicas (id numerico, email con @, formatos de fecha).
- SQL parametrizado y cargas en batch con `execute_values`.
- Transacciones y cierre correcto de conexion.
- Idempotencia en la tabla destino mediante `ON CONFLICT DO UPDATE`.

Para probar la referencia:
```
python etl_solucion.py
```

## Ideas para ampliar el workshop
- Agregar pruebas unitarias para `validate_and_transform`.
- Hacer el load incremental con watermark.
- Manejar errores con reintentos y backoff.
- Separar capas (extract, transform, load) en modulos.
