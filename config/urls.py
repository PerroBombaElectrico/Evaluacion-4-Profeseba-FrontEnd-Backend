from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.http import HttpResponse, JsonResponse
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from inventario.api_views import (
    AnalisisInventarioView,
    ChatInventarioView,
    CurrentUserView,
    DetalleVentaViewSet,
    ProductoViewSet,
    VentaViewSet,
)

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#2563eb"/>
<path d="m12 22 20-11 20 11v22L32 55 12 44V22Zm0 0 20 11 20-11M32 33v22"
fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" stroke-width="4"/>
</svg>"""


def api_root(_request):
    return JsonResponse(
        {
            "service": "Evaluacion-1 API",
            "status": "ok",
            "endpoints": {"api": "/api/", "admin": "/admin/"},
        }
    )


def favicon(_request):
    return HttpResponse(FAVICON_SVG, content_type="image/svg+xml")


router = DefaultRouter()
router.register("productos", ProductoViewSet, basename="producto")
router.register("ventas", VentaViewSet, basename="venta")
router.register("detalles-venta", DetalleVentaViewSet, basename="detalle-venta")

urlpatterns = [
    path("", api_root, name="service-root"),
    path("favicon.ico", favicon, name="favicon"),
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/me/", CurrentUserView.as_view(), name="current-user"),
    path(
        "api/analisis-inventario/",
        AnalisisInventarioView.as_view(),
        name="analisis-inventario",
    ),
    path(
        "api/chat-inventario/",
        ChatInventarioView.as_view(),
        name="chat-inventario",
    ),
    path("api/", include(router.urls)),
]

if settings.DEBUG:
    urlpatterns.extend(
        [
            path(
                "accounts/login/",
                auth_views.LoginView.as_view(template_name="registration/login.html"),
                name="login",
            ),
            path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
            path(
                "",
                include(("inventario.urls", "inventario"), namespace="inventario"),
            ),
        ]
    )
