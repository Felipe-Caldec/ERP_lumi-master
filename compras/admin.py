from django.contrib import admin
from .models import EstadoOrden, RecepcionEstado, FacturaEstado, FacturaCompra, PedidoFacturaCompra

@admin.register(EstadoOrden)
class EstadoOrdenAdmin(admin.ModelAdmin):
    list_display = ('nombre','simbolo')
@admin.register(RecepcionEstado)
class RecepcionEstadoAdmin(admin.ModelAdmin):
    list_display = ('nombre','simbolo')

@admin.register(FacturaEstado)
class FacturaEstadoAdmin(admin.ModelAdmin):
    list_display = ('nombre','simbolo')

@admin.register(FacturaCompra)
class FacturaCompraAdmin(admin.ModelAdmin):
    list_display = ('id_factura','id_orden_compra','fecha_factura','fecha_vencimiento','monto_total','estado','creado_el','modificado_el','creado_por')

@admin.register(PedidoFacturaCompra)
class PedidoFacturaComprasAdmin(admin.ModelAdmin):
    list_display = ('id_pedido_compra','id_factura_compra','precio','cantidad_facturar','creado_el','modificado_el','creado_por')

