# Reglas de transformación

Estas reglas se basan en el perfil inicial del archivo disponible. Se debe volver a
perfilar si cambia la fuente.

1. Detectar codificación y separador antes de cargar el CSV; no reescribir la fuente.
2. Normalizar encabezados a `snake_case` y rechazar colisiones entre nombres.
3. Recortar espacios externos solo cuando existan; no cambiar capitalización ni
   categorías sin evidencia de variantes y decisión documentada.
4. Convertir `estu_edad` y `punt_ingles` a `Int64` anulable únicamente cuando los
   valores no nulos sean enteros. Preservar sus nulos.
5. No imputar valores faltantes, descartar filas ni eliminar duplicados.
6. No crear clasificaciones derivadas sin una definición oficial documentada.
7. Validar puntajes de área entre 0 y 100 y puntaje global entre 0 y 500. Un fallo
   se informa como `ERROR`; un incumplimiento crítico de esquema o pérdida de filas
   impide publicar.

El perfil observó 27,671 filas duplicadas respecto de una aparición previa, sin una
llave única de estudiante disponible. Los duplicados se conservan y se incluyen en
la auditoría. La edad máxima observada fue 73; al no existir una regla oficial
disponible, estos valores no se eliminan ni corrigen automáticamente. El perfil no
detectó espacios externos en los valores de texto.