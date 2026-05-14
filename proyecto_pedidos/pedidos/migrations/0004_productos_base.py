from decimal import Decimal

from django.db import migrations


def crear_productos_base(apps, schema_editor):
    Producto = apps.get_model('pedidos', 'Producto')

    productos = [
        {'nombre': 'jabon', 'precio': Decimal('3.500'), 'stock': 50},
        {'nombre': 'crema', 'precio': Decimal('8.000'), 'stock': 35},
        {'nombre': 'shampoo', 'precio': Decimal('12.500'), 'stock': 40},
        {'nombre': 'crema dental', 'precio': Decimal('4.750'), 'stock': 60},
        {'nombre': 'hilo dental', 'precio': Decimal('2.900'), 'stock': 45},
    ]

    for producto in productos:
        Producto.objects.update_or_create(
            nombre=producto['nombre'],
            defaults={
                'precio': producto['precio'],
                'stock': producto['stock'],
            },
        )


def eliminar_productos_base(apps, schema_editor):
    Producto = apps.get_model('pedidos', 'Producto')
    Producto.objects.filter(
        nombre__in=['jabon', 'crema', 'shampoo', 'crema dental', 'hilo dental']
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('pedidos', '0003_producto_detallepedido_refactor_pedido'),
    ]

    operations = [
        migrations.RunPython(crear_productos_base, eliminar_productos_base),
    ]
