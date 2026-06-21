from django.contrib import admin
from .models import Contabilidad, GrupoContabilidad, TipoCuenta, CuentaMain, LibroDiario, CentroCosto

@admin.register(Contabilidad)
class ContabilidadAdmin(admin.ModelAdmin):
    list_display = ('id_contabilidad','nombre','simbolo','efecto_en_balance')

@admin.register(GrupoContabilidad)
class GrupoContabilidadAdmin(admin.ModelAdmin):
    list_display = ('id_grupo_contabilidad','nombre','descripcion')

@admin.register(TipoCuenta)
class TipoCuentaAdmin(admin.ModelAdmin):
    list_display = ('id_tipo_cuenta','nombre','descripcion')

@admin.register(CuentaMain)
class CuentaMainAdmin(admin.ModelAdmin):
    list_display = ('id_cuenta_main','nombre','codigo','tipo_cuenta','grupo_contabilidad','contabilidad','es_cuenta_control','estado')


@admin.register(LibroDiario)
class LibroDiarioAdmin(admin.ModelAdmin):
    list_display = ('id_diario','grupo_diario','referencia','id_cuenta_main','credito','debito','centro_costo','descripcion','estado','creado_el','modificado_el','creado_por')

@admin.register(CentroCosto)
class CentroCostoAdmin(admin.ModelAdmin):
    list_display = ('id_centro_costo','nombre','descripcion','estado','creado_el','modificado_el','creado_por')