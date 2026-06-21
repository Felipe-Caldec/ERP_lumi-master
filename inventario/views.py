from django.shortcuts import render, redirect
import csv
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db import transaction
from django.utils import timezone

from contabilidad.models import CuentaMain, LibroDiario
from materiales.models import Unidades
from datetime import date, timedelta
from django.db.models import Sum
from decimal import Decimal, ROUND_HALF_UP
from .models import Stock, MovimientosInventario, LocalizacionInventario, TipoMovimiento

# Calcular precio medio ponderado
def get_pmp_data(cantidad_actual, pmp_actual, cantidad_m, precio, rate):

    precio_unidad = Decimal(str(precio))/Decimal(str(rate))
    total_valor_antes = cantidad_actual * pmp_actual
    total_valor_input = cantidad_m * precio_unidad
    nueva_cantidad = cantidad_actual + cantidad_m
    nueva_precio = (total_valor_antes + total_valor_input) / nueva_cantidad if nueva_precio > 0 else pmp_actual

    return nueva_cantidad, nueva_precio 

def sync_stock_diario_background(start_date=None):

    try:
        if not start_date:
            first_mov = MovimientosInventario.objects.order_by('creado_el').first()
            if not first_mov:
                return
            fecha_actual = first_mov.creado_el.date()
        else:
            fecha_actual = start_date

        hoy, running_balances = date.today(), {}

        if start_date:
            dia_previo = start_date - timedelta(days=1)
            ultimo_stocks = Stock.objects.filter(date=dia_previo)
            for s in ultimo_stocks:
                running_balances[(s.id_material_id, s.id_localizacion_id)] = (
                    Decimal(str(s.cantidad)),
                    Decimal(str(s.precio_promedio)),
                    s.tipo_unidad
                )

        while fecha_actual <= hoy:
            with transaction.atomic():
                movs_diario = MovimientosInventario.objects.filter(creado_el__date = fecha_actual)
                materiales_para_procesar = set(running_balances.keys()) | set(movs_diario.values_list('id_material_id','id_localizacion_id'))
                
                for mat_id, loc_id in materiales_para_procesar:
                    key = (mat_id, loc_id)
                    prev_cantidad, prev_pmp, prev_unit = running_balances.get(key,(0,Decimal('0.0'),None))

                    mat_movs = movs_diario.filter(id_material_id=mat_id, id_localizacion_id=loc_id).order_by('creado_el')

                    unidad_actual = prev_unit or (mat_movs.first().tipo_unidad if mat_movs.exists() else None)
                    cantidad_actual = Decimal(str(prev_cantidad))
                    pmp_actual = Decimal(str(prev_pmp))

                    for m in mat_movs:

                        cantidad_m = Decimal(str(m.cantidad))

                        if m.tipo_movimiento.simbolo in ['COMPRA','PRODUC_PROP','DEVOL_CLIEN']:

                            cantidad_actual, pmp_actual = get_pmp_data(cantidad_actual, pmp_actual, cantidad_m, m.precio)
                        
                        elif m.tipo_movimiento.simbolo in ['DEVOL_PROV','VENTAS','MERMA']:

                            cantidad_actual -= cantidad_m

                    cantidad_actual = max(cantidad_actual, Decimal('0.0'))
                    pmp_rounded = pmp_actual.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

                    Stock.objects.update_or_create(
                        fecha_actual = fecha_actual,
                        id_localizacion_id = loc_id,
                        id_material_id = mat_id,
                        defaults={
                            'cantidad': float(cantidad_actual),
                            'precio_promedio': pmp_rounded,
                            'tipo_unidad':unidad_actual
                        }
                    )

                    running_balances[key] = (cantidad_actual, pmp_actual, unidad_actual)

                fecha_actual += timedelta(days=1)

    except Exception as e:
        print(f"Error de sincronización:{e}")


@login_required
def lista_movimientos(request):

    movimientos = MovimientosInventario.objects.all().order_by('creado_el')
    if request.GET.get('localizacion'):
        movimientos = movimientos.filter(id_localizacion_id = request.GET.get('localizacion'))
    if request.GET.get('tipo'):
        movimientos = movimientos.filter(tipo_movimiento_id = request.GET.get('tipo'))

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="movimientos_inventario.csv"'
        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)
        writer.writerow(['ID','Fecha','Localizacion','Material','Cantidad','Unidad','Precio','Usuario'])
        for m in movimientos:
            writer.writerow([
                m.id_movimiento_inventario,
                m.creado_el.strftime('%Y-%m-%d'),
                m.id_localizacion.nombre,
                m.id_material.nombre,
                m.cantidad,
                m.tipo_movimiento.nombre,
                m.precio,
                m.creado_por.username if m.creado_por else 'N/A'
            ])
        return response
    paginator = Paginator(movimientos,10)
    context = {
        'page_obj': paginator.get_page(request.GET.get('page')),
        'localizaciones': LocalizacionInventario.objects.all().order_by('nombre'),
        'tipos_mov': TipoMovimiento.objects.all().order_by('nombre'),
    }

    return render(request, 'inventario/lista_movimientos.html', context)


@login_required
def lista_stock(request):

    filtro_fecha = request.GET.get('fecha') or (date.today().strftime('%Y-%m-%d') if not request.GET else None)
    stocks = Stock.objects.all().order_by('fecha_actual','id_localizacion','id_material')

    if filtro_fecha: stocks = stocks.filter(fecha_actual=filtro_fecha)
    if request.GET.get('localizacion'): stocks = stocks.filter(id_localizacion=request.GET.get('localizacion'))

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="stock_inventario.csv"'
        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)
        writer.writerow(['Fecha','Localizacion','Material','Cantidad','Unidad','Total'])
        for s in stocks:
            writer.writerow([
                s.fecha_actual,
                s.id_localizacion.nombre,
                s.id_material.nombre,
                s.cantidad,
                s.tipo_unidad,
                s.precio_promedio,
                s.total_valor
            ])
        return response
    paginator = Paginator(stocks,10)
    context = {
        'page_obj': paginator.get_page(request.GET.get('page')),
        'localizaciones': LocalizacionInventario.objects.all().order_by('nombre'),
        'fecha_actual': filtro_fecha,
    }

    return render(request, 'inventario/lista_stock.html', context)

