from django.contrib import admin
from .models import MovimientosInventario, TipoMovimiento, LocalizacionInventario, Stock
from rangefilter.filters import DateRangeFilter

@admin.register(MovimientosInventario)
class MovimientosInventarioAdmin(admin.ModelAdmin):
    list_display = ('id_movimiento_inventario','id_localizacion','id_material','tipo_unidad','tipo_movimiento')

@admin.register(LocalizacionInventario)
class LocalizacionInventarioAdmin(admin.ModelAdmin):
    list_display = ('id_localizacion','nombre', 'codigo','estado','local_principal','direccion_local')

@admin.register(TipoMovimiento)
class TipoMovimientoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'simbolo')

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('id_localizacion', 'id_material','cantidad','precio_promedio','total_valor', 'fecha_actual')
    list_filter = ('fecha_actual',)
    
    