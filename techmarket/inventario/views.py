from django.shortcuts import render, redirect
from django.db.models import F, Sum, DecimalField, ExpressionWrapper
from django.contrib import messages
from rest_framework import viewsets
from .models import Producto, MovimientoInventario
from .serializers import ProductoSerializer, MovimientoInventarioSerializer


def dashboard(request):
    total_productos = Producto.objects.count()
    total_movimientos = MovimientoInventario.objects.count()
    productos_stock_bajo = Producto.objects.filter(stock__lte=F('stock_minimo'))
    productos = Producto.objects.all().order_by('nombre')
    ultimos_movimientos = MovimientoInventario.objects.all().order_by('-fecha')[:5]

    total_entradas = MovimientoInventario.objects.filter(tipo='entrada').count()
    total_salidas = MovimientoInventario.objects.filter(tipo='salida').count()
    productos_ok = Producto.objects.filter(stock__gt=F('stock_minimo')).count()

    valor_inventario = Producto.objects.aggregate(
        total=Sum(
            ExpressionWrapper(
                F('stock') * F('precio'),
                output_field=DecimalField(max_digits=14, decimal_places=2)
            )
        )
    )['total'] or 0

    context = {
        'total_productos': total_productos,
        'total_movimientos': total_movimientos,
        'productos_stock_bajo': productos_stock_bajo,
        'cantidad_stock_bajo': productos_stock_bajo.count(),
        'valor_inventario': valor_inventario,
        'productos': productos,
        'ultimos_movimientos': ultimos_movimientos,
        'total_entradas': total_entradas,
        'total_salidas': total_salidas,
        'productos_ok': productos_ok,
    }
    return render(request, 'inventario/dashboard.html', context)


def productos_page(request):
    query = request.GET.get('q')

    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        descripcion = request.POST.get('descripcion')
        stock = request.POST.get('stock')
        precio = request.POST.get('precio')
        stock_minimo = request.POST.get('stock_minimo')

        try:
            Producto.objects.create(
                nombre=nombre,
                descripcion=descripcion,
                stock=int(stock),
                precio=precio,
                stock_minimo=int(stock_minimo)
            )
            messages.success(request, 'Producto creado correctamente.')
            return redirect('productos')
        except Exception as e:
            messages.error(request, f'Error: {e}')

    productos = Producto.objects.all()

    if query:
        productos = productos.filter(nombre__icontains=query)

    return render(request, 'inventario/productos.html', {
        'productos': productos,
        'query': query
    })

def movimientos_page(request):
    if request.method == 'POST':
        producto_id = request.POST.get('producto')
        tipo = request.POST.get('tipo')
        cantidad = request.POST.get('cantidad')
        descripcion = request.POST.get('descripcion')

        try:
            producto = Producto.objects.get(id=producto_id)
            movimiento = MovimientoInventario(
                producto=producto,
                tipo=tipo,
                cantidad=int(cantidad),
                descripcion=descripcion
            )
            movimiento.save()
            messages.success(request, 'Movimiento registrado correctamente.')
            return redirect('movimientos')
        except Exception as e:
            messages.error(request, f'Error al registrar movimiento: {e}')

    movimientos = MovimientoInventario.objects.all().order_by('-fecha')
    productos = Producto.objects.all().order_by('nombre')

    return render(request, 'inventario/movimientos.html', {
        'movimientos': movimientos,
        'productos': productos,
    })


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer


class MovimientoInventarioViewSet(viewsets.ModelViewSet):
    queryset = MovimientoInventario.objects.all()
    serializer_class = MovimientoInventarioSerializer
# Create your views here.
