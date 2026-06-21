from django.shortcuts import render, get_object_or_404,redirect
import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Max
from django.contrib import messages
from django.db import transaction, models
from .models import OrdenCompra, PedidoOrdenCompra, EstadoOrden
from .models import Recepcion, RecepcionEstado, PedidoRecepcion
from .models import FacturaCompra, FacturaEstado, PedidoFacturaCompra
from inventario.models import LocalizacionInventario, TipoMovimiento, MovimientosInventario
from proveedores.models import Proveedor
from materiales.models import Material
from contabilidad.models import CuentaMain, LibroDiario
from users.models import UserRole
import csv
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
<<<<<<< HEAD
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.units import cm
from xml.sax.saxutils import escape
=======
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247

def traer_detalles_proveedor(request, nombre):

    proveedor = get_object_or_404(Proveedor, nombre = nombre)

    data = {
        'id_proveedor': proveedor.id_proveedor,
        'nombre': proveedor.nombre,
        'nombre_legal': proveedor.nombre_legal,
        'rut_empresa':proveedor.rut_empresa,
        'region': proveedor.region,
        'comuna': proveedor.comuna,
        'direccion': proveedor.direccion,
        'telefono': proveedor.telefono,
        'email': proveedor.email,
        'nombre_contacto': proveedor.nombre_contacto,

    }

    return JsonResponse(data)

def traer_detalles_material(request, id_material):

    material = get_object_or_404(Material, id_material = id_material)

    data = {
        'id_material': material.id_material,
        'nombre': material.nombre,
        'unidades': f"{material.cantidad} {material.unidad_medida.simbolo}",
        'descripcion': material.descripcion,
        'precio': material.precio
    }

    return JsonResponse(data)

def orden_compras_form(request):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    if max_permission < 2:
        return redirect('compras:lista_orden_compras')


    context = {
        'is_detail': False,
        'title': 'Crear Nueva Orden de Compra'
    }

    return render(request, 'compras/orden_compras_form.html', context)

@csrf_exempt
@require_POST
@transaction.atomic # SI HAY ERROR O EXCEPCION TODAS LAS OPERACIONES DE LA FUNCION SE REVIERTEN (VALIDACION DE SEGURIDAD)
def crear_orden_compra(request):

    try:
        data = json.loads(request.body)

        # VALIDAR CAMPOS PRINCIPALES
        proveedor_id = data.get('proveedor_id')
        lineas_datos = data.get('lineas',[])

        if not proveedor_id or not lineas_datos:
            return JsonResponse({'error':'Faltan campos (Nombre proveedor o Linea items).'}, status=400)
        
        # VALIDACION OTROS CAMPOS

        proveedor = get_object_or_404(Proveedor, id_proveedor = proveedor_id)
        estado = get_object_or_404(EstadoOrden, pk=1) # PK DETERMINA EN ESTADO DE LA ORDEN, VER EL PK EN PGADMIN
  
        # SERIALIZAR ORDEN DE COMPRA DE 1 A X
        max_id_resultado = OrdenCompra.objects.aggregate(max_id = Max('id_orden_compra'))
        ultima_id_str = max_id_resultado.get('max_id')

        next_po_number = 1
        if ultima_id_str:
            try:
                next_po_number = int(ultima_id_str) + 1
            except ValueError:
                print(f"Advertencia: La última id '{ultima_id_str}' no es un número")
                next_po_number = 1
        
        next_po_id = str(next_po_number)

        orden_compras = OrdenCompra.objects.create(
            id_orden_compra = next_po_id,
            nombre_proveedor = proveedor,
            estado = estado,
            creado_por = request.user
        )

        total_orden = 0

        for i, linea_datos in enumerate(lineas_datos, start=1):

            id_material = linea_datos.get('id_material')
            cantidad = linea_datos.get('cantidad')
            posicion = linea_datos.get('posicion', i)

            material = get_object_or_404(Material, id_material = id_material)

            total_linea = cantidad * material.precio  # 👈 cálculo
            total_orden += total_linea    


            linea_po_id = f"{next_po_id} - {str(posicion).zfill(3)}"

            PedidoOrdenCompra.objects.create(
                id_pedido_orden_compra = linea_po_id,
                id_orden_compra = orden_compras,
                id_material = material,
                posicion = posicion,
                cantidad = cantidad,
                precio = material.precio,
                cantidad_recibida = 0,
                creado_por = request.user
            )
        orden_compras.total = total_orden  # 👈 si tienes ese campo
        orden_compras.save()

        response_data = {
            'success': True,
            'id_orden_compra': next_po_id,
            'mensaje': f'Orden de compra {next_po_id} creada exitosamente.',
            'redirect_url': f'/compras/{orden_compras.pk}/detalle/'
        }

        return JsonResponse(response_data, status=201)
        
    except ValueError as e:
        return JsonResponse({'error': f'Error de validación: {str(e)}'}, status=400)
    
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Formato JSOn inválido'})
    
    except Exception as e:
        print(f"ERROR CRITICO: {e}")
        return JsonResponse({'error':f'Error inesperado en el servidor: {str(e)}'}, status=500)
    
