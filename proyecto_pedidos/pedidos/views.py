from os import error
from requests import exceptions
import requests
from django.shortcuts import redirect, render
from django.http import HttpRequest
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils.html import escape
from .models import Cliente, DetallePedido, Pedido, Producto
from .forms import ClienteForm, DetallePedidoFormSet, PedidoForm, ProductoForm, LoginForm

try:
    from reportlab.pdfgen import canvas
except ImportError:
    canvas = None
# Crear las vistas para las operaciones CRUD


def listar_clientes(request):
    clientes = Cliente.objects.all().order_by('id')
    paginator = Paginator(clientes, 5)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)
    return render(request, 'pedidos/listar_clientes.html', {
        'clientes': page.object_list,
        'page': page,
    })


def listar_productos(request):
    productos = Producto.objects.all().order_by('id')
    paginator = Paginator(productos, 5)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)
    return render(request, 'pedidos/listar_productos.html', {
        'productos': page.object_list,
        'page': page,
    })


def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_clientes')
    else:
        form = ClienteForm()
    return render(request, 'pedidos/crear_cliente.html', {'form': form})


def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_productos')
    else:
        form = ProductoForm()
    return render(request, 'pedidos/crear_producto.html', {'form': form})


def actualizar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect('listar_clientes')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'pedidos/actualizar_cliente.html', {
        'form': form,
        'cliente': cliente,
    })


def actualizar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('listar_productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'pedidos/actualizar_producto.html', {
        'form': form,
        'producto': producto,
    })


def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        pedido = Pedido.objects.filter(cliente=pk)

        if len(pedido) > 0:
            return render(request, 'pedidos/eliminar_cliente.html', {'error': 'No se puede eliminar el cliente porque tiene pedidos asociados', 'cliente': cliente})

        cliente.delete()
        return redirect('listar_clientes')
    return render(request, 'pedidos/eliminar_cliente.html', {'cliente': cliente})


def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        detallepedido = DetallePedido.objects.filter(producto=pk)
        if len(detallepedido) > 0:
            return render(request, 'pedidos/eliminar_producto.html', {'error': 'No se puede eliminar el producto porque tiene pedidos asociados', 'cliente': producto})

        producto.delete()
        return redirect('listar_productos')
    return render(request, 'pedidos/eliminar_producto.html', {'producto': producto})


