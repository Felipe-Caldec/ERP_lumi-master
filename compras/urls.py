from django.urls import path
from .views import crear_orden_compra, orden_compras_form,traer_detalles_material, traer_detalles_proveedor
from .views import lista_orden_compras, generar_pdf_oc, detalle_orden_compra, cambiar_estado_orden
from .views import recepcion_form, post_recepcion, factura_compras_form, post_factura_compras

app_name = 'compras'

urlpatterns = [
    path('crear/',orden_compras_form, name='orden_compras_form'),
    path('crear_orden/', crear_orden_compra, name='crear_orden_compras'),
    path('api/proveedores/detalles/<str:nombre>/', traer_detalles_proveedor, name='traer_detalles_proveedor'),
    path('api/materiales/detalles/<str:id_material>/',traer_detalles_material, name='traer_detalles_material'),
    path('lista_ordenes_compras/', lista_orden_compras, name='lista_orden_compras'),
    path('orden_compra/pdf/<str:oc_id>/', generar_pdf_oc, name='pdf_oc'),
    path('<int:pk>/detalle/',detalle_orden_compra, name='detalle_orden_compra'),
    path('cambiar_estado/<int:pk>/', cambiar_estado_orden, name='cambiar_estado_orden'),
    path('<int:oc_pk>/recepcion_form/', recepcion_form, name='recepcion_form'),
    path('post_recepcion/', post_recepcion, name='post_recepcion'),
    path('<int:oc_pk>/factura_form/', factura_compras_form, name='factura_compras_form'),
    path('api/post_factura/', post_factura_compras, name='post_factura_compras')
]