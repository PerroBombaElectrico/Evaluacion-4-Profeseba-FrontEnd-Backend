# Evaluación Sumativa 4 (ES04) — Inventario y ventas

Aplicación Django para administrar productos y ventas, exponer una API REST protegida con JWT y consultar el inventario desde un cliente web. ES04 agrega gráficos calculados desde la API y dos operaciones de IA contextual: análisis de inventario y chatbot.

## Funcionalidades

- CRUD de `Producto`, `Venta` y `DetalleVenta`, con serializers y rutas REST.
- Inicio de sesión JWT y operaciones de API protegidas por `IsAuthenticated`.
- Validaciones de precio, unidades y stock; cálculo de subtotales y total de venta en el backend.
- Cliente de gráficos en `templates/inventario/cliente.html`, servido por Django en `/cliente/` cuando `DEBUG=True`. Chart.js dibuja stock por producto (barra) y valor de inventario (`precio × stock`, dona). Los datos llegan de `GET /api/productos/`; los filtros actualizan ambos gráficos y destacan el stock crítico menor que 10.
- `POST /api/analisis-inventario/` calcula métricas desde los productos persistidos y solicita a Gemini alertas de stock, productos de mayor valor y recomendaciones.
- `POST /api/chat-inventario/` envía a Gemini el mensaje, historial validado y contexto del inventario actual. El endpoint de chat existe en la API; el cliente HTML actual incluye gráficos y análisis, no una interfaz de chat.
- Catálogo de demostración idempotente: 30 productos en cinco categorías. `GET /api/productos/` agrega los datos de muestra si el inventario tiene menos de 25 productos, por lo que la base de demostración no debe confundirse con datos de una tienda real.
- Django Admin, vistas HTML tradicionales para el flujo de inventario/ventas, filtros y reporte de ventas.

### Integración de Gemini y seguridad

El backend realiza las solicitudes REST a Google Gemini con `requests`. La credencial `GEMINI_API_KEY` se lee en el servidor y se envía en el encabezado `x-goog-api-key`; no se incluye en el HTML ni en el navegador. Las rutas de IA requieren JWT. El backend usa tiempos de espera y redacta credenciales conocidas al registrar o devolver errores del proveedor.

El código configura el modelo `gemini-3.5-flash-lite` en `inventario/api_views.py`. Aunque Gemini 2.5 Flash fue el modelo solicitado originalmente, Google lo marcó como obsoleto y enruta sus solicitudes al modelo de reemplazo Gemini 3.5 Flash-Lite; el proyecto usa ese identificador directamente. Consulta la [documentación oficial de Gemini 2.5 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash).

Para análisis, el backend elimina cercos Markdown del tipo ```` ```json ```` y valida el resultado con `json.loads`, además de comprobar que existan `resumen` (texto) y las listas `alertas_stock`, `productos_mayor_valor` y `recomendaciones`. El chatbot devuelve texto en `respuesta`; no se interpreta como JSON.

## Arquitectura

```mermaid
flowchart LR
    Browser["Cliente web<br/>/cliente/ · Chart.js"]
    Django["Backend Django + DRF<br/>JWT · serializers · lógica"]
    DB[("Supabase<br/>PostgreSQL")]
    Gemini["Google Gemini API<br/>gemini-3.5-flash-lite"]

    Browser -->|"HTTPS + Bearer JWT<br/>JSON; campos expuestos por la API"| Django
    Django -->|"DATABASE_URL por entorno<br/>conexión PostgreSQL"| DB
    Django -->|"HTTPS · x-goog-api-key<br/>clave solo en backend"| Gemini
    Gemini -->|"texto / JSON generado"| Django
    Django -->|"respuesta filtrada"| Browser
    Browser -. "Sin acceso a la clave Gemini<br/>ni conexión directa a PostgreSQL" .-> Gemini
