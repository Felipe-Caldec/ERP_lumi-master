from django.contrib import admin
from .models import Unidades, TipoMaterial

@admin.register(Unidades)
class UnidadesAdmin(admin.ModelAdmin):
    list_display = ('nombre',)

@admin.register(TipoMaterial)
class TipoMaterialAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
