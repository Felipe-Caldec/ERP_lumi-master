from django.db import models
from django.conf import settings
from app_erp.models import Estado
from materiales.models import Material, Unidades
from datetime import date


class TipoMovimiento(models.Model):

    nombre = models.CharField(max_length=50, unique=True, verbose_name='Nombre')
    simbolo = models.CharField(max_length=50, unique=True, verbose_name='Simbolo')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)


    class Meta:
        verbose_name = 'Tipo movimiento'
        verbose_name_plural = 'Tipo movimientos'
    
    def __str__(self):
        return f"{self.simbolo} - {self.nombre}"
    

class LocalizacionInventario(models.Model):

    id_localizacion = models.CharField(verbose_name='id localizacion', max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name='Nombre',max_length=100)
    codigo = models.CharField(verbose_name='Codigo',max_length=100)
    local_principal = models.BooleanField(verbose_name='local principal', default=False) # INDICA SI ES LOCACION PRINCIPAL
    direccion_local = models.TextField(verbose_name='direccion_local', blank=True)

    estado = models.ForeignKey(Estado, default=1, on_delete=models.PROTECT, verbose_name='Estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Localizacion inventario'
        verbose_name_plural = 'Localizacion inventarios'
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
    
class MovimientosInventario(models.Model):

    id_movimiento_inventario = models.CharField(verbose_name='id movimiento inventario', max_length=20, primary_key=True)
    id_localizacion = models.ForeignKey(LocalizacionInventario, on_delete=models.PROTECT, verbose_name='id localizacion')
    id_orden_compra = models.ForeignKey('compras.OrdenCompra', on_delete=models.PROTECT, verbose_name='orden compra' )
    id_material = models.ForeignKey(Material, on_delete=models.PROTECT, verbose_name='id material')
    cantidad = models.IntegerField(verbose_name='cantidad')
    tipo_unidad = models.ForeignKey(Unidades, on_delete=models.PROTECT, verbose_name='tipo unidad')
    precio = models.FloatField(verbose_name='precio')

    tipo_movimiento = models.ForeignKey(TipoMovimiento, on_delete=models.PROTECT, verbose_name='tipo movimiento')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Movimientos inventario'
        verbose_name_plural = 'Movimientos inventarios'
    
    def __str__(self):
        return f"{self.id_material} - {self.cantidad} - {self.tipo_unidad}-{self.precio}"
    
class Stock(models.Model):

    id_localizacion = models.ForeignKey(LocalizacionInventario, on_delete=models.CASCADE)
    id_material = models.ForeignKey(Material, on_delete=models.CASCADE)
    fecha_actual = models.DateField(verbose_name='Fecha actual', default= date.today)
    cantidad = models.IntegerField(verbose_name='Cantidad', default=0)
    tipo_unidad = models.ForeignKey(Unidades, on_delete=models.PROTECT, verbose_name='tipo unidad')

    precio_promedio = models.DecimalField(max_digits=18, decimal_places=2, default=0.0)
    total_valor = models.DecimalField(max_digits=18, decimal_places=2, default=0.0)

    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Stock'
        verbose_name_plural = 'Stocks'
        unique_together = ('fecha_actual','id_localizacion','id_material')
    

    def save(self,*args,**kwargs):

        self.total_valor = float(self.cantidad) * float(self.precio_promedio)
        super().save(*args,**kwargs)