```

El navegador no recibe `DATABASE_URL` ni `GEMINI_API_KEY`; JWT controla el acceso a la API, pero CORS no reemplaza autenticación ni autorización. **Advertencia de configuración actual:** `config/settings.py` tiene `CORS_ALLOW_ALL_ORIGINS = True`. Antes de una exposición pública, cámbialo a `False`, restringe `CORS_ALLOWED_ORIGINS` y revisa también `CORS_ALLOWED_ORIGIN_REGEXES`. `CSRF_TRUSTED_ORIGINS` se configura por separado para los flujos que usan CSRF.

## Tecnologías y estructura

- Python 3.12+, Django 5.2, Django REST Framework y Simple JWT.
- `inventario/`: modelos, serializers, ViewSets, endpoints de IA, vistas HTML, semilla y pruebas.
- `config/`: ajustes Django y rutas principales.
- `templates/inventario/`: cliente JS/Chart.js y plantillas HTML.
- `api/index.py` y `vercel.json`: punto de entrada Python y enrutamiento del despliegue Vercel.
- PostgreSQL en producción a través de `DATABASE_URL` (por ejemplo, Supabase); SQLite local si `DEBUG=True` o `DATABASE_URL` está vacía.
- WhiteNoise sirve estáticos de Django.

## Rutas activas

Todas las rutas `/api/` que usan datos requieren `Authorization: Bearer <access_token>`, salvo la obtención y renovación de tokens. Los ViewSets tienen permiso `IsAuthenticated`.

| Método | Ruta | Acceso / descripción |
|---|---|---|
| `GET` | `/` | Estado informativo del servicio. |
| `GET` | `/favicon.ico` | Icono SVG. |
| `GET` | `/admin/` | Administración Django; requiere cuenta autorizada. |
| `POST` | `/api/token/` | Obtiene pares JWT `access` y `refresh` con `username` y `password`. |
| `POST` | `/api/token/refresh/` | Obtiene un nuevo `access` con `refresh`. |
| `GET` | `/api/me/` | Devuelve `is_staff` e `is_superuser`. |
| `GET`, `POST` | `/api/productos/` | Lista/crea productos. El listado puede cargar la semilla si hay menos de 25. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/productos/<id>/` | Consulta, reemplaza, actualiza parcialmente o elimina un producto. |
| `GET`, `POST` | `/api/ventas/` | Lista/crea ventas por la API. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/ventas/<id>/` | Operaciones de detalle sobre una venta. |
| `GET`, `POST` | `/api/detalles-venta/` | Lista/crea detalles de venta. |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/detalles-venta/<id>/` | Operaciones de detalle sobre una línea de venta. |
| `POST` | `/api/analisis-inventario/` | Análisis de inventario con Gemini; requiere JWT, inventario no vacío y `GEMINI_API_KEY`. |
| `POST` | `/api/chat-inventario/` | Chat contextual con Gemini; requiere JWT y JSON con `mensaje`; admite `historial`. |
| `GET` | `/api/` | Índice del router DRF. |

Con `DEBUG=True` también se montan `/accounts/login/`, `/accounts/logout/` y las vistas HTML de inventario/ventas de `inventario/urls.py`: `/`, `/cliente/`, `/productos/`, `/productos/nuevo/`, `/productos/<id>/`, `/productos/<id>/editar/`, `/productos/<id>/eliminar/`, `/ventas/`, `/ventas/crear/`, `/ventas/<id>/`, `/ventas/<id>/editar/`, `/ventas/<id>/eliminar/` y `/reportes/ventas/`. Las vistas CRUD HTML requieren sesión y usuario `is_staff`. La app `llm/urls.py` no se incluye en `config/urls.py`, por lo tanto sus rutas no están activas.

## Variables de entorno

La plantilla [`.env.example`](.env.example) contiene nombres y valores de ejemplo únicamente; no agregues secretos ni credenciales reales al repositorio. Copia esa plantilla a `.env` y completa tus valores localmente. Variables leídas por `config/settings.py` y la integración Gemini:

