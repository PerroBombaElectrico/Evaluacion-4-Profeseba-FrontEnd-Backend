# Evaluación 3 - API REST de inventario y control de ventas

## Descripción del sistema

Aplicación web desarrollada con Django para gestionar productos y ventas de una pequeña tienda. El sistema incluye:

- CRUD de productos.
- Registro de ventas con varios productos.
- Cálculo automático de subtotales y totales.
- Control de stock con validación de disponibilidad.
- Reporte de ventas por rango de fechas.
- Administración con Django Admin.
- Configuración para entornos de desarrollo y producción.
- API REST con Django REST Framework, ViewSets y Routers.
- Autenticación JWT y cliente web consumidor.

## Tecnologías utilizadas

- Python 3.12+
- Django 5.x
- PostgreSQL (producción)
- SQLite (desarrollo local)
- HTML + CSS + Django templates
- WhiteNoise para archivos estáticos
- PostgreSQL driver: `psycopg`
- Variables de entorno con `python-dotenv`
- Configuración regional de Chile: español de Chile, zona horaria de Santiago y pesos chilenos (CLP)
- Django REST Framework y Simple JWT.
- django-cors-headers.

## Instalación local

1. Clona el repositorio.
2. Crea un entorno virtual:

```bash
python -m venv .venv
```

3. Activa el entorno virtual:

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

4. Instala las dependencias:

```bash
pip install -r requirements.txt
```

5. Crea un archivo `.env` a partir de `.env.example`:

```bash
copy .env.example .env
```

O en Linux/macOS:

```bash
cp .env.example .env
```

6. Ajusta variables de entorno si es necesario.

## Configuración de variables de entorno

El proyecto usa variables en `.env`:

```env
SECRET_KEY=tu-clave-secreta
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
CORS_ALLOWED_ORIGINS=http://localhost:5500,http://127.0.0.1:5500,http://localhost:8000,http://127.0.0.1:8000
GEMINI_API_KEY=tu-clave-de-gemini
```

Para producción con PostgreSQL, usa una línea como esta:

```env
DATABASE_URL=postgresql://usuario:password@host:5432/nombre_bd
DEBUG=False
ALLOWED_HOSTS=miapp.onrender.com
CSRF_TRUSTED_ORIGINS=https://miapp.onrender.com
CORS_ALLOWED_ORIGINS=https://mi-frontend.vercel.app,https://mi-cliente.com,https://miapp.onrender.com
GEMINI_API_KEY=tu-clave-de-gemini
```

## Migraciones

```bash
python manage.py migrate
```

## Cargar inventario de muestra

Ejecuta el comando desde la raíz del proyecto para agregar 30 productos variados de tecnología, oficina, papelería, redes y equipamiento:

```bash
python manage.py seed_inventario
```

El comando omite los productos que ya existan con el mismo nombre y no modifica sus datos. Incluye varios productos con stock crítico para probar las alertas de reposición.

La API también ejecuta esta carga idempotente automáticamente al consultar `GET /api/productos/` cuando hay menos de 25 productos. No requiere acceso a archivos `.env` del entorno local. El cliente ofrece filtros por categoría que se combinan con búsqueda y stock para actualizar la tabla, indicadores y gráficos.

## Crear superusuario

```bash
python manage.py createsuperuser
```

## Ejecutar el servidor

```bash
python manage.py runserver
```

La API estará disponible en:

```text
http://127.0.0.1:8000/api/
```

Para servir el cliente estático de forma local (puerto permitido por CORS):

```bash
python -m http.server 5500 --directory frontend
```

Abre `http://localhost:5500`; cambia `API_BASE_URL` en `frontend/config.js` a `http://127.0.0.1:8000` para desarrollo local.

## API REST y autenticación JWT

La API expone los modelos de inventario mediante rutas RESTful protegidas:

| Recurso | Endpoint |
|---|---|
| Productos | `/api/productos/` |
| Ventas | `/api/ventas/` |
| Detalles de venta | `/api/detalles-venta/` |

El backend expone una respuesta de estado en `GET /` y el icono en `GET /favicon.ico`.

