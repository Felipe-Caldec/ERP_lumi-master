from django.db import models

from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    user_id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=120)

    USERNAME_FIELD = 'username'

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

class Role(models.Model):
    PERMISSION_CHOICE = [
        (0, "Sin acceso"),
        (1, "Visualizar"),
        (2, "Crear y modificar")
    ]

    role_name= models.CharField(max_length=50, primary_key=True)
    clientes = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    proveedores = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    materiales = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    compras = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    ventas = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    inventario = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    contabilidad = models.IntegerField(choices= PERMISSION_CHOICE, default=0)
    reportes = models.IntegerField(choices= PERMISSION_CHOICE, default=0)

    class Meta:
        db_table = 'roles'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.role_name
    
class UserRole(models.Model):

    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:

        db_table = 'user_roles'
        verbose_name = 'User Role'
        verbose_name_plural = 'User Roles'
        unique_together = ('user_id', 'role') # evita que asignar 2 veces el mismo rol a un usuario

    def __str__(self):
        return f"{self.user_id.username} - {self.role.role_name}"