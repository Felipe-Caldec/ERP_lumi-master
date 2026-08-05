from django.db import models
from django.conf import settings

class Cliente(models.Model):

    id_cliente = models.CharField(max_length=50, null=True, unique=True, verbose_name='id_cliente')
    nombre = models.CharField(max_length=250, blank=True, verbose_name='nombre')
    rut_cliente = models.CharField(max_length=250, blank=True, unique=True, verbose_name='rut_cliente')
    region = models.CharField(max_length=50, verbose_name='region')
    comuna = models.CharField(max_length=50, verbose_name='comuna')
    direccion = models.CharField(max_length=250, blank=True, verbose_name='direccion')
    telefono = models.CharField(verbose_name='telefono')
    telefono2 = models.CharField(blank=True, verbose_name='telefono2')
    email = models.EmailField(max_length=100, unique=True, verbose_name='email')
    email2 = models.EmailField(max_length=100, blank=True, verbose_name='email2')    
    canal_compra = models.CharField(max_length=50, verbose_name='canal_compra')
    condiciones_pago = models.CharField(max_length=50, verbose_name='condiciones_pago')      
    metodo_pago = models.CharField(max_length=250, blank=True, verbose_name='metodo_pago')


    estado = models.CharField(max_length=50, default=1, verbose_name='estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"

    def __str__(self):
        return self.nombre
