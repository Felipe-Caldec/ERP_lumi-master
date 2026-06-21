from django.db import models
from django.conf import settings
from app_erp.models import Estado

class Unidades(models.Model):

    nombre = models.CharField(max_length=50, unique=True, verbose_name='Unidad medida')
    simbolo = models.CharField(max_length=50, unique=True, verbose_name='Simbolo')

    class Meta:
        verbose_name = 'Unidad'
        verbose_name_plural = 'Unidades'
    
    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"
    
class TipoMaterial(models.Model):

    nombre = models.CharField(max_length=50, unique=True, verbose_name='Tipo de material')
    simbolo = models.CharField(max_length=50, unique=True, verbose_name='Simbolo')

    class Meta:
        verbose_name = 'Tipo material'
        verbose_name_plural = 'Tipos materiales'
    
    def __str__(self):
        return f"{self.nombre} ({self.simbolo})"

class Material(models.Model):

    id_material = models.CharField(max_length=50, null=True, unique=True, verbose_name='id_material')
    nombre = models.CharField(max_length=100, verbose_name='nombre')
    marca = models.CharField(max_length=200, verbose_name='marca')
    descripcion = models.TextField(max_length=250, blank=True, verbose_name='descripcion')
    cantidad = models.FloatField(verbose_name='cantidad')
    unidad_medida = models.ForeignKey(Unidades, on_delete=models.PROTECT, verbose_name='unidad_medida')
    tipo_material = models.ForeignKey(TipoMaterial, on_delete=models.PROTECT, verbose_name='tipo_material')
    estado = models.ForeignKey(Estado, on_delete=models.PROTECT, verbose_name='estado')
    precio = models.FloatField(verbose_name='precio')
    #imagen= models.ImageField()


    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiales"

    def __str__(self):
        return self.nombre
    
