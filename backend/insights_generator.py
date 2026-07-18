"""
Generador de insights de negocio usando la API de Anthropic (Claude).

Toma las métricas calculadas y las anomalías detectadas, y genera un
análisis en lenguaje natural orientado a acción. Este es el componente
que conecta la parte de ingeniería (datos + estadística) con la parte
de negocio (qué debería hacer el dueño de la tienda al respecto).
"""

import os
import json
import anthropic


def build_prompt(metrics_summary: dict, anomalies: dict) -> str:
    """Construye el prompt con contexto de negocio para el modelo."""
    anomaly_lines = []
    for metric, findings in anomalies.items():
        for f in findings:
            anomaly_lines.append(
                f"- {f['date']}: {metric} = {f['value']} "
                f"({f['direction']} de lo esperado {f['expected']}, z-score {f['z_score']})"
            )
    anomaly_text = "\n".join(anomaly_lines) if anomaly_lines else "No se detectaron anomalías estadísticas significativas."

    prompt = f"""Eres un analista de e-commerce experimentado. Analiza estos datos de una tienda online y genera insights accionables.

MÉTRICAS ACTUALES (promedio del período):
- Ingresos: {metrics_summary.get('revenue', 'N/A')} EUR
- ROAS: {metrics_summary.get('roas', 'N/A')}x
- AOV (ticket medio): {metrics_summary.get('aov', 'N/A')} EUR
- CVR (tasa de conversión): {metrics_summary.get('cvr', 'N/A')}%
- CAC (coste adquisición cliente): {metrics_summary.get('cac', 'N/A')} EUR

ANOMALÍAS DETECTADAS AUTOMÁTICAMENTE:
{anomaly_text}

Genera exactamente 3 insights en español, en formato JSON, con esta estructura:
{{"insights": [{{"titulo": "...", "explicacion": "...", "accion_recomendada": "..."}}]}}

Cada insight debe ser específico, basado en los datos reales de arriba, y accionable. Si hay anomalías, al menos un insight debe abordarlas directamente. Responde ÚNICAMENTE con el JSON, sin texto adicional ni markdown."""
    return prompt


def generate_insights(metrics_summary: dict, anomalies: dict) -> list[dict]:
    """
    Llama a la API de Claude para generar insights de negocio.

    Requiere la variable de entorno ANTHROPIC_API_KEY configurada.
    """
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    prompt = build_prompt(metrics_summary, anomalies)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )

    text = "".join(block.text for block in response.content if block.type == "text")

    try:
        parsed = json.loads(text)
        return parsed.get("insights", [])
    except json.JSONDecodeError:
        return [{
            "titulo": "Error al procesar la respuesta",
            "explicacion": "El modelo no devolvió un JSON válido.",
            "accion_recomendada": "Revisar el prompt o reintentar.",
        }]


if __name__ == "__main__":
    # Ejemplo de uso con datos de prueba
    sample_metrics = {
        "revenue": 4320, "roas": 2.4, "aov": 36, "cvr": 1.8, "cac": 11,
    }
    sample_anomalies = {
        "cvr": [{"date": "2026-06-10", "value": 0.010, "expected": 0.022, "z_score": -2.8, "direction": "por debajo"}]
    }

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Nota: configura ANTHROPIC_API_KEY para probar esto en local.")
    else:
        insights = generate_insights(sample_metrics, sample_anomalies)
        print(json.dumps(insights, indent=2, ensure_ascii=False))