@login_required
def lista_orden_compras(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__compras'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    
    orden_compra_list = OrdenCompra.objects.select_related('nombre_proveedor','estado','creado_por').all()

    id_orden_compra = request.GET.get('id_orden_compra')
<<<<<<< HEAD
    nombre_proveedor = request.GET.get('nombre_proveedor')
    fecha_emision = request.GET.get('fecha_emision')
    total = request.GET.get('total')
=======
    nombre_proveedor = request.GET.get('nombre_proveedor__nombre_proveedor_id')
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
    estado_simbolo = request.GET.get('estado_simbolo')

    if id_orden_compra:
        orden_compra_list = orden_compra_list.filter(id_orden_compra__icontains = id_orden_compra)
    if nombre_proveedor:
        orden_compra_list = orden_compra_list.filter(nombre_proveedor__nombre__icontains = nombre_proveedor)
<<<<<<< HEAD
    if fecha_emision:
        orden_compra_list = orden_compra_list.filter(fecha_emision=fecha_emision)
    if total:
        try:
            orden_compra_list = orden_compra_list.filter(total=float(total))
        except ValueError:
            orden_compra_list = orden_compra_list.none()
=======
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
    if estado_simbolo:
        orden_compra_list = orden_compra_list.filter(estado__simbolo__iexact=estado_simbolo)

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type = 'text/csv')
        response['Content-Disposition'] = 'attachment; filename="orden_compras.csv"'

        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)

        writer.writerow(['ID OC','Nombre proveedor','Fecha emision','Total','Estado simbolo',
                         'Creador por','Creado el'])

        for oc in orden_compra_list:
            writer.writerow([
                oc.id_orden_compra,
                oc.nombre_proveedor.nombre,
                oc.fecha_emision.strftime('%Y-%m-%d'),
                oc.total,                
                oc.estado.simbolo,
                oc.creado_por.username if oc.creado_por else 'N/A',
                oc.creado_el.strftime('%Y-%m-%d %H:%M:%S'),
            ])
        
        return response

    paginator = Paginator(orden_compra_list,10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    total_estados_oc = EstadoOrden.objects.all().order_by('simbolo')

    context = {
        'page_obj': page_obj,
        'total_estados_oc': total_estados_oc,
    }

    return render(request, 'compras/lista_orden_compras.html', context)

<<<<<<< HEAD
def generar_pdf_oc_basico(request, oc_id):
=======
def generar_pdf_oc(request, oc_id):
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247

    orden = get_object_or_404(OrdenCompra, id_orden_compra=oc_id)
    lineas = PedidoOrdenCompra.objects.filter(id_orden_compra=orden)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="OC_{orden.id_orden_compra}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # 🏢 Título
    elements.append(Paragraph(f"Orden de Compra #{orden.id_orden_compra}", styles['Title']))
    elements.append(Spacer(1, 12))

    # 👤 Datos proveedor
    proveedor = orden.nombre_proveedor

    elements.append(Paragraph(f"<b>Proveedor:</b> {proveedor.nombre}", styles['Normal']))
    elements.append(Paragraph(f"<b>Nombre legal:</b> {proveedor.nombre_legal}", styles['Normal']))
    elements.append(Paragraph(f"<b>RUT:</b> {proveedor.rut_empresa}", styles['Normal']))
    elements.append(Paragraph(f"<b>Dirección:</b> {proveedor.direccion}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Datos emisor

    elements.append(Paragraph(f"<b>Emisor:</b> LUMI Ltda", styles['Normal']))
    elements.append(Paragraph(f"<b>Nombre legal:</b> LUMI servicios Ltda", styles['Normal']))
    elements.append(Paragraph(f"<b>RUT:</b> 84.900.312-4", styles['Normal']))
    elements.append(Paragraph(f"<b>Dirección:</b> los andes 4322", styles['Normal']))
    elements.append(Spacer(1, 12))

    # 📦 Tabla de productos
    data = [["#", "Material", "Cantidad", "Formato", "Precio", "Total"]]

    total_general = 0

    for linea in lineas:
        material = linea.id_material

        total_linea = linea.cantidad * linea.precio
        total_general += total_linea

        data.append([
            linea.posicion,
            material.nombre,
            linea.cantidad,
            f"{material.cantidad}{material.unidad_medida.simbolo}",
            f"${linea.precio:,.0f}",
            f"${total_linea:,.0f}"
        ])

    # 🧮 Total final
    data.append(["", "", "", "", "TOTAL", f"${total_general:,.0f}"])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),

        ('GRID', (0,0), (-1,-1), 1, colors.black),

        ('BACKGROUND', (-2,-1), (-1,-1), colors.lightgrey),
        ('ALIGN', (-1,-1), (-1,-1), 'RIGHT')
    ]))

    elements.append(table)

    doc.build(elements)

    return response

