from django.contrib import admin
from .models import Producto, MovimientoInventario


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'stock', 'stock_minimo', 'estado_stock', 'precio')
    search_fields = ('nombre',)

    def estado_stock(self, obj):
        return "Stock bajo" if obj.stock <= obj.stock_minimo else "OK"

    estado_stock.short_description = "Estado"


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ('producto', 'tipo', 'cantidad', 'fecha', 'descripcion')
    list_filter = ('tipo', 'fecha')
    search_fields = ('producto__nombre', 'descripcion')

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ('producto', 'tipo', 'cantidad', 'fecha')
        return ('fecha',)
# Register your models here.
