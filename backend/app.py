"""
API del dashboard de BI.

Expone endpoints para:
- Obtener métricas y series temporales (datos de ejemplo o CSV subido)
- Obtener anomalías detectadas
- Generar insights de negocio con IA

Para ejecutar en local:
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=tu_clave
    python app.py
"""

from flask import Flask, jsonify, request
from flask_cors import CORS

from data_loader import generate_sample_data, compute_metrics, load_from_csv
from anomaly_detector import detect_all_key_metrics
from insights_generator import generate_insights

app = Flask(__name__)
CORS(app)

_cached_df = None


def get_data():
    """Carga los datos (simulados por defecto) y cachea el resultado."""
    global _cached_df
    if _cached_df is None:
        _cached_df = compute_metrics(generate_sample_data())
    return _cached_df


@app.route("/api/metrics", methods=["GET"])
def metrics():
    df = get_data()
    summary = {
        "revenue": round(df["revenue"].sum(), 2),
        "roas": round(df["roas"].mean(), 2),
        "aov": round(df["aov"].mean(), 2),
        "cvr": round(df["cvr"].mean() * 100, 2),
        "cac": round(df["cac"].mean(), 2),
    }
    series = {
        "dates": df["date"].dt.strftime("%Y-%m-%d").tolist(),
        "revenue": df["revenue"].tolist(),
        "cac": df["cac"].tolist(),
        "cvr": df["cvr"].tolist(),
    }
    return jsonify({"summary": summary, "series": series})


@app.route("/api/anomalies", methods=["GET"])
def anomalies():
    df = get_data()
    result = detect_all_key_metrics(df)
    return jsonify(result)


@app.route("/api/insights", methods=["GET"])
def insights():
    df = get_data()
    summary = {
        "revenue": round(df["revenue"].sum(), 2),
        "roas": round(df["roas"].mean(), 2),
        "aov": round(df["aov"].mean(), 2),
        "cvr": round(df["cvr"].mean() * 100, 2),
        "cac": round(df["cac"].mean(), 2),
    }
    anomaly_data = detect_all_key_metrics(df)
    generated = generate_insights(summary, anomaly_data)
    return jsonify({"insights": generated})


@app.route("/api/upload", methods=["POST"])
def upload():
    """Permite subir un CSV real (ej. exportado de Shopify) en vez de usar datos simulados."""
    global _cached_df
    if "file" not in request.files:
        return jsonify({"error": "No se envió ningún archivo"}), 400

    file = request.files["file"]
    tmp_path = "/tmp/uploaded_data.csv"
    file.save(tmp_path)

    try:
        df = load_from_csv(tmp_path)
        _cached_df = compute_metrics(df)
        return jsonify({"status": "ok", "rows": len(_cached_df)})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