<<<<<<< HEAD

def generar_pdf_oc(request, oc_id):

    orden = get_object_or_404(OrdenCompra, id_orden_compra=oc_id)
    lineas = PedidoOrdenCompra.objects.filter(id_orden_compra=orden).order_by('posicion')
    proveedor = orden.nombre_proveedor

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="OC_{orden.id_orden_compra}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=letter,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.4 * cm,
        title=f"Orden de Compra {orden.id_orden_compra}",
    )
    elements = []
    styles = getSampleStyleSheet()

    azul_lumi = colors.HexColor('#233B6E')
    gris_borde = colors.HexColor('#D9DEE8')
    gris_claro = colors.HexColor('#F4F6FA')
    texto_gris = colors.HexColor('#4B5563')

    title_style = ParagraphStyle(
        'OcTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=azul_lumi,
        alignment=TA_RIGHT,
        spaceAfter=6,
    )
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        textColor=azul_lumi,
        spaceAfter=6,
    )
    normal_style = ParagraphStyle(
        'OcNormal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=texto_gris,
    )
    small_style = ParagraphStyle(
        'OcSmall',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        textColor=texto_gris,
    )

    def text(value):
        return escape(str(value or ''))

    def money(value):
        return f"${value:,.0f}".replace(",", ".")

    def footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setStrokeColor(gris_borde)
        canvas.line(doc_obj.leftMargin, 1.05 * cm, letter[0] - doc_obj.rightMargin, 1.05 * cm)
        canvas.setFont('Helvetica', 7)
        canvas.setFillColor(texto_gris)
        canvas.drawString(doc_obj.leftMargin, 0.65 * cm, f"Orden de Compra {orden.id_orden_compra}")
        canvas.drawRightString(letter[0] - doc_obj.rightMargin, 0.65 * cm, f"Pagina {doc_obj.page}")
        canvas.restoreState()

    header_table = Table([[
        Paragraph("<b>LUMI Servicios Ltda</b><br/>RUT: 84.900.312-4<br/>Los Andes 4322", normal_style),
        Paragraph(f"ORDEN DE COMPRA<br/><font size='13'>#{text(orden.id_orden_compra)}</font>", title_style),
    ]], colWidths=[8.5 * cm, 8.5 * cm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LINEBELOW', (0, 0), (-1, -1), 1.2, azul_lumi),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 14))

    info_table = Table([
        [
            Paragraph("DATOS DEL PROVEEDOR", section_style),
            Paragraph("DATOS DE LA ORDEN", section_style),
        ],
        [
            Paragraph(
                f"<b>Proveedor:</b> {text(proveedor.nombre)}<br/>"
                f"<b>Nombre legal:</b> {text(proveedor.nombre_legal)}<br/>"
                f"<b>RUT:</b> {text(proveedor.rut_empresa)}<br/>"
                f"<b>Direccion:</b> {text(proveedor.direccion)}<br/>"
                f"<b>Comuna / Region:</b> {text(proveedor.comuna)} / {text(proveedor.region)}<br/>"
                f"<b>Email:</b> {text(proveedor.email)}",
                normal_style,
            ),
            Paragraph(
                f"<b>Numero OC:</b> {text(orden.id_orden_compra)}<br/>"
                f"<b>Fecha emision:</b> {orden.fecha_emision.strftime('%d-%m-%Y') if orden.fecha_emision else ''}<br/>"
                f"<b>Estado:</b> {text(orden.estado.simbolo if orden.estado else '')}<br/>"
                f"<b>Solicitado por:</b> {text(orden.creado_por.username if orden.creado_por else 'N/A')}",
                normal_style,
            ),
        ],
    ], colWidths=[8.5 * cm, 8.5 * cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), gris_claro),
        ('BOX', (0, 0), (-1, -1), 0.7, gris_borde),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, gris_borde),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("DETALLE DE ITEMS", section_style))
    data = [["#", "ID Material", "Descripcion", "Cantidad", "Formato", "Precio Unit.", "Total"]]

    total_general = 0

    for linea in lineas:
        material = linea.id_material
        total_linea = linea.cantidad * linea.precio
        total_general += total_linea

        data.append([
            linea.posicion,
            Paragraph(text(material.id_material), small_style),
            Paragraph(text(material.nombre), small_style),
            linea.cantidad,
            f"{material.cantidad}{material.unidad_medida.simbolo}",
            money(linea.precio),
            money(total_linea),
        ])

    data.append(["", "", "", "", "", "TOTAL", money(total_general)])

    table = Table(
        data,
        colWidths=[0.8 * cm, 2.2 * cm, 5.3 * cm, 2.0 * cm, 2.0 * cm, 2.3 * cm, 2.4 * cm],
        repeatRows=1,
    )
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), azul_lumi),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 7),
        ('TOPPADDING', (0, 0), (-1, 0), 7),
        ('GRID', (0, 0), (-1, -2), 0.35, gris_borde),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 1), (-1, -1), 'TOP'),
        ('ALIGN', (0, 1), (0, -1), 'CENTER'),
        ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
        ('ALIGN', (5, 1), (-1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('SPAN', (0, -1), (4, -1)),
        ('BACKGROUND', (0, -1), (-1, -1), gris_claro),
        ('LINEABOVE', (0, -1), (-1, -1), 1, azul_lumi),
        ('FONTNAME', (5, -1), (-1, -1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (5, -1), (-1, -1), azul_lumi),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 18))

    nota_table = Table([[
        Paragraph("OBSERVACIONES", section_style),
        Paragraph(
            "Este documento formaliza la solicitud de compra indicada. "
            "Los valores se expresan en pesos chilenos y no incluyen condiciones adicionales que no hayan sido acordadas con el proveedor.",
            normal_style,
        ),
    ]], colWidths=[4.0 * cm, 13.0 * cm])
    nota_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.6, gris_borde),
        ('BACKGROUND', (0, 0), (0, 0), gris_claro),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(nota_table)

    doc.build(elements, onFirstPage=footer, onLaterPages=footer)

    return response


