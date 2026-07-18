"""
Módulo de carga de datos para el dashboard de BI.

Soporta dos modos:
1. Datos simulados (para demo/portfolio sin datos reales)
2. Carga desde CSV real (exportado de Shopify u otra plataforma)

Formato esperado del CSV (una fila por día):
    date, revenue, orders, sessions, ad_spend
"""

import pandas as pd
import numpy as np
from pathlib import Path


REQUIRED_COLUMNS = ["date", "revenue", "orders", "sessions", "ad_spend"]


def load_from_csv(filepath: str) -> pd.DataFrame:
    """Carga datos reales desde un CSV exportado (ej. Shopify Analytics)."""
    df = pd.read_csv(filepath, parse_dates=["date"])

    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(
            f"Faltan columnas obligatorias en el CSV: {missing}. "
            f"Columnas esperadas: {REQUIRED_COLUMNS}"
        )

    df = df.sort_values("date").reset_index(drop=True)
    return df


def generate_sample_data(days: int = 60, seed: int = 42) -> pd.DataFrame:
    """
    Genera datos simulados de una tienda e-commerce para demo/desarrollo.

    Incluye una caída de conversión deliberada en un rango de días,
    para poder probar la detección de anomalías.
    """
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days)

    base_sessions = rng.normal(loc=450, scale=60, size=days).clip(min=100)
    base_cvr = rng.normal(loc=0.022, scale=0.004, size=days).clip(min=0.005)

    # Simular una caída real de conversión en un tramo de días (para anomalías)
    anomaly_start = int(days * 0.55)
    anomaly_end = anomaly_start + 6
    base_cvr[anomaly_start:anomaly_end] *= 0.45

    orders = (base_sessions * base_cvr).round().astype(int)
    aov = rng.normal(loc=36, scale=5, size=days).clip(min=15)
    revenue = (orders * aov).round(2)

    ad_spend = rng.normal(loc=180, scale=25, size=days).clip(min=50)
    # Durante la anomalía, el gasto en ads no baja (por eso duele el CAC)
    ad_spend[anomaly_start:anomaly_end] *= 1.15

    df = pd.DataFrame({
        "date": dates,
        "revenue": revenue,
        "orders": orders,
        "sessions": base_sessions.round().astype(int),
        "ad_spend": ad_spend.round(2),
    })
    return df


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula las métricas derivadas clave: CVR, AOV, CAC, ROAS."""
    out = df.copy()
    out["cvr"] = (out["orders"] / out["sessions"]).round(4)
    out["aov"] = (out["revenue"] / out["orders"].replace(0, np.nan)).round(2)
    out["cac"] = (out["ad_spend"] / out["orders"].replace(0, np.nan)).round(2)
    out["roas"] = (out["revenue"] / out["ad_spend"]).round(2)
    return out


if __name__ == "__main__":
    df = generate_sample_data()
    df = compute_metrics(df)
    Path("../data").mkdir(exist_ok=True)
    df.to_csv("../data/sample_ecommerce_data.csv", index=False)
    print(f"Generados {len(df)} días de datos de ejemplo en ../data/sample_ecommerce_data.csv")
    print(df.tail())
