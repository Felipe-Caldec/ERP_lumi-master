from django.db import models

class Estado(models.Model):

    nombre = models.CharField(max_length=50, unique=True, verbose_name='Estado')
    is_active = models.BooleanField(default=True, verbose_name='Esta activo?')

    class Meta:
        verbose_name= 'Estado'
        verbose_name_plural= 'Estados'
    
    def __str__(self):
        return self.nombre
