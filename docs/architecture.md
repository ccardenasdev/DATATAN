# Arquitectura

## Flujo

`data/raw` → `profiling` → diagnóstico → `transform` → validación → `data/processed`
→ `reports`.

- `config/settings.py`: rutas derivadas de la raíz del proyecto y configuración del log.
- `profiling`: lectura del CSV, perfil de columnas y hallazgos de calidad; no escribe
  en los datos de entrada.
- `transform`: normalización conservadora, tipado documentado, transformación y
  validaciones con severidades.
- `data/raw`: fuente inmutable.
- `data/interim`: espacio para resultados temporales o registros que requieran revisión.
- `data/processed`: Parquet y `audit_report.json`.
- `reports`: resúmenes y figuras generados desde el archivo procesado con auditoría.
- `tests`: pruebas unitarias de las funciones de transformación y validación.

## Contrato de ejecución

`main.py` expone las etapas `profile`, `transform`, `report` y `all`. La publicación
del Parquet se hace mediante archivo temporal y reemplazo atómico. La etapa de
reportes exige una auditoría y no acepta datos sin validar. Los errores `CRITICAL`
detienen la publicación; `WARNING` y `ERROR` se registran para revisión y no se
ocultan.

## Idempotencia y límites

La transformación no elimina filas ni agrega atributos derivados. Repetirla con el
mismo CSV produce los mismos valores procesados; la fecha del registro de auditoría
naturalmente cambia. Sin una llave de estudiante no se puede certificar unicidad
individual. La exactitud y representatividad tampoco se pueden demostrar con el
archivo aislado.