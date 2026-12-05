# Decisiones del proyecto

| Decisión | Motivo |
|---|---|
| Conservar filas duplicadas | No hay un identificador de estudiante y filas idénticas no prueban identidad. |
| Conservar valores faltantes | No existe justificación para imputar o eliminar registros globalmente. |
| No derivar niveles académicos | No se proporcionó una clasificación oficial para esas categorías. |
| Publicar Parquet y auditoría | Mantiene tipos y permite rastrear fuente, hash, conteos y validación. |
| No corregir texto automáticamente | La normalización de categorías puede alterar etiquetas de origen sin referencia autorizada. |
