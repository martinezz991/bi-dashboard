# Guía de despliegue

Objetivo: tener un link en vivo del dashboard, no solo código en el repositorio. Backend y frontend se despliegan por separado, ambos gratis.

## 1. Subir el proyecto a GitHub

```bash
cd bi-dashboard
git init
git add .
git commit -m "Initial commit: dashboard BI con detección de anomalías e insights por IA"
```

Crea un repositorio nuevo en GitHub (botón "New repository"), y luego:

```bash
git remote add origin https://github.com/TU_USUARIO/bi-dashboard.git
git branch -M main
git push -u origin main
```

## 2. Desplegar el backend (Render, gratis)

1. Crea una cuenta en [render.com](https://render.com) (puedes entrar con tu GitHub)
2. "New" → "Web Service" → conecta tu repositorio `bi-dashboard`
3. Render detectará el archivo `render.yaml` automáticamente y preconfigurará todo (root dir `backend`, build command, start command)
4. En la sección de variables de entorno, añade `ANTHROPIC_API_KEY` con tu clave (la consigues en [console.anthropic.com](https://console.anthropic.com))
5. Despliega. Al terminar, Render te da una URL pública tipo `https://bi-dashboard-api.onrender.com`

Nota: en el plan gratuito, el servicio se "duerme" tras 15 minutos sin uso y tarda unos segundos en despertar en la siguiente petición. Es normal y esperable para un proyecto de portfolio.

## 3. Conectar el frontend a la API desplegada

Edita `frontend/index.html` y cambia esta línea:

```js
const API_BASE = "http://localhost:5000/api";
```

por la URL real que te dio Render:

```js
const API_BASE = "https://bi-dashboard-api.onrender.com/api";
```

Haz commit y push de este cambio.

## 4. Desplegar el frontend (GitHub Pages, gratis)

1. En tu repositorio de GitHub, ve a Settings → Pages
2. En "Source", selecciona la rama `main` y la carpeta `/frontend`
3. Guarda. GitHub te dará una URL tipo `https://tu_usuario.github.io/bi-dashboard/`

## 5. Verificación final

Abre la URL de GitHub Pages y comprueba que:
- Las métricas cargan (confirma que el frontend habla con el backend)
- El botón "Regenerar" insights funciona (confirma que la API key de Anthropic está bien configurada en Render)

Si algo falla, revisa la pestaña "Logs" de tu servicio en Render — ahí verás el error exacto.

## Qué añadir al README una vez desplegado

Al principio del `README.md`, añade una línea con el link en vivo:

```markdown
🔗 **Demo en vivo**: https://tu_usuario.github.io/bi-dashboard/
```

Esto es lo primero que va a ver un reclutador que abra el repositorio — vale más que cualquier explicación del código.
