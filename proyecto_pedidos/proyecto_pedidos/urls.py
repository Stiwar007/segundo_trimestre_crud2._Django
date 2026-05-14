"""proyecto_pedidos URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.shortcuts import redirect
from django.urls import path, include
from django.contrib import admin
from django.urls import path
from pedidos.views import login, logout

urlpatterns = [
    # Redirección automática desde la raíz ("") hacia la vista listar_pedidos
    # 👈 Redirección automática
    # ruta que enlaza la URL /admin/ con el administrador intern
    path('', login, name='login'),
    path("admin/", admin.site.urls),
    path('logout/', logout, name='logout'),
    # Inclusión de las rutas del módulo "pedidos"
    path("dashboard/", include("pedidos.urls")),
]
