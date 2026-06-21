from django.db import models
from django.conf import settings
from proveedores.models import Proveedor
from materiales.models import Material, Unidades
from app_erp.models import Estado
from inventario.models import LocalizacionInventario


class EstadoOrden(models.Model):

    nombre = models.CharField(max_length=50, unique=True, verbose_name='Nombre')
    simbolo = models.CharField(max_length=50, unique=True, verbose_name='Simbolo')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Estado Orden'
        verbose_name_plural = 'Estados Ordenes'
    
    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"
    
class OrdenCompra(models.Model):

    id_orden_compra = models.CharField(max_length=10, verbose_name='ID Orden de Compra')
    nombre_proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, verbose_name='Proveedor')
    fecha_emision = models.DateField(auto_now_add=True)
    estado = models.ForeignKey(EstadoOrden, default=1, on_delete=models.PROTECT, verbose_name='Estado')
    total = models.FloatField(default=0)

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Orden Compra'
        verbose_name_plural = 'Ordenes Compras'
    
    def __str__(self):
        return self.id_orden_compra
    
class PedidoOrdenCompra(models.Model):

    id_pedido_orden_compra = models.CharField(max_length=10, verbose_name='ID pedido orden compra')
    id_orden_compra = models.ForeignKey(OrdenCompra, default=1, on_delete=models.PROTECT, verbose_name='Orden compra')
    id_material = models.ForeignKey(Material, default=1, on_delete=models.PROTECT, verbose_name='ID material')
    posicion = models.IntegerField(default=1, verbose_name='Posicion')
    cantidad = models.IntegerField(default=0, verbose_name='Cantidad')
    precio = models.FloatField(verbose_name='Precio')
    cantidad_recibida = models.IntegerField(verbose_name='Cantidad recibida')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Pedido Orden Compra'
        verbose_name_plural = 'Pedidos Ordenes Compras'
    
    def __str__(self):
        return self.id_pedido_orden_compra
    
    @property
    def unidad_material(self):
        return f"{self.id_material.cantidad} {self.id_material.unidad_medida.simbolo}"


class RecepcionEstado(models.Model):

    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    simbolo = models.CharField(max_length=100, blank=True, verbose_name='Simbolo')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Recepcion Estado'
        verbose_name_plural = 'Recepcion Estados'
    
    def __str__(self):
        return self.simbolo
    
class Recepcion(models.Model):

    id_recepcion = models.CharField(max_length=20, verbose_name='ID Recepcion')
    id_orden_compra = models.ForeignKey(OrdenCompra, on_delete=models.PROTECT, verbose_name='ID Orden de Compra')
    fecha_recepcion = models.DateField(verbose_name='Fecha Recepción')
    nota_entrega_proveedor = models.CharField(max_length=500, blank=True, null=True, verbose_name='Nota del Proveedor')

    estado = models.ForeignKey(RecepcionEstado, default=1, on_delete=models.PROTECT, verbose_name='Estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Recibido Bien'
        verbose_name_plural = 'Recibido Bien'
    
    def __str__(self):
        return self.id_recepcion
    
# CAMBIAR BienRecibido POR Recepcion y Pedido POR Detalle
class PedidoRecepcion(models.Model):

    id_pedido_recepcion = models.CharField(max_length=20, verbose_name='ID Pedido Recepcion')
    id_recepcion = models.ForeignKey(Recepcion, default=1, on_delete=models.PROTECT, verbose_name='ID Bien Recibido', related_name='lineas')
    id_pedido_orden_compra = models.ForeignKey(PedidoOrdenCompra, on_delete=models.PROTECT, verbose_name='ID Pedido Compra')
    id_material = models.ForeignKey(Material, default=1, on_delete=models.PROTECT, verbose_name='material')
    cantidad_recibida = models.IntegerField(default=0, verbose_name='cantidad recibida')
    id_localizacion = models.ForeignKey(LocalizacionInventario, on_delete=models.PROTECT, verbose_name='Localización de Destino')
    movimiento_inventario = models.CharField(max_length=20, blank=True, null=True, verbose_name='ID Movimiento Inventario')


    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Pedido bien recibido'
        verbose_name_plural = 'Pedidos bien recibidos'
    
    def __str__(self):
        return self.id_recepcion
    
    @property
    def unidad_material(self):
        return f"{self.id_material.cantidad} {self.id_material.unidad_medida.simbolo}"

class FacturaEstado(models.Model):

    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    simbolo = models.CharField(max_length=100, blank=True, verbose_name='Simbolo')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Factura Estado'
        verbose_name_plural = 'Factura Estado'
    
    def __str__(self):
        return self.simbolo
    
class FacturaCompra(models.Model):

    id_factura = models.CharField(max_length=20, verbose_name='ID Factura')
    id_orden_compra = models.ForeignKey(OrdenCompra, on_delete=models.PROTECT, verbose_name='ID Orden de Compra')

    fecha_factura = models.DateField(auto_now_add=True, verbose_name='Fecha Recepción')
    fecha_vencimiento = models.DateField(verbose_name='Fecha Vencimiento')
    monto_total = models.FloatField(verbose_name='Monto Total', default=0.0)
    
    estado = models.ForeignKey(FacturaEstado, default=1, on_delete=models.PROTECT, verbose_name='Estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Factura Compras'
        verbose_name_plural = 'Facturas Compras'
    
    def __str__(self):
        return self.id_factura

class PedidoFacturaCompra(models.Model):

    id_pedido_factura = models.CharField(max_length=20, verbose_name='ID Pedido Factura')
    id_factura_compra = models.ForeignKey(FacturaCompra, on_delete=models.PROTECT, verbose_name='ID Factura Compras', related_name='lineas')
    id_pedido_compra = models.ForeignKey(PedidoOrdenCompra, on_delete=models.PROTECT, verbose_name='ID Pedido Compra')
    precio = models.FloatField(verbose_name='Precio')
    cantidad_facturar = models.IntegerField(verbose_name='Cantidad Facturar')
    
    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Pedido Factura'
        verbose_name_plural = 'Pedidos Factura'
    
    def __str__(self):
        return self.id_pedido_factura