=======
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
@login_required
def detalle_orden_compra(request, pk):

    orden_compra = get_object_or_404(OrdenCompra, pk=pk)

    lineas_orden = PedidoOrdenCompra.objects.filter(id_orden_compra = orden_compra).order_by('posicion')

    context = {
        'orden_compra': orden_compra,
        'lineas_orden': lineas_orden,
        'is_detail': True,
        'recepcion_url_name':'compras:recepcion_form',
    }

    return render(request, 'compras/orden_compras_form.html', context)

@require_POST
def cambiar_estado_orden(request, pk):
    try:
        orden = get_object_or_404(OrdenCompra, pk=pk)

        data = json.loads(request.body) 
        simbolo = data.get('simbolo')

        estado = get_object_or_404(EstadoOrden, simbolo=simbolo)

        orden.estado = estado
        orden.save()

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    
def recepcion_form(request, oc_pk):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__compras'))['max_permission'] or 0
    
    if max_permission == 0:
        return redirect('dashboard')
    if max_permission < 2:
        return redirect('compras:lista_orden_compras')


    orden_compra = get_object_or_404(OrdenCompra, pk=oc_pk)

    lineas_orden = PedidoOrdenCompra.objects.filter(
        id_orden_compra = orden_compra
    ).exclude(
        cantidad__lte=models.F('cantidad_recibida')
    ).order_by('posicion')

    if not lineas_orden.exists():
        return redirect('compras:detalle_orden_compra', pk=oc_pk)
    
    for linea in lineas_orden:
        linea.cantidad_pendiente = linea.cantidad - linea.cantidad_recibida

    localizacion = LocalizacionInventario.objects.filter(estado__is_active=True).order_by('codigo')

    context = {
        'orden_compra': orden_compra,
        'lineas_orden': lineas_orden,
        'localizacion': localizacion,
    }

    return render(request, 'compras/recepcion_form.html', context)

