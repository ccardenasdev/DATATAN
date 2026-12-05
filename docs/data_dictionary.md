# Diccionario de datos observado

El CSV tiene 26 columnas. Los campos se describen por el nombre y tipo inferido; no
se asignan definiciones de negocio más específicas que las respaldadas por esos
nombres. Los valores categóricos y los nulos originales se conservan.

| Grupo | Columnas |
|---|---|
| Colegio | `cole_naturaleza`, `cole_area_ubicacion`, `cole_jornada`, `cole_bilingue`, `cole_genero`, `cole_caracter`, `cole_calendario`, `cole_nombre_establecimiento` |
| Estudiante | `estu_genero`, `estu_edad` |
| Familia y vivienda | `fami_estratovivienda`, `fami_educacionmadre`, `fami_educacionpadre`, `fami_personashogar`, `fami_cuartoshogar`, `fami_tieneinternet`, `fami_tienecomputador`, `fami_tieneautomovil`, `fami_tienelavadora` |
| Resultado | `desemp_ingles`, `punt_ingles`, `punt_matematicas`, `punt_sociales_ciudadanas`, `punt_c_naturales`, `punt_lectura_critica`, `punt_global` |

`estu_edad` y los puntajes se interpretan como campos numéricos. `estu_edad` y
`punt_ingles` se almacenan como enteros anulables cuando todos sus valores no nulos
son enteros. Los dominios categóricos no se convierten en códigos numéricos.

El perfil inicial observó 55,342 filas y 26 columnas en el CSV disponible. Estos
conteos se recalculan en cada ejecución y no constituyen una expectativa codificada.