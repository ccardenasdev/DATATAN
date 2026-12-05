"""Visualizations sourced exclusively from validated processed data."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config.settings import AUDIT_PATH, FIGURES_DIR, PROCESSED_DATA_PATH
from reports.analysis import load_validated_data


def generate_visualizations(
    data_path: Path = PROCESSED_DATA_PATH,
    audit_path: Path = AUDIT_PATH,
    output_dir: Path = FIGURES_DIR,
) -> list[Path]:
    """Create global-score distribution and mean-by-school-nature figures."""
    frame = load_validated_data(data_path, audit_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []

    histogram = output_dir / "punt_global_distribution.png"
    fig, axis = plt.subplots(figsize=(9, 5))
    frame["punt_global"].dropna().plot.hist(bins=30, ax=axis, color="#31688e")
    axis.set(title="Distribución del puntaje global", xlabel="Puntaje global", ylabel="Registros")
    fig.tight_layout()
    fig.savefig(histogram, dpi=150)
    plt.close(fig)
    outputs.append(histogram)

    if "cole_naturaleza" in frame.columns:
        grouped = frame.groupby("cole_naturaleza")["punt_global"].mean().sort_values()
        chart = output_dir / "punt_global_by_school_nature.png"
        fig, axis = plt.subplots(figsize=(9, 5))
        grouped.plot.barh(ax=axis, color="#35b779")
        axis.set(
            title="Puntaje global promedio por naturaleza del colegio", xlabel="Puntaje promedio"
        )
        fig.tight_layout()
        fig.savefig(chart, dpi=150)
        plt.close(fig)
        outputs.append(chart)
    return outputs