Los tokens se obtienen y renuevan mediante:

- `POST /api/token/`
- `POST /api/token/refresh/`
- `GET /api/me/` (requiere JWT; devuelve los indicadores `is_staff` e `is_superuser`)
- `POST /api/analisis-inventario/` (requiere JWT y la variable `GEMINI_API_KEY`)
- `POST /api/chat-inventario/` (requiere JWT; recibe `mensaje` y el `historial` opcional para consultar el inventario con Gemini)

Los endpoints de datos requieren el encabezado:

```http
Authorization: Bearer <access_token>
```

El panel de Django está disponible en `/admin/` y permite crear y gestionar usuarios con una cuenta autorizada de staff o superusuario. El frontend muestra el enlace **Panel Admin** solo después de comprobar esos permisos mediante `GET /api/me/`; el panel solicita inicio de sesión Django por separado.

La variable `CORS_ALLOWED_ORIGINS` debe incluir los orígenes exactos desde los que se servirá el cliente web, tanto en desarrollo como en producción. No se habilitan orígenes arbitrarios con `*`.

## Cliente estático desacoplado y despliegue en Vercel

El cliente independiente está en `frontend/` y consume la API exclusivamente por HTTP/JSON. Ajusta `API_BASE_URL` en `frontend/config.js` para apuntar al dominio de la API. Despliega el proyecto frontend en Vercel con `frontend` como **Root Directory** y sin build command ni output directory; para GitHub Pages, publica el contenido de esa carpeta.

En el proyecto Vercel del backend, conserva el Root Directory en la raíz del repositorio y configura `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `DATABASE_URL`, `GEMINI_API_KEY` y `CORS_ALLOWED_ORIGINS`. En esta última variable agrega el origen exacto del frontend desplegado (sin rutas), además de `http://localhost:5500,http://127.0.0.1:5500` si pruebas el cliente localmente. El frontend no necesita variables secretas: solo edita `API_BASE_URL` en `frontend/config.js`.

Con `DEBUG=False`, el backend publica la API, `/admin/` y una respuesta informativa en `/`; las rutas de interfaz Django existentes se conservan solo para desarrollo local.

El cliente usa `sessionStorage` para los tokens, que se eliminan al cerrar sesión o al invalidarse la autenticación. Al ser una aplicación estática, los tokens no pueden guardarse en cookies `HttpOnly`; sirve siempre el frontend por HTTPS y evita incluir secretos del backend en los archivos estáticos.

## Pruebas de la API con cURL

### Consultar sin token

Esta solicitud debe responder con `401 Unauthorized`:

```bash
curl -i http://127.0.0.1:8000/api/productos/
```

### Obtener un token JWT

Reemplaza `admin` y `tu-contraseña` por las credenciales de un usuario de Django:

```bash
curl -X POST http://127.0.0.1:8000/api/token/ ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"admin\",\"password\":\"tu-contraseña\"}"
```

En Linux/macOS, usa `\` al final de cada línea:

```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"tu-contraseña"}'
```

La respuesta contiene `access` y `refresh`. Usa el valor de `access` para consultar los datos:

```bash
curl -i http://127.0.0.1:8000/api/productos/ ^
  -H "Authorization: Bearer <access_token>"
```

En Linux/macOS:

```bash
curl -i http://127.0.0.1:8000/api/productos/ \
  -H "Authorization: Bearer <access_token>"
```

### Renovar el token

```bash
curl -X POST http://127.0.0.1:8000/api/token/refresh/ ^
  -H "Content-Type: application/json" ^
  -d "{\"refresh\":\"<refresh_token>\"}"
