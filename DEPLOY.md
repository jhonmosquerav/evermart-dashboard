# Deploy en Render · Guía paso a paso

Este repo ya tiene todo listo: `render.yaml` en raíz + `Procfile` + bundle de datos dentro del paquete. Solo faltan 3 pasos humanos.

---

## Paso 1 · Crear repositorio público en GitHub (2 min)

1. Abre <https://github.com/new>
2. **Repository name:** `evermart-dashboard`
3. **Visibility:** `Public` (imprescindible para Render free)
4. **NO** marques "Add README" ni "Add .gitignore" (ya los tenemos locales)
5. Click `Create repository`
6. Copia la URL que GitHub te muestra, algo como `https://github.com/jhonmosquerav/evermart-dashboard.git`

## Paso 2 · Push desde local (1 min)

Abre Git Bash o PowerShell en la carpeta `C:\dragon\tmp\evermart-deploy` y ejecuta:

```bash
git remote add origin https://github.com/jhonmosquerav/evermart-dashboard.git
git branch -M main
git push -u origin main
```

Si pide credenciales, usa tu usuario de GitHub y un Personal Access Token como contraseña (Settings → Developer settings → Personal access tokens → Generate new token classic, scope `repo`).

## Paso 3 · Conectar Render (5 min)

1. Abre <https://dashboard.render.com> · entra con tu Google (sin tarjeta de crédito para plan free)
2. Click `New → Blueprint`
3. `Connect account` → autoriza Render para ver tus repos de GitHub
4. Selecciona `jhonmosquerav/evermart-dashboard` → `Connect`
5. Render detectará `render.yaml` y te mostrará:
   - Service name: `evermart-dashboard`
   - Runtime: `Python`
   - Plan: `Free`
   - Build: `pip install uv && uv sync --frozen`
   - Start: `uv run gunicorn --bind 0.0.0.0:$PORT --workers 2 evermart_dashboard.app:server`
6. Click `Apply` → Render construye y despliega (tarda 3-5 min)
7. Cuando termine, la URL aparece arriba: `https://evermart-dashboard.onrender.com`

## Paso 4 · Copiar la URL al proyecto

Edita `ENLACES.md` (sección "App interactiva") y pega la URL que Render te dio.

---

## Qué esperar del plan free

| Aspecto | Comportamiento |
|---------|----------------|
| Primera carga | ~45-55s de cold start (el servicio estaba dormido) |
| Cargas siguientes | ~1s mientras esté despierta |
| Dormido tras inactividad | 15 min |
| Ancho de banda | 100 GB/mes (más que suficiente) |

**Tip para el día del video:** carga la URL 1 minuto antes de grabar para que no te pille en cold start frente al jurado.

## Troubleshooting

**"Build failed: uv not found"** → `buildCommand` ya incluye `pip install uv`. Si falla, verifica que `PYTHON_VERSION` en env vars sea `3.12.7`.

**"Service returned 502"** → revisa logs del servicio en Render Dashboard. Lo más común es import error por columna faltante en el parquet (ya mitigado por el bundle interno del paquete).

**"FileNotFoundError: dashboard_master.parquet"** → el bundle dentro de `app/src/evermart_dashboard/data_bundle/` debería resolverlo via `config.resolve_data_path()`. Si aparece, confirma que el `.gitignore` del repo NO esté excluyendo los `.parquet` del bundle.

**Necesitas cambiar el subdominio** → en Render Dashboard → Service → Settings → Custom Domain.
