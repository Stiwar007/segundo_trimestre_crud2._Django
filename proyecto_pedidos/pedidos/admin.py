from django.contrib import admin
from .models import Cliente, DetallePedido, Pedido, Producto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'correo', 'direccion', 'telefono')
    search_fields = ('nombre', 'correo', 'telefono')


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'fecha', 'estado', 'total')
    search_fields = ('cliente__nombre',)
    list_filter = ('estado', 'fecha')


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'precio', 'stock')
    search_fields = ('nombre',)


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'pedido', 'producto', 'cantidad', 'subtotal')
    search_fields = ('pedido__id', 'producto__nombre')
