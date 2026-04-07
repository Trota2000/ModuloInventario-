from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    dashboard,
    productos_page,
    movimientos_page,
    ProductoViewSet,
    MovimientoInventarioViewSet,
)

router = DefaultRouter()
router.register(r'productos', ProductoViewSet)
router.register(r'movimientos', MovimientoInventarioViewSet)

urlpatterns = [
    path('', dashboard, name='inicio'),
    path('dashboard/', dashboard, name='dashboard'),
    path('productos/', productos_page, name='productos'),
    path('movimientos/', movimientos_page, name='movimientos'),
    path('servicios/', include(router.urls)),
]