@csrf_exempt
@require_POST
@transaction.atomic
@login_required
def post_recepcion(request):

    try:
        data = json.loads(request.body)

        oc_pk = data.get('oc_pk')
        fecha_recepcion = data.get('fecha_recepcion')
        lineas_data = data.get('lines', [])

        if not lineas_data:
            return JsonResponse({'error': 'Debe recibir al menos 1 cantidad'}, status=400)
        
        orden_compra = get_object_or_404(OrdenCompra, pk=oc_pk)

        max_id_resultado = Recepcion.objects.aggregate(max_id=Max('id_recepcion'))
        ultima_id_str = max_id_resultado.get('max_id')
        next_gr_number = 1
        if ultima_id_str:
            try:
                next_gr_number = int(ultima_id_str) + 1
            except ValueError:
                next_gr_number = 1
        
        next_gr_id = str(next_gr_number).zfill(5)

        r_estado_completado = get_object_or_404(RecepcionEstado, simbolo='COMPLETADO')

        recepcion = Recepcion.objects.create(
            id_recepcion = next_gr_id,
            id_orden_compra = orden_compra,
            fecha_recepcion = fecha_recepcion,
            estado = r_estado_completado,
            creado_por = request.user
        )

        tipo_movimiento_comp = get_object_or_404(TipoMovimiento, simbolo='COMPRA')

        total_cantidad_orden = orden_compra.pedidoordencompra_set.aggregate(total=models.Sum('cantidad'))['total'] or 0
        total_recibido = orden_compra.pedidoordencompra_set.aggregate(total=models.Sum('cantidad_recibida'))['total'] or 0
        total_recibido_en_gr = 0

        estado_recibida = get_object_or_404(EstadoOrden, simbolo='RECIBIDA')
        estado_recibida_parcial= get_object_or_404(EstadoOrden, simbolo='RECIBIDA PARCIAL')
        estado_cerrada = get_object_or_404(EstadoOrden, simbolo='CERRADA')

        for i, linea_data in enumerate(lineas_data, start=1):
            linea_pk = linea_data['linea_pk']
            cantidad_recibida = int(linea_data['cantidad_recibida'])
            localizacion_pk = linea_data['localizacion_pk']

            oc_linea = get_object_or_404(PedidoOrdenCompra, pk=linea_pk)
            localizacion = get_object_or_404(LocalizacionInventario, pk=localizacion_pk)

            if cantidad_recibida <=0:
                continue
            
            disponible_para_recibir = oc_linea.cantidad - oc_linea.cantidad_recibida
            if cantidad_recibida > disponible_para_recibir:
                raise ValueError(f"{oc_linea.posicion} - {oc_linea.cantidad} - {oc_linea.cantidad_recibida} - {cantidad_recibida}")

            # REGISTRO EN INVENTARIO
            movimiento_inventario = MovimientosInventario.objects.create(
                id_movimiento_inventario = f"GR-{next_gr_id}-{i}",
                id_localizacion = localizacion,
                id_material = oc_linea.id_material,
                id_orden_compra = oc_linea.id_orden_compra,
                cantidad = cantidad_recibida,
                tipo_unidad = oc_linea.id_material.unidad_medida,
                tipo_movimiento = tipo_movimiento_comp,
                precio = oc_linea.id_material.precio,
                creado_por = request.user
            )

            # REGISTRO EN RECEPCION
            linea_gr_id = f"{next_gr_id}-{str(i).zfill(3)}"
            PedidoRecepcion.objects.create(
                id_pedido_recepcion = linea_gr_id,
                id_recepcion = recepcion,
                id_pedido_orden_compra = oc_linea,
                id_material = oc_linea.id_material,
                cantidad_recibida = cantidad_recibida,
                id_localizacion = localizacion, 
                movimiento_inventario = movimiento_inventario.id_movimiento_inventario,
                creado_por = request.user,
            )

            oc_linea.cantidad_recibida += cantidad_recibida
            oc_linea.save()

            total_recibido_en_gr += cantidad_recibida

        total_final_recibido = total_recibido + total_recibido_en_gr

        if total_final_recibido == total_cantidad_orden:
            orden_compra.estado = estado_recibida
        elif total_final_recibido > 0:
            orden_compra.estado = estado_recibida_parcial
        
        orden_compra.save()
        print(next_gr_id)

        response_data = {
            'success': True,
            'id_recepcion': next_gr_id,
            'redirect_url': orden_compra.get_absolute_url() if hasattr(orden_compra, 'get_absolute_url') else f'/compras/{oc_pk}/detalle/',    
        }
        return JsonResponse(response_data, status=200)
    
    except ValueError as e:
        return JsonResponse({'error':f'Error de validación: {str(e)}'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error':'Formato JSON inválido del requerimiento'}, status=400)
    except Exception as e:
        print(f"ERROR CRITICO: {e}")
        return JsonResponse({'error': f'Inesperado error en el servidor:{str(e)}'}, status=500)

def factura_compras_form(request, oc_pk):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__compras'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    if max_permission < 2:
        return redirect('compras:lista_orden_compras')

    orden_compra = get_object_or_404(OrdenCompra, pk=oc_pk)

    if orden_compra.estado.simbolo in ('RECHAZADA','CANCELADA','PAGADA'):
        messages.warning(request, f"La orden de compra {oc_pk} está pagada. No es posible crear una nueva factura")
        return redirect('compras:detalle_orden_compra', pk=oc_pk) 

    orden_lineas_qs = PedidoOrdenCompra.objects.filter(id_orden_compra=orden_compra).order_by('posicion')

    for line in orden_lineas_qs:
        line.cantidad_facturar = line.cantidad
        line.linea_total = line.cantidad_facturar * line.precio


    context = {
        'orden_compra': orden_compra,
        'lineas_orden': orden_lineas_qs,
        'monto_total': sum(line.cantidad * line.precio for line in orden_lineas_qs)
    }

    return render(request, 'compras/factura_compras_form.html', context)

def post_factura_compras(request):

    try:
 
        data = json.loads(request.body)

        oc_pk = data.get('oc_pk')
        fecha_vencimiento = data.get('fecha_vencimiento')
        fecha_factura = data.get('fecha_factura')
        lineas_data = data.get('lines', [])
        print(lineas_data)

        if not lineas_data or not fecha_vencimiento:
            return JsonResponse({'error': 'Faltan líneas o fecha de vencimiento'}, status=400)
        
        orden_compra = get_object_or_404(OrdenCompra, pk=oc_pk)
        if orden_compra.estado.simbolo in ['CANCELADA','RECHAZADA','PAGADA']:
            messages.warning(request, f"La orden de compra {oc_pk} está pagada. No es posible crear una nueva factura")
            return redirect('compras:detalle_orden_compra', pk=oc_pk) 
            
        proveedor = orden_compra.nombre_proveedor
        max_id_resultado = FacturaCompra.objects.aggregate(max_id=Max('id_factura'))
        ultima_id_str = max_id_resultado.get('max_id')
        next_numero_factura = (int(ultima_id_str)+1) if ultima_id_str and ultima_id_str.isdigit() else 1 
        next_factura_id = str(next_numero_factura).zfill(5)

        estado_factura_pendiente = get_object_or_404(FacturaEstado, simbolo='PAGADA')

        monto_total = 0
        lineas_factura = []
        for i, linea_data in enumerate(lineas_data, start=1):
            oc_linea = get_object_or_404(PedidoOrdenCompra, pk=linea_data['linea_pk'])
            cantidad_facturar = int(linea_data['cantidad_facturar'])

            if cantidad_facturar <= 0: continue

            linea_total = cantidad_facturar * oc_linea.precio
            monto_total += linea_total

            if monto_total == 0:
                return JsonResponse({'error': 'Monto total es cero. Chequea cantidades'}, status = 400)


            factura_compra = FacturaCompra.objects.create(
            id_factura = next_factura_id,
            id_orden_compra = orden_compra,
            fecha_factura = fecha_factura,
            fecha_vencimiento = fecha_vencimiento,
            monto_total =  monto_total,
            estado = estado_factura_pendiente,
            creado_por = request.user
            )


            linea_factura_id = f"{next_factura_id}-{str(i).zfill(3)}"
            linea_factura = PedidoFacturaCompra(
                id_pedido_factura = linea_factura_id,
                id_factura_compra = factura_compra,
                id_pedido_compra = oc_linea,
                precio = oc_linea.precio,
                cantidad_facturar = cantidad_facturar,
                creado_por = request.user
            )
            lineas_factura.append(linea_factura)

        for linea in lineas_factura:
            linea.id_factura = factura_compra
            linea.save()

        try:
            compra_cuenta = get_object_or_404(CuentaMain, codigo='1200')
            cuenta_banco = get_object_or_404(CuentaMain, codigo='1001')
        except Exception as e:
            raise ValueError(f"Cuenta requerida no encontrada. Error: {e}")
        
        id_grupo = factura_compra.id_factura

        # PARA DEBITO
        LibroDiario.objects.create(
            id_diario = f"FAC-D{id_grupo}",
            grupo_diario = id_grupo,
            referencia = f"FAC-{id_grupo}- Inventario/Compras (Pagado)",
            id_cuenta_main = compra_cuenta,
            credito = 0.0,
            debito = monto_total,
            creado_por = request.user,
        )

        # PARA CREDITO
        LibroDiario.objects.create(
            id_diario = f"FAC-C{id_grupo}",
            grupo_diario = id_grupo,
            referencia = f"FAC-{id_grupo}- Pagado desde el Banco",
            id_cuenta_main = compra_cuenta,
            credito = monto_total,
            debito = 0.0,
            creado_por = request.user,
        )

        estado_recibida = get_object_or_404(EstadoOrden, simbolo='RECIBIDA')
        estado_cerrado = get_object_or_404(EstadoOrden, simbolo='CERRADA')
        estado_pagada = get_object_or_404(EstadoOrden, simbolo='PAGADA')

        if orden_compra.estado.simbolo == estado_recibida.simbolo:
            orden_compra.estado = estado_cerrado
        else:
            orden_compra.estado = estado_pagada

        orden_compra.save()

        response_data = {
            'success': True,
            'id_factura': next_factura_id,
            'redirect_url': orden_compra.get_absolute_url() if hasattr(orden_compra, 'get_absolute_url') else f'/compras/{oc_pk}/detalle/',    
        }
        return JsonResponse(response_data, status=200)
    
    except ValueError as e:
        return JsonResponse({'error':f'Error de validación: {str(e)}'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'error':'Formato JSON inválido del requerimiento'}, status=400)
    except Exception as e:
        print(f"ERROR CRITICO: {e}")
<<<<<<< HEAD
        return JsonResponse({'error': f'Inesperado error en el servidor:{str(e)}'}, status=500)
=======
        return JsonResponse({'error': f'Inesperado error en el servidor:{str(e)}'}, status=500)
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
