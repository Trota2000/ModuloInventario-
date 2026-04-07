from django.db import models
from django.core.exceptions import ValidationError


class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    stock = models.IntegerField(default=0)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock_minimo = models.IntegerField(default=5)

    def __str__(self):
        return self.nombre

    def stock_bajo(self):
        return self.stock <= self.stock_minimo


class MovimientoInventario(models.Model):
    TIPO_MOVIMIENTO = (
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
    )

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPO_MOVIMIENTO)
    cantidad = models.IntegerField()
    fecha = models.DateTimeField(auto_now_add=True)
    descripcion = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.tipo} - {self.producto.nombre}"

    def clean(self):
        if self.cantidad <= 0:
            raise ValidationError("La cantidad debe ser mayor que cero.")

        if not self.pk and self.tipo == 'salida' and self.cantidad > self.producto.stock:
            raise ValidationError("No hay suficiente stock para realizar la salida.")

    def save(self, *args, **kwargs):
        es_nuevo = self.pk is None

        if not es_nuevo:
            movimiento_original = MovimientoInventario.objects.get(pk=self.pk)

            if (
                movimiento_original.producto != self.producto
                or movimiento_original.tipo != self.tipo
                or movimiento_original.cantidad != self.cantidad
            ):
                raise ValidationError(
                    "No se permite editar producto, tipo o cantidad en un movimiento existente. "
                    "Debe eliminarlo y crear uno nuevo."
                )

            super().save(*args, **kwargs)
            return

        self.full_clean()

        if self.tipo == 'entrada':
            self.producto.stock += self.cantidad
        elif self.tipo == 'salida':
            self.producto.stock -= self.cantidad

        self.producto.save()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.tipo == 'entrada':
            if self.cantidad > self.producto.stock:
                raise ValidationError(
                    "No se puede eliminar esta entrada porque dejaría el stock en negativo."
                )
            self.producto.stock -= self.cantidad

        elif self.tipo == 'salida':
            self.producto.stock += self.cantidad

        self.producto.save()
        super().delete(*args, **kwargs)