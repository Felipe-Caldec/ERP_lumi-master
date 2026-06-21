from django.urls import path
from .views import material_list, crear_material, material_delete,material_edit
from .views import crear_bulk_materiales, descargar_template_materiales

app_name = 'materiales'

urlpatterns = [
    path('', material_list, name='lista_materiales'),
    path('crear/', crear_material, name='crear_materiales'),
    path('<int:pk>/eliminar/', material_delete, name='eliminar_material'),
    path('<int:pk>/editar/', material_edit, name='editar_material'),
    path('crear-bulk/', crear_bulk_materiales, name='crear_bulk_materiales'),
    path('bulk/template/', descargar_template_materiales, name='descargar_template_materiales'),
]