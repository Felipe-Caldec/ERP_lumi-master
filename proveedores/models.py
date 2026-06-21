from django.db import models
from django.conf import settings

class Proveedor(models.Model):

    id_proveedor = models.CharField(max_length=50, null=True, unique=True, verbose_name='id_proveedor')
    nombre_legal = models.CharField(max_length=100, verbose_name='nombre_legal')
    nombre = models.CharField(max_length=250, blank=True, verbose_name='nombre')
<<<<<<< HEAD
    rut_empresa = models.CharField(max_length=12, unique=True, verbose_name='rut_empresa')
=======
    rut_empresa = models.CharField(max_length=12, verbose_name='rut_empresa')
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
    region = models.CharField(max_length=100, verbose_name='region')
    comuna = models.CharField(max_length=100, verbose_name='comuna')
    direccion = models.CharField(max_length=250, blank=True, verbose_name='direccion')
    telefono = models.CharField(verbose_name='telefono')
    telefono2 = models.CharField(verbose_name='telefono2')
    email = models.EmailField(max_length=80, verbose_name='email')
    email2 = models.EmailField(max_length=80, verbose_name='email2')        
    nombre_contacto = models.CharField(max_length=250, blank=True, verbose_name='nombre_contacto')
    cargo_contacto = models.CharField(max_length=100, verbose_name='cargo_contacto')
    categoria = models.CharField(max_length=50, verbose_name='categoria')
    condiciones_pago = models.CharField(max_length=200, verbose_name='condiciones_pago')    
    metodo_pago = models.CharField(max_length=250, blank=True, verbose_name='metodo_pago')
    banco = models.CharField(max_length=100, verbose_name='cuenta_banco')
    tipo_cuenta = models.CharField(max_length=100, verbose_name='tipo_cuenta')
    n_cuenta = models.CharField(max_length=100, verbose_name='n_cuenta')

    estado = models.CharField(max_length=50, default=1, verbose_name='estado')

    creado_el = models.DateTimeField(auto_now_add=True)
    modificado_el = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"

    def __str__(self):
        return self.nombre