```

El cliente independiente de `frontend/` gestiona el login y la renovación JWT, además del CRUD de productos, el análisis de inventario y el chat con el asistente de inventario en `chat.html`.

## Pruebas

```bash
python manage.py test
```

## Publicación en GitHub

```bash
git init
git add .
git commit -m "Entrega ES02"
git branch -M main
git remote add origin <URL_DEL_REPOSITORIO>
git push -u origin main
```

## PostgreSQL en producción

Se recomienda usar PostgreSQL en producción para la parte de entrega final. Ejemplo de conexión:

```env
DATABASE_URL=postgresql://usuario:password@host:5432/nombre_bd
```

## Despliegue en la nube

### Importante sobre Vercel

Vercel no es una opción recomendada para un proyecto Django tradicional con servidor WSGI y PostgreSQL, salvo que se configure con un servicio externo o una estructura específica. Tiene limitaciones para apps Django clásicas que requieren:

- servidor WSGI o ASGI de Django,
- migraciones y manejo de estáticos,
- configuración de `collectstatic`,
- un runtime de app server que no siempre encaja con proyectos Django tradicionales.

Por eso, para esta entrega la recomendación es usar un servicio compatible, por ejemplo:

- Render
- Railway
- Fly.io
- PythonAnywhere

La configuración recomendada es:

1. Subir el proyecto a GitHub.
2. Conectar el repositorio a Render/Railway.
3. Añadir la base PostgreSQL.
4. Configurar variables de entorno.
5. Ejecutar migraciones y `collectstatic`.
6. Habilitar HTTPS.

## Lista de comprobación Evaluación 3

- [x] Proyecto reutilizado y estructura organizada.
- [x] Modelo `Producto` con validaciones.
- [x] Modelo `Venta` con total calculado.
- [x] Modelo `DetalleVenta` con relación y subtotal.
- [x] CRUD completo de productos.
- [x] Registro de ventas con multiplicidad de productos.
- [x] Validación de stock y consistencia.
- [x] Cálculo de total y subtotales en servidor.
- [x] Paginación y búsqueda.
- [x] Reporte por rango de fechas.
- [x] Django Admin personalizado.
- [x] Variables de entorno y `.env.example`.
- [x] Configuración de despliegue y WhiteNoise.
- [x] Pruebas automatizadas.
- [x] README en español.
- [x] API REST con serializers, ViewSets y Router.
- [x] Autenticación JWT con permisos `IsAuthenticated`.
- [x] CORS configurado para desarrollo y producción.
- [x] Cliente web con `fetch`, Bearer token, tarjetas y Skeleton Loader.
- [x] Ejemplos cURL con y sin token.

## Guion breve de presentación

"Este proyecto es una aplicación de control de ventas para una pequeña tienda. Permite gestionar productos, registrar ventas con varios artículos, validar stock y consultar reportes por fecha. La solución está desarrollada con Django, usa SQLite en desarrollo y PostgreSQL en producción, y conserva buenas prácticas como validaciones del lado del servidor, transacciones y control de stock. Además, tiene administración personalizada con Django Admin y está preparada para desplegarse en un servicio compatible como Render o Railway."

## Nota final

La lógica principal está enfocada en un flujo realista y seguro de ventas, evitando confiar en valores enviados desde el navegador y calculando los totales en el servidor.

## Declaración de Uso de Inteligencia Artificial

En el desarrollo de este proyecto se utilizaron herramientas de inteligencia artificial generativa como apoyo técnico, manteniendo la supervisión y validación humana en cada etapa:

* **Herramientas utilizadas:**
  * **GitHub Copilot (modo Agent):** Apoyo en la refactorización de lógica frontend (`app.js`, `styles.css`), implementación de la barra de filtros por categoría sincronizada con Chart.js, generación del catálogo semilla multicategoría (`seed_inventario.py`) y actualización de pruebas unitarias.
  * **Google Gemini (conversacional y API `gemini-3.5-flash-lite`):** Apoyo en el diseño de arquitectura REST, depuración de estados HTTP, estructuración de documentación técnica y motor conversacional integrado en el endpoint `/api/chat-inventario/`.
* **Proceso de validación y control:**
  * Todo código sugerido fue inspeccionado manualmente antes de integrarse al repositorio, asegurando el aislamiento de secretos en variables de entorno (`.env`) y la compatibilidad con el esquema de PostgreSQL en Supabase.
  * Se ejecutaron pruebas unitarias en Django, verificación de endpoints mediante `curl` (`200 OK`, `400 Bad Request`, `401 Unauthorized`) y pruebas funcionales de interfaz directamente sobre el despliegue en Vercel.