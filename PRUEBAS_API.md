# Pruebas verificables de la API

Estos ejemplos usan `curl` desde Bash y una instancia local en `http://127.0.0.1:8000`. Sustituye `demo_evaluacion` y `<contraseña_configurada>` por una cuenta local válida. No compartas tokens ni claves en capturas o historial público. En Windows PowerShell, usa `curl.exe` y cambia `\` por el acento grave `` ` `` para continuar líneas.

Prepara la instancia con migraciones y datos de muestra:

```bash
python manage.py migrate
python manage.py seed_inventario
python manage.py runserver
```

La semilla crea productos de demostración en la base de datos configurada; no son datos de ventas reales.

## 1. Obtener JWT

```bash
curl -i -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"demo_evaluacion","password":"<contraseña_configurada>"}'
```

Resultado esperado: `200 OK`, JSON con campos `access` y `refresh`. Conserva `access` de manera privada para los siguientes ejemplos.

```json
{"refresh":"<token>","access":"<token>"}
```

## 2. Productos y gráficos

Los gráficos no tienen una ruta independiente: el cliente `/cliente/` obtiene los productos por `/api/productos/` y calcula en el navegador el stock y el valor `precio × stock`.

### Caso exitoso — productos disponibles

```bash
curl -i http://127.0.0.1:8000/api/productos/ \
  -H "Authorization: Bearer <access_token>"
```

Esperado: `200 OK` y una lista JSON; cada producto contiene `id`, `nombre`, `descripcion`, `categoria`, `precio` y `stock` (además de fechas). Con semilla, se esperan al menos los productos que ya existían y los 30 de muestra, salvo que el inventario ya tenga 25 o más filas.

### Caso de error — JWT ausente

```bash
curl -i http://127.0.0.1:8000/api/productos/
```

Esperado: `401 Unauthorized`. El error es de autenticación; la ruta no entrega datos ni dibuja gráficos sin JWT.

## 3. Análisis de inventario con Gemini

Configura `GEMINI_API_KEY` en el entorno del backend antes de arrancar Django. El endpoint consulta el inventario existente y Google Gemini; una clave inválida, indisponibilidad del proveedor o cuota excedida puede hacer fallar la llamada.

### Caso exitoso

```bash
curl -i -X POST http://127.0.0.1:8000/api/analisis-inventario/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{}'
```

Esperado: `200 OK`. La respuesta contiene `metricas` (`cantidad_productos`, `unidades_en_stock`, `productos_con_stock_critico`, `valor_total_inventario`) y `analisis` (`resumen`, `alertas_stock`, `productos_mayor_valor`, `recomendaciones`). Los valores se calculan con la base consultada y el texto depende de la respuesta generada; no hay valores de éxito fijos.

### Caso de error — base de prueba sin productos

Usa una copia/entorno local aislado con una base nueva (sin `db.sqlite3` preexistente). Ejecuta `python manage.py migrate`, crea ahí una cuenta de prueba y arranca el servidor, pero **no** ejecutes `seed_inventario` ni llames antes a `GET /api/productos/`. Repite la solicitud de análisis: devuelve `400 Bad Request` con `error.code` igual a `inventory_empty`. No borres ni vacíes una base de datos existente o compartida para ejecutar este caso.

```json
{
  "error": {
    "code": "inventory_empty",
    "detail": "No hay productos para analizar."
  }
}
```

## 4. Chat contextual con Gemini

El formato aceptado para cada elemento de `historial` incluye un rol `usuario`/`user` o `asistente`/`assistant` y su texto. El historial puede omitirse.

### Caso exitoso

```bash
curl -i -X POST http://127.0.0.1:8000/api/chat-inventario/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"mensaje":"¿Qué productos tienen stock crítico?","historial":[]}'
```

Esperado: `200 OK` y `{ "respuesta": "<texto generado con el inventario actual>" }`.

### Caso de error — mensaje vacío

```bash
curl -i -X POST http://127.0.0.1:8000/api/chat-inventario/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"mensaje":"   "}'
```

Esperado: `400 Bad Request`, porque `mensaje` debe contener texto no vacío.

Los errores HTTP del proveedor Gemini se traducen en `500` del backend y pueden incluir el `status_code` upstream (por ejemplo `429` si se excede una cuota). Para verificar una respuesta real `200` de IA se necesita conectividad, una clave activa y cuota disponible; las pruebas Django automatizadas usan mocks y no sustituyen esa comprobación en el entorno desplegado.
