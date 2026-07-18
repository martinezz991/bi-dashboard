# Dashboard de inteligencia de negocio con IA

Dashboard de BI para e-commerce que no solo muestra métricas, sino que **detecta anomalías automáticamente** y **genera análisis en lenguaje natural** usando IA — el tipo de herramienta que reduce el tiempo que un gestor de e-commerce pasa revisando números manualmente.

## El problema que resuelve

Un gestor de tienda online revisa cada semana métricas como ventas, CAC, ROAS o tasa de conversión, pero:
- Detectar una caída relevante entre el ruido normal de los datos es lento y propenso a error humano
- Traducir "qué está pasando" a "qué debo hacer al respecto" requiere experiencia analítica

Esta herramienta automatiza ambas cosas: detecta desviaciones estadísticamente significativas y genera recomendaciones accionables a partir de ellas.

## Cómo funciona

1. **Carga de datos** — datos simulados de ejemplo, o un CSV real exportado de Shopify/otra plataforma (`date, revenue, orders, sessions, ad_spend`)
2. **Cálculo de métricas** — ROAS, AOV, CVR y CAC derivados de los datos base
3. **Detección de anomalías** — z-score sobre media móvil de 7 días; marca puntos que se desvían más de 2 desviaciones estándar de lo esperado
4. **Generación de insights** — las métricas y anomalías se envían a la API de Claude, que genera 3 insights accionables en formato estructurado
5. **Dashboard** — frontend web que visualiza todo lo anterior

## Por qué estas decisiones técnicas

- **Z-score en vez de un modelo de ML complejo para anomalías**: en un contexto de negocio, un método explicable ("esto está 2.2 desviaciones por debajo de lo normal") vale más que un modelo de caja negra que nadie en el equipo puede auditar.
- **Separación de responsabilidades**: `data_loader`, `anomaly_detector` e `insights_generator` son módulos independientes, testeables por separado — no un notebook monolítico.
- **API REST (Flask) en vez de todo en el frontend**: permite que la lógica de negocio se reutilice desde otros clientes (una app móvil, un bot de Slack con alertas, etc.) sin duplicar código.

## Stack técnico

- **Backend**: Python, Flask, pandas, numpy
- **IA**: API de Anthropic (Claude) para generación de insights
- **Frontend**: HTML/JS vanilla + Chart.js (sin build tools, fácil de desplegar en cualquier sitio estático)

## Despliegue

Para desplegarlo con un link público (backend en Render + frontend en GitHub Pages), sigue [DEPLOY.md](./DEPLOY.md).

## Cómo ejecutarlo en local

```bash
# Backend
cd backend
pip install -r requirements.txt
export ANTHROPIC_API_KEY=tu_clave_aqui
python app.py
# La API queda disponible en http://localhost:5000

# Frontend
cd frontend
# Abrir index.html en el navegador, o servirlo con:
python -m http.server 8000
```

## Estructura del proyecto

```
bi-dashboard/
├── backend/
│   ├── app.py                  # API Flask (endpoints)
│   ├── data_loader.py          # Carga de datos (CSV real o simulados)
│   ├── anomaly_detector.py     # Detección estadística de anomalías
│   ├── insights_generator.py   # Generación de insights con IA
│   └── requirements.txt
├── frontend/
│   └── index.html              # Dashboard interactivo
└── data/
    └── sample_ecommerce_data.csv
```

## Posibles extensiones

- Autenticación y multi-tienda (varios usuarios, cada uno con sus propios datos)
- Alertas automáticas (email/Slack) cuando se detecta una anomalía, en vez de esperar a que el usuario abra el dashboard
- Conexión directa a la API de Shopify en vez de subida manual de CSV
- Histórico de insights generados, para trazar si las recomendaciones anteriores se aplicaron y qué impacto tuvieron

---

Proyecto desarrollado como parte de mi portfolio técnico, combinando ingeniería de datos, backend y aplicación práctica de IA generativa a un problema de negocio real.
