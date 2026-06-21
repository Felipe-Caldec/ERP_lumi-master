from django.urls import path
from .views import lista_movimientos, lista_stock

app_name = 'inventario'

urlpatterns = [
    path('movimientos/',lista_movimientos, name='lista_movimientos'),
    path('stock/',lista_stock, name='lista_stock'),
]