def reporte_cliente_pdf(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    if canvas is None:
        return HttpResponse(
            'ReportLab no esta instalado. Ejecuta: pip install reportlab',
            status=500,
        )

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="cliente_{cliente.id}.pdf"'

    pdf = canvas.Canvas(response)
    pdf.setTitle(f'Reporte Cliente {cliente.id}')

    y = 800
    pdf.setFont('Helvetica-Bold', 16)
    pdf.drawString(50, y, 'Reporte de Cliente')

    y -= 40
    pdf.setFont('Helvetica', 12)
    lines = [
        f'ID: {cliente.id}',
        f'Nombre: {cliente.nombre}',
        f'Correo: {cliente.correo}',
        f'Direccion: {cliente.direccion}',
        f'Telefono: {cliente.telefono}',
    ]

    for line in lines:
        pdf.drawString(50, y, line)
        y -= 25

    pdf.showPage()
    pdf.save()
    return response


def reporte_cliente_excel(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)

    response = HttpResponse(content_type='application/vnd.ms-excel')
    response['Content-Disposition'] = f'attachment; filename="cliente_{cliente.id}.xls"'

    contenido = f"""
    <html>
    <head>
        <meta charset="utf-8">
    </head>
    <body>
        <h2>Reporte de Cliente</h2>
        <table border="1">
            <tr><th>ID</th><td>{cliente.id}</td></tr>
            <tr><th>Nombre</th><td>{escape(cliente.nombre)}</td></tr>
            <tr><th>Correo</th><td>{escape(cliente.correo)}</td></tr>
            <tr><th>Direccion</th><td>{escape(cliente.direccion)}</td></tr>
            <tr><th>Telefono</th><td>{escape(cliente.telefono)}</td></tr>
        </table>
    </body>
    </html>
    """

    response.write(contenido)
    return response


def listar_pedidos(request):
    pedidos = Pedido.objects.select_related(
        'cliente').prefetch_related('detalles__producto').order_by('id')
    paginator = Paginator(pedidos, 5)
    page_number = request.GET.get('page')
    page = paginator.get_page(page_number)
    return render(request, 'pedidos/listar_pedidos.html', {
        'pedidos': page.object_list,
        'page': page,
    })


def crear_pedido(request):
    if not Cliente.objects.exists():
        return render(request, 'pedidos/sin_clientes.html')
    if not Producto.objects.exists():
        return render(request, 'pedidos/sin_productos.html')

    if request.method == 'POST':
        form = PedidoForm(request.POST)
        formset = DetallePedidoFormSet(
            request.POST,
            queryset=formset_detalles_vacio(),
            prefix='detalles',
        )
        if form.is_valid() and formset.is_valid():
            pedido = form.save()
            guardar_detalles_pedido(formset, pedido)
            return redirect('listar_pedidos')
    else:
        form = PedidoForm()
        formset = DetallePedidoFormSet(
            queryset=formset_detalles_vacio(), prefix='detalles')
    return render(request, 'pedidos/crear_pedido.html', {
        'form': form,
        'formset': formset,
        'productos_disponibles': Producto.objects.all().order_by('nombre'),
    })


def ver_pedido(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente').prefetch_related('detalles__producto'),
        pk=pk,
    )
    return render(request, 'pedidos/ver_pedido.html', {'pedido': pedido})


def actualizar_pedido(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente').prefetch_related('detalles__producto'),
        pk=pk,
    )
    if request.method == 'POST':
        form = PedidoForm(request.POST, instance=pedido)
        formset = DetallePedidoFormSet(
            request.POST,
            queryset=pedido.detalles.all().order_by('id'),
            prefix='detalles',
        )
        if form.is_valid() and formset.is_valid():
            form.save()
            guardar_detalles_pedido(formset, pedido)
            return redirect('listar_pedidos')
    else:
        form = PedidoForm(instance=pedido)
        formset = DetallePedidoFormSet(
            queryset=pedido.detalles.all().order_by('id'),
            prefix='detalles',
        )
    return render(request, 'pedidos/actualizar_pedido.html', {
        'form': form,
        'formset': formset,
        'pedido': pedido,
        'productos_disponibles': Producto.objects.all().order_by('nombre'),
    })


def eliminar_pedido(request, pk):
    pedido = get_object_or_404(Pedido.objects.select_related('cliente'), pk=pk)
    if request.method == 'POST':
        restaurar_stock_pedido(pedido)
        pedido.delete()
        return redirect('listar_pedidos')
    return render(request, 'pedidos/eliminar_pedido.html', {'pedido': pedido})


def reporte_pedido_pdf(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente').prefetch_related('detalles__producto'),
        pk=pk,
    )

    if canvas is None:
        return HttpResponse(
            'ReportLab no esta instalado. Ejecuta: pip install reportlab',
            status=500,
        )

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="pedido_{pedido.id}.pdf"'

    pdf = canvas.Canvas(response)
    pdf.setTitle(f'Reporte Pedido {pedido.id}')

    y = 800
    pdf.setFont('Helvetica-Bold', 16)
    pdf.drawString(50, y, 'Reporte de Pedido')

    y -= 40
    pdf.setFont('Helvetica', 12)
    lines = [
        f'ID: {pedido.id}',
        f'Cliente: {pedido.cliente.nombre}',
        f'Fecha del pedido: {pedido.fecha}',
        f'Estado: {pedido.estado}',
        f'Total: {pedido.total}',
    ]

    for line in lines:
        pdf.drawString(50, y, line)
        y -= 25

    y -= 10
    pdf.setFont('Helvetica-Bold', 12)
    pdf.drawString(50, y, 'Detalle del pedido:')
    y -= 25
    pdf.setFont('Helvetica', 12)

    for detalle in pedido.detalles.all():
        pdf.drawString(
            50,
            y,
            f'{detalle.producto.nombre} - Cantidad: {detalle.cantidad} - Subtotal: {detalle.subtotal}',
        )
        y -= 25

    pdf.showPage()
    pdf.save()
    return response


def reporte_pedido_excel(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related(
            'cliente').prefetch_related('detalles__producto'),
        pk=pk,
    )

    response = HttpResponse(content_type='application/vnd.ms-excel')
    response['Content-Disposition'] = f'attachment; filename="pedido_{pedido.id}.xls"'

    filas_detalle = ''.join(
        (
            '<tr>'
            f'<td>{escape(detalle.producto.nombre)}</td>'
            f'<td>{detalle.cantidad}</td>'
            f'<td>{detalle.subtotal}</td>'
            '</tr>'
        )
        for detalle in pedido.detalles.all()
    )

    contenido = f"""
    <html>
    <head>
        <meta charset="utf-8">
    </head>
    <body>
        <h2>Reporte de Pedido</h2>
        <table border="1">
            <tr><th>ID</th><td>{pedido.id}</td></tr>
            <tr><th>Cliente</th><td>{escape(pedido.cliente.nombre)}</td></tr>
            <tr><th>Fecha</th><td>{pedido.fecha}</td></tr>
            <tr><th>Estado</th><td>{escape(pedido.estado)}</td></tr>
            <tr><th>Total</th><td>{pedido.total}</td></tr>
        </table>
        <br>
        <table border="1">
            <thead>
                <tr>
                    <th>Producto</th>
                    <th>Cantidad</th>
                    <th>Subtotal</th>
                </tr>
            </thead>
            <tbody>
                {filas_detalle}
            </tbody>
        </table>
    </body>
    </html>
    """

    response.write(contenido)
    return response


def formset_detalles_vacio():
    return DetallePedido.objects.none()


def guardar_detalles_pedido(formset, pedido):
    if pedido.pk and pedido.detalles.exists():
        restaurar_stock_pedido(pedido)
        pedido.detalles.all().delete()

    for detalle_form in formset:
        if not hasattr(detalle_form, 'cleaned_data'):
            continue

        producto = detalle_form.cleaned_data.get('producto')
        cantidad = detalle_form.cleaned_data.get('cantidad')

        if not producto or not cantidad:
            continue

        detalle = detalle_form.save(commit=False)
        detalle.pedido = pedido
        detalle.save()
        producto.stock -= cantidad
        producto.save(update_fields=['stock'])


def restaurar_stock_pedido(pedido):
    for detalle in pedido.detalles.select_related('producto'):
        producto = detalle.producto
        producto.stock += detalle.cantidad
        producto.save(update_fields=['stock'])


# Create your views here.

def login(request: HttpRequest):
    try:
        if (request.method == 'POST'):
            form = LoginForm(request.POST)
            if (form.is_valid()):
                # URL del la api
                url = 'http://127.0.0.1:8001/login'
                # Hacemos la petición con la cookies de la app
                response = requests.post(
                    url, data=form.cleaned_data, cookies=request.COOKIES)
                if response.status_code == 200:
                    # Si es correcto el seteamos el token el las cookies de la app
                    django_response = redirect('dashboard')
                    django_response.set_cookie(
                        'token', response.cookies.get('token'))
                    return django_response
                else:
                    # De lo contrario mandamos el error
                    return render(request, 'pedidos/login.html', {'form': form, 'error': response.json()})

        else:
            form = LoginForm()
            # Obtenemos el token de la cookie
            token = request.COOKIES.get('token')
            # Si existe el token
            if token:
                url = 'http://127.0.0.1:8001/auth'
                # Hacemos la petición para verificar si es válido
                response = requests.get(url, cookies={'token': token})

                # Si es correcta redireccionamos al dashboard sin necesidad del login
                if response.status_code == 200:
                    return redirect('dashboard')

            #  De lo contrario cargamos el formulario
            if request.GET.get('error'):
                return render(request, 'pedidos/login.html', {'form': form, 'error': {'detail': {'message': request.GET.get('error')}}})

            return render(request, 'pedidos/login.html', {'form': form})
    except exceptions.ConnectionError:
        return render(request, 'pedidos/login.html', {'form': form, 'error': {"detail": {"message": 'Actualmente el servicio de autenticación no está disponible. Intente mas tarde.'}}})


def logout(request: HttpRequest):
    url = 'http://127.0.0.1:8001/logout'
    # Hacemos la petición  para eliminar la cookie del token
    response = requests.get(
        url, cookies={'token': request.COOKIES.get('token')})
    # Eliminamos la cookie del token de la app
    django_response = redirect("/")
    django_response.delete_cookie('token')

    return django_response
