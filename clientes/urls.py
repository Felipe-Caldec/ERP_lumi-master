from django.urls import path
from .views import lista_clientes, crear_cliente, cliente_delete,cliente_edit
from .views import crear_bulk_clientes, descargar_template_clientes

app_name = 'clientes'

urlpatterns = [
    path('', lista_clientes, name='lista_clientes'),
    path('crear/', crear_cliente, name='crear_clientes'),
    path('<int:pk>/eliminar/', cliente_delete, name='eliminar_cliente'),
    path('<int:pk>/editar/', cliente_edit, name='editar_cliente'),
    path('crear-bulk/', crear_bulk_clientes, name='crear_bulk_clientes'),
    path('bulk/template/', descargar_template_clientes, name='descargar_template_clientes'),
]