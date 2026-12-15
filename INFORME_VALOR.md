# Informe de valor agregado — ES04

## Problema adicional y usuario objetivo

Además de registrar productos y ventas, una tienda pequeña necesita reconocer rápidamente quiebres de stock y concentraciones de capital en artículos de alto valor. Consultar filas de inventario una por una hace difícil priorizar una reposición o responder preguntas rápidas. El trabajo se dirige al encargado de inventario o administrador de una pequeña tienda, que ya usa el sistema y necesita una vista resumida sin reemplazar el control humano de compras.

## Decisiones tecnológicas y seguridad

Se reutilizaron Django y Django REST Framework para que la interfaz y las operaciones de inventario compartan modelos y validaciones. El cliente actual se sirve en `/cliente/` desde una plantilla Django; Chart.js transforma la respuesta real de `GET /api/productos/` en un gráfico de barras de unidades y uno de dona del valor `precio × stock`. El filtro permite mostrar stock crítico (menor que 10) u ordenar por valor.

El análisis y el chat se exponen como rutas POST autenticadas con JWT. El backend construye el contexto desde la base de datos y se comunica con la API de Gemini mediante HTTPS y `x-goog-api-key`; la clave queda en `GEMINI_API_KEY` del servidor, no en JavaScript. El análisis solicita un JSON con alertas, productos de mayor valor y recomendaciones; elimina cercos Markdown JSON, ejecuta `json.loads` y verifica la estructura antes de responder. El chat aplica límites al mensaje (2.000 caracteres) e historial (hasta 20 entradas), mapea roles admitidos y orienta el modelo a responder con el inventario actual. Los límites de entrada ayudan a evitar abuso, no garantizan la exactitud de una recomendación.

El modelo usado por el código es `gemini-3.5-flash-lite`. Google indica que `gemini-2.5-flash` está obsoleto y redirige al modelo sucesor; usar el nombre actual directamente evita documentar como implementación un modelo ya retirado. PostgreSQL se configura mediante `DATABASE_URL` con `DEBUG=False`; en desarrollo se usa SQLite. CORS está instalado, pero la configuración actual deja `CORS_ALLOW_ALL_ORIGINS=True` y una expresión regular permisiva; ambos deben restringirse explícitamente antes de operación pública. CORS no sustituye JWT.

## Evidencia del valor agregado en este proyecto

- `inventario/seed_inventory.py` contiene 30 productos de muestra distribuidos en cinco categorías: electrónica y cómputo, mobiliario, papelería, redes y audio/seguridad/cafetería. Incluye stock bajo para mostrar alertas; no representa ventas observadas ni datos de una tienda real.
- `Producto` expone `nombre`, `categoria`, `precio` y `stock`. La métrica calculada como `precio × stock` permite ordenar y graficar el valor potencial inmovilizado por producto.
- El análisis obtiene cantidad de productos, unidades totales, cantidad con stock menor que 10 y valor total del inventario desde los registros actuales. Estos valores pueden cotejarse con la respuesta de `POST /api/analisis-inventario/`.
- El chat recibe el inventario ordenado por nombre con nombre, stock, precio, categoría y descripción, y admite hasta 20 turnos previos validados. Ejemplos manuales reproducibles y códigos de respuesta están en [`PRUEBAS_API.md`](PRUEBAS_API.md); la suite automatizada de `inventario/tests.py` simula respuestas upstream para verificar contratos sin gastar cuota Gemini.

El beneficio verificable es reducir el tiempo de consulta y hacer visibles prioridades; no se afirma un aumento medido de ventas, ahorro monetario ni precisión comercial, ya que el repositorio no incluye mediciones de usuarios reales.

## Limitaciones, cuotas y costos

- **Vercel:** el backend usa una Function Python (`api/index.py` en `vercel.json`). Puede experimentar cold start tras inactividad y su disponibilidad/tiempo máximo depende del plan y límites vigentes de Vercel. Las llamadas salientes a Gemini tienen timeout de 25 s en análisis y 8 s en chat; una Function con arranque lento puede agotar el tiempo disponible o elevar la latencia.
- **Gemini Free Tier:** cuota por proyecto/modelo y tier, medida entre otros indicadores en RPM (solicitudes/minuto), TPM (tokens/minuto) y RPD (solicitudes/día). No hay un valor universal garantizado para este despliegue: Google dice que límites y capacidad efectiva varían por modelo, proyecto y tier. Comprueba los valores asignados en [AI Studio — límites activos](https://aistudio.google.com/rate-limit?timeRange=last-28-days). Un exceso puede producir `429`; el backend convierte errores upstream en `500` e incluye el código upstream en el JSON. Consulta la [política de precios Gemini](https://ai.google.dev/gemini-api/docs/pricing): el acceso gratuito tiene modelos y límites restringidos; consumo, disponibilidad y facturación pueden cambiar.
- **Supabase Free:** los proyectos con poca actividad pueden pausarse automáticamente, típicamente tras una semana con actividad de base de datos insuficiente. Una pausa afecta la disponibilidad hasta reanudar el proyecto; además hay límites de recursos, almacenamiento, transferencia y respaldo propios del plan. Revisa [pausa de proyectos gratuitos](https://supabase.com/docs/guides/platform/free-project-pausing) y los [límites de Supabase](https://supabase.com/pricing) antes de ofrecer disponibilidad permanente.
- **Calidad y datos:** el resultado de IA depende del contexto y del proveedor; las cantidades sugeridas deben revisarse antes de comprar. La muestra sirve para demostración, no es evidencia de datos transaccionales reales.
- **Privacidad y seguridad:** el inventario se envía a un proveedor externo para generar análisis/chat. No incluyas información personal o confidencial en descripciones y asegura la credencial. Se debe restringir CORS antes de operar públicamente.

Las cuotas y precios de servicios administrados cambian, así que los enlaces oficiales son la fuente de vigencia; no se promete operación gratuita, cuota fija ni SLA.

## Mejoras futuras

1. Añadir caché de análisis con invalidación cuando cambie un producto, reduciendo costo, latencia y llamadas repetidas.
2. Incorporar alertas automáticas de reposición y notificaciones programadas configurables por umbral y categoría.
3. Restringir CORS a dominios permitidos, añadir límites de solicitudes/autorización para rutas IA y medir consumo por usuario.
4. Persistir auditoría de solicitudes, tiempos y resultados de IA sin registrar tokens ni claves; incorporar una señal visible de que las recomendaciones requieren validación.
5. Medir tiempos de respuesta, exactitud de alertas y utilidad con usuarios y datos anonimizados antes de afirmar impacto comercial.
