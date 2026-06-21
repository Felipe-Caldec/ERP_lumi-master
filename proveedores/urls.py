from django.urls import path
from .views import lista_proveedores, crear_proveedor, proveedor_delete,proveedor_edit
from .views import crear_bulk_proveedores, descargar_template_proveedores

app_name = 'proveedores'

urlpatterns = [
    path('', lista_proveedores, name='lista_proveedores'),
    path('crear/', crear_proveedor, name='crear_proveedores'),
    path('<int:pk>/eliminar/', proveedor_delete, name='eliminar_proveedor'),
    path('<int:pk>/editar/', proveedor_edit, name='editar_proveedor'),
    path('crear-bulk/', crear_bulk_proveedores, name='crear_bulk_proveedores'),
    path('bulk/template/', descargar_template_proveedores, name='descargar_template_proveedores'),
]