| Variable | Propósito |
|---|---|
| `SECRET_KEY` | Clave de Django. Usa un valor aleatorio privado fuera de desarrollo. |
| `DEBUG` | `True` selecciona modo desarrollo/SQLite; en producción debe ser `False`. |
| `ALLOWED_HOSTS` | Hosts Django aceptados, separados por comas. |
| `DATABASE_URL` | URL PostgreSQL para producción; puede omitirse en desarrollo para usar `db.sqlite3`. No publiques usuario/contraseña. |
| `CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS/HTTP confiables para CSRF, separados por comas. |
| `CORS_ALLOWED_ORIGINS` | Orígenes del cliente; separados por comas. Con la configuración actual CORS igualmente permite todos los orígenes (ver advertencia de seguridad). |
| `GEMINI_API_KEY` | Clave privada de Google Gemini; solo se configura en backend/secret manager. |
| `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS` | Opciones adicionales de HTTPS/HSTS. |

Para Vercel agrega las variables en la configuración privada del proyecto, nunca en el HTML o en commits. Para usar PostgreSQL/Supabase, configura `DEBUG=False` y `DATABASE_URL` con la URL provista por Supabase. Revisa los límites y la política de pausa del plan que uses antes de depender de él en producción.

## Instalación y ejecución local

Requiere Python 3.12 o posterior.

```bash
python -m venv .venv
```

Activa el entorno: PowerShell `.\.venv\Scripts\Activate.ps1`; Linux/macOS `source .venv/bin/activate`.

```bash
pip install -r requirements.txt
```

Copia `.env.example` como `.env` (PowerShell: `Copy-Item .env.example .env`; Linux/macOS: `cp .env.example .env`), edítalo y asigna una `SECRET_KEY` local. Luego:

```bash
python manage.py migrate
python manage.py createsuperuser --username demo_evaluacion
python manage.py seed_inventario
python manage.py runserver
```

Abre `http://127.0.0.1:8000/cliente/` para el cliente de API y gráficos; `/` es el dashboard Django y `/admin/` el panel administrativo. La semilla crea 30 productos de muestra y es idempotente. El análisis y chat necesitan una clave Gemini válida; las pruebas automatizadas simulan las respuestas de Gemini y no necesitan consumir la API externa.

### Cuenta de demostración

`demo_evaluacion` es el nombre de usuario de demostración sugerido, no una cuenta ni contraseña incorporada al código. Créala en local con el comando anterior y define su contraseña de forma interactiva. No se publica una contraseña compartida ni se debe reutilizar una credencial personal en el video o en producción.

## Producción

- Frontend / cliente de evaluación indicado: <https://evaluacion-4-profeseba-front-end-ba.vercel.app>
- Backend Vercel usado actualmente por el cliente HTML: <https://evaluacion-4-profeseba-front-end-backend-7j62agmcc-wayando.vercel.app>
- El `vercel.json` del repositorio enruta las solicitudes al handler Python `api/index.py`. El cliente de gráficos se entrega desde la ruta Django `/cliente/`, no desde una carpeta `frontend/` separada.
- **Video demostrativo:** [Agregar enlace aquí](#).

Las URLs pueden cambiar según el despliegue activo; comprueba que las variables de CORS/CSRF y la URL de API coincidan con los dominios vigentes. Vercel Functions pueden tener cold starts y límites de duración; las llamadas a Gemini tienen timeout configurado en la vista (25 s para análisis y 8 s para chat), además del tiempo de ejecución de la plataforma.

## Pruebas

```bash
python manage.py test
```

Los ejemplos manuales verificables, sus requisitos y respuestas esperadas están en [`PRUEBAS_API.md`](PRUEBAS_API.md). La evaluación de valor, costos y limitaciones está en [`INFORME_VALOR.md`](INFORME_VALOR.md).

## Declaración de Uso de IA Generativa

Se utilizó inteligencia artificial generativa como apoyo durante el desarrollo, la depuración y la elaboración de esta documentación. El autor revisó y validó los resultados antes de incorporarlos, contrastándolos con el código, las pruebas y el comportamiento esperado del proyecto; la responsabilidad por la versión entregada corresponde al autor.
