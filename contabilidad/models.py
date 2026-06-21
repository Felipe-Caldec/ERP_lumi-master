from django.db import models
from django.conf import settings
from app_erp.models import Estado

class Contabilidad(models.Model):

    id_contabilidad =  models.CharField(verbose_name='id contabilidad', max_length=10, primary_key=True)
    nombre =  models.CharField(verbose_name='nombre', max_length=100)
    simbolo = models.CharField(verbose_name='simbolo', max_length=10)
    efecto_en_balance = models.TextField(verbose_name='efecto en balance')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Contabilidad'
        verbose_name_plural = 'Contabilidad'
    
    def __str__(self):
        return self.nombre
    

class GrupoContabilidad(models.Model):

    id_grupo_contabilidad = models.CharField(verbose_name='id grupo contabilidad', max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name='nombre', max_length=100)
    descripcion = models.TextField(verbose_name='descripcion', blank=True)

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Grupo contabilidad'
        verbose_name_plural = 'Grupos contabilidad'
    
    def __str__(self):
        return self.nombre
    
class TipoCuenta(models.Model):

    id_tipo_cuenta = models.CharField(verbose_name='id tipo cuenta', max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name='nombre', max_length=100)
    descripcion = models.TextField(verbose_name='descripcion', blank=True)

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Tipo cuenta'
        verbose_name_plural = 'Tipos cuentas'
    
    def __str__(self):
        return self.nombre
    
# MODELO PRINCIPAL UNIFICA ANTERIORES

class CuentaMain(models.Model):

    id_cuenta_main = models.CharField(verbose_name='id cuenta main', max_length=10, primary_key=True)
    nombre = models.CharField(verbose_name='nombre', max_length=100)
    codigo = models.CharField(verbose_name='codigo', max_length=20)
    descripcion = models.TextField(verbose_name='descripcion', blank=True)
    tipo_cuenta = models.ForeignKey(TipoCuenta, verbose_name='tipo cuenta', on_delete=models.PROTECT)
    grupo_contabilidad = models.ForeignKey(GrupoContabilidad, verbose_name='grupo contabilidad', on_delete=models.PROTECT)
    contabilidad = models.ForeignKey(Contabilidad, verbose_name='contabilidad', on_delete=models.PROTECT)
    es_cuenta_control = models.BooleanField(verbose_name='es cuenta control', default=False)
    cuenta_asociada = models.ForeignKey('self', verbose_name='cuenta asociada', on_delete=models.SET_NULL, null=True, blank=True)
    
    estado = models.ForeignKey(Estado, default=1, on_delete=models.PROTECT, verbose_name='estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Cuenta'
        verbose_name_plural = 'Cuentas'
    
    def __str__(self):
        return f' {self.codigo} - {self.nombre}'
    

class LibroDiario(models.Model):

    id_diario = models.CharField(verbose_name='ID Diario', max_length=20, primary_key=True) # ES ID_FACTURA
    grupo_diario = models.CharField(verbose_name='ID Grupo Diario', max_length=20)
    referencia = models.CharField(verbose_name='Referencia', max_length=250)
    id_cuenta_main = models.ForeignKey(CuentaMain, verbose_name='ID Cuenta', on_delete=models.PROTECT)
    credito = models.FloatField(verbose_name='Crédito', default=0.0)
    debito = models.FloatField(verbose_name='Débito', default=0.0)

    centro_costo = models.ForeignKey("CentroCosto", verbose_name='Centro costo', on_delete=models.PROTECT, null=True, blank=True)
    descripcion = models.TextField(verbose_name='Descripcion', blank=True)

    estado = models.ForeignKey(Estado, default=1, on_delete=models.PROTECT, verbose_name='estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Diario'
        verbose_name_plural = 'Diarios'
    
    def __str__(self):
        return self.id_diario
    
class CentroCosto(models.Model):

    id_centro_costo =  models.CharField(verbose_name='ID centro costo', max_length=30, primary_key=True)
    nombre = models.CharField(verbose_name='Nombre', max_length=100)
    descripcion = models.TextField(verbose_name='Descripcion', blank=True)

    estado = models.ForeignKey(Estado, default=1, on_delete=models.PROTECT, verbose_name='Estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    class Meta:
        verbose_name = 'Centro costo'
        verbose_name_plural = 'Centro costos'
    
    def __str__(self):
        return f"{self.id_centro_costo} - {self.nombre}"
    