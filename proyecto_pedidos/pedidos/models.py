# Create your models here.
# Crear los modelos aqui.
from django.core.exceptions import ValidationError
from django.db import models


class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    direccion = models.CharField(max_length=255)
    telefono = models.CharField(max_length=20)

    def clean(self):
        errores = {}
        if not self.nombre or not self.nombre.strip():
            errores['nombre'] = 'El nombre es obligatorio.'
        if not self.correo or not str(self.correo).strip():
            errores['correo'] = 'El correo es obligatorio.'
        if not self.direccion or not self.direccion.strip():
            errores['direccion'] = 'La direccion es obligatoria.'
        if not self.telefono or not self.telefono.strip():
            errores['telefono'] = 'El telefono es obligatorio.'
        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.nombre = self.nombre.strip()
        self.correo = self.correo.strip()
        self.direccion = self.direccion.strip()
        self.telefono = self.telefono.strip()
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.id})"


class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=3)
    stock = models.PositiveIntegerField()

    def clean(self):
        errores = {}
        if not self.nombre or not self.nombre.strip():
            errores['nombre'] = 'El nombre es obligatorio.'
        if self.precio is None:
            errores['precio'] = 'El precio es obligatorio.'
        elif self.precio < 0:
            errores['precio'] = 'El precio no puede ser negativo.'
        if self.stock is None:
            errores['stock'] = 'El stock es obligatorio.'
        elif self.stock < 0:
            errores['stock'] = 'El stock no puede ser negativo.'
        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.nombre = self.nombre.strip()
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.id})"


class Pedido(models.Model):
    ESTADOS_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='pedidos',
    )
    fecha = models.DateField()
    estado = models.CharField(
        max_length=20, choices=ESTADOS_CHOICES, default='pendiente'
    )
    productos = models.ManyToManyField(
        Producto,
        through='DetallePedido',
        related_name='pedidos',
    )

    def clean(self):
        errores = {}
        if self.cliente_id is None:
            errores['cliente'] = 'El cliente es obligatorio.'
        if self.fecha is None:
            errores['fecha'] = 'La fecha es obligatoria.'
        if not self.estado:
            errores['estado'] = 'El estado es obligatorio.'
        estados_validos = {estado[0] for estado in self.ESTADOS_CHOICES}
        if self.estado and self.estado not in estados_validos:
            errores['estado'] = 'El estado del pedido no es valido.'
        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.nombre}"

    @property
    def total(self):
        return sum(detalle.subtotal for detalle in self.detalles.all())


class DetallePedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles',
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='detalles_pedido',
    )
    cantidad = models.PositiveIntegerField()
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        editable=False,
        default=0,
    )

    def clean(self):
        errores = {}
        if self.producto_id is None:
            errores['producto'] = 'El producto es obligatorio.'
        if self.cantidad is None:
            errores['cantidad'] = 'La cantidad es obligatoria.'
        elif self.cantidad <= 0:
            errores['cantidad'] = 'La cantidad debe ser mayor que cero.'

        if self.producto_id is not None and self.cantidad:
            stock_disponible = self.producto.stock

            if self.pk:
                detalle_original = DetallePedido.objects.filter(pk=self.pk).first()
                if detalle_original and detalle_original.producto_id == self.producto_id:
                    stock_disponible += detalle_original.cantidad

            if self.cantidad > stock_disponible:
                errores['cantidad'] = 'La cantidad no puede superar el stock disponible.'

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.full_clean()
        self.subtotal = self.producto.precio * self.cantidad
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pedido #{self.pedido.id} - {self.producto.nombre}"
