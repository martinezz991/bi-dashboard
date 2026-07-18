"""
Detección de anomalías en métricas de negocio.

Usa un método estadístico simple y explicable (z-score sobre media móvil)
en lugar de un modelo de caja negra. Para un proyecto de portfolio, esto es
una decisión deliberada: es más fácil de explicar en una entrevista, y en
BI la explicabilidad suele valer más que la sofisticación del modelo.
"""

import pandas as pd
import numpy as np


def detect_anomalies(
    df: pd.DataFrame,
    column: str,
    window: int = 7,
    z_threshold: float = 2.0,
) -> pd.DataFrame:
    """
    Marca como anómalos los puntos cuya desviación respecto a la media
    móvil supera z_threshold desviaciones estándar.

    Args:
        df: DataFrame con columna 'date' y la métrica a analizar.
        column: nombre de la columna a analizar (ej. 'cvr', 'cac', 'revenue').
        window: tamaño de la ventana móvil en días.
        z_threshold: umbral de z-score para considerar un punto anómalo.

    Returns:
        DataFrame con columnas añadidas: rolling_mean, rolling_std, z_score, is_anomaly
    """
    out = df.copy()
    rolling = out[column].rolling(window=window, min_periods=3)
    out["rolling_mean"] = rolling.mean()
    out["rolling_std"] = rolling.std().replace(0, np.nan)

    out["z_score"] = (out[column] - out["rolling_mean"]) / out["rolling_std"]
    out["is_anomaly"] = out["z_score"].abs() > z_threshold

    return out


def summarize_anomalies(df: pd.DataFrame, column: str) -> list[dict]:
    """
    Devuelve un resumen legible de las anomalías detectadas, listo para
    pasarle al generador de insights o mostrar en el dashboard.
    """
    anomalies = df[df["is_anomaly"] == True]  # noqa: E712
    summary = []
    for _, row in anomalies.iterrows():
        direction = "por encima" if row["z_score"] > 0 else "por debajo"
        summary.append({
            "date": row["date"].strftime("%Y-%m-%d") if hasattr(row["date"], "strftime") else str(row["date"]),
            "metric": column,
            "value": round(row[column], 4),
            "expected": round(row["rolling_mean"], 4),
            "z_score": round(row["z_score"], 2),
            "direction": direction,
        })
    return summary


def detect_all_key_metrics(df_with_metrics: pd.DataFrame) -> dict:
    """
    Ejecuta la detección sobre las métricas clave del negocio y devuelve
    un resumen consolidado, útil para pasar directamente al panel de
    insights de IA o a un endpoint de API.
    """
    metrics_to_check = ["cvr", "cac", "revenue", "roas"]
    results = {}
    for metric in metrics_to_check:
        if metric not in df_with_metrics.columns:
            continue
        analyzed = detect_anomalies(df_with_metrics, metric)
        results[metric] = summarize_anomalies(analyzed, metric)
    return results


if __name__ == "__main__":
    from data_loader import generate_sample_data, compute_metrics

    df = compute_metrics(generate_sample_data())
    anomalies = detect_all_key_metrics(df)

    for metric, findings in anomalies.items():
        print(f"\n--- Anomalías en {metric} ---")
        if not findings:
            print("Ninguna detectada.")
        for f in findings:
            print(f"  {f['date']}: {f['value']} ({f['direction']} de lo esperado {f['expected']}, z={f['z_score']})")
