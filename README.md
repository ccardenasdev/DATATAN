# Data Tank

Pipeline local para perfilar, transformar y analizar los resultados Saber 11 de Medellín (2022).
El archivo de origen se conserva en `data/raw/`; los resultados se generan en Parquet.

## Requisitos

- Python 3.12 o superior.
- Dependencias instaladas desde `pyproject.toml`.

## Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

En Linux o macOS, activa el entorno con `source .venv/bin/activate`.
La instalación de Jupyter es opcional: `python -m pip install -e ".[notebook]"`.

## Ejecución

El CSV esperado es `data/raw/saber11_medellin_2022.csv`.

```powershell
python main.py profile
python main.py transform
python main.py report
python main.py all
```

También se puede especificar otra ruta de entrada con `--source ruta/al/archivo.csv`.
`profile` genera diagnóstico en `reports/output/profiling/` sin modificar el CSV.
`transform` valida y publica `data/processed/saber11_medellin_2022_processed.parquet`
y su auditoría. `report` genera análisis y figuras a partir exclusivamente de esos
datos procesados cuando existe una auditoría sin errores críticos.

## Decisiones sobre los datos

El perfilamiento encontró filas completas duplicadas, pero no existe identificador de
estudiante que permita distinguir repeticiones de personas diferentes. Por eso se
conservan y se documentan; los conteos de reportes son conteos de filas, no de
estudiantes únicos verificados. Los valores faltantes también se conservan. No se
derivan niveles de rendimiento ni categorías que no estén definidas por una fuente
oficial.

## Calidad y pruebas

```powershell
python -m pytest
python -m ruff check .
```

Las rutas se resuelven desde el proyecto con `pathlib`; el pipeline no requiere
servicios externos.

## Estructura del proyecto

```text
data-tank/
├── data/
│   ├── raw/
│   │   └── saber11_medellin_2022.csv
│   ├── interim/
│   └── processed/
│       ├── saber11_medellin_2022_processed.parquet
│       └── audit_report.json
├── profiling/
│   ├── __init__.py
│   ├── exploration.py
│   ├── data_quality.py
│   └── profiling_report.py
├── transform/
│   ├── __init__.py
│   ├── cleaning.py
│   ├── normalization.py
│   ├── transformation.py
│   └── validation.py
├── reports/
│   ├── __init__.py
│   ├── analysis.py
│   ├── visualization.py
│   ├── figures/
│   └── output/
│       ├── profiling/
│       └── analysis/
├── notebooks/
│   └── 01_exploration.ipynb
├── tests/
│   ├── test_profiling.py
│   ├── test_cleaning.py
│   ├── test_validation.py
│   └── test_reports.py
├── config/
│   ├── __init__.py
│   └── settings.py
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── transformation_rules.md
│   └── decisions.md
├── logs/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── .env.example
├── pyproject.toml
├── README.md
└── main.py
```

## Responsabilidad de los archivos y carpetas

### Datos

- `data/raw/`: conserva el CSV original sin modificaciones ni sobrescrituras.
- `data/raw/saber11_medellin_2022.csv`: fuente principal del procesamiento.
- `data/interim/`: espacio para datos intermedios, registros rechazados o registros
  que requieran revisión manual.
- `data/processed/`: contiene la salida validada y su trazabilidad.
- `data/processed/saber11_medellin_2022_processed.parquet`: dataset procesado
  principal conservado en formato columnar.
- `data/processed/audit_report.json`: registra origen, hash, fecha, conteos,
  transformaciones y resultado de las validaciones.

### Perfilamiento

- `profiling/__init__.py`: expone el paquete de perfilamiento.
- `profiling/exploration.py`: detecta codificación y separador; carga el CSV y calcula
  dimensiones, tipos, memoria, cardinalidad, estadísticas y posibles identificadores.
- `profiling/data_quality.py`: evalúa completitud, unicidad observada, validez,
  consistencia, duplicados, valores atípicos y condiciones que requieren revisión.
- `profiling/profiling_report.py`: genera los JSON, CSV y Markdown de perfilamiento
  sin modificar el archivo fuente.

### Transformación

- `transform/__init__.py`: expone el paquete de transformación.
- `transform/cleaning.py`: aplica correcciones de tipo conservadoras y conserva los
  valores nulos.
- `transform/normalization.py`: normaliza nombres de columnas a `snake_case` y elimina
  espacios externos de cadenas sin homologar categorías sin evidencia.
- `transform/transformation.py`: aplica reglas aprobadas y centraliza futuras variables
  derivadas documentadas.
- `transform/validation.py`: valida columnas obligatorias, tipos, rangos, conteos y
  duplicados mediante severidades `INFO`, `WARNING`, `ERROR` y `CRITICAL`.

### Reportes

- `reports/__init__.py`: expone el paquete de reportes.
- `reports/analysis.py`: carga exclusivamente datos procesados cuya auditoría tenga
  una huella verificable y genera estadísticas descriptivas.
- `reports/visualization.py`: crea gráficos desde el dataset procesado validado.
- `reports/figures/`: almacena las visualizaciones generadas.
- `reports/output/profiling/`: contiene los resultados del perfilamiento.
- `reports/output/analysis/`: contiene los resúmenes JSON y Markdown del análisis.

### Configuración, ejecución y documentación

- `config/__init__.py`: expone el paquete de configuración.
- `config/settings.py`: centraliza rutas relativas al proyecto, versión del pipeline
  y configuración de logging.
- `main.py`: punto de entrada con las etapas `profile`, `transform`, `report` y
  `all`; publica el Parquet de forma atómica y genera la auditoría.
- `notebooks/01_exploration.ipynb`: notebook inicial de exploración basado en los
  productos de perfilamiento.
- `docs/architecture.md`: describe el flujo y las responsabilidades de los módulos.
- `docs/data_dictionary.md`: documenta las columnas observadas y sus tipos.
- `docs/transformation_rules.md`: documenta las reglas implementadas y sus límites.
- `docs/decisions.md`: registra decisiones técnicas y de calidad del proyecto.
- `logs/`: contiene el registro de ejecución generado por el sistema de logging.

### Entorno, pruebas y automatización

- `.env.example`: define variables opcionales de entorno, como el nivel de logging.
- `.gitignore`: excluye archivos locales, cachés, entornos virtuales y productos
  generados que no deben versionarse.
- `pyproject.toml`: centraliza dependencias, metadatos, Pytest y Ruff.
- `.github/workflows/ci.yml`: ejecuta pruebas y análisis de estilo en GitHub Actions.
- `tests/test_profiling.py`: prueba el perfilamiento sin mutar los datos.
- `tests/test_cleaning.py`: prueba correcciones de tipos y conservación de nulos.
- `tests/test_validation.py`: prueba rangos, columnas y bloqueos críticos.
- `tests/test_reports.py`: prueba que los reportes solo consuman datos auditados.
