from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Material, TipoMaterial, Unidades, Estado
from .forms import MaterialForm, CargarCsvForm
from django.http import HttpResponse
import csv
import re
import io
from django.core.paginator import Paginator
from django.db import models
from users.models import UserRole
from django.contrib import messages

@login_required
def material_list(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__materiales'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    
    material_list = Material.objects.all()

    id_material = request.GET.get('id_material')
    nombre = request.GET.get('nombre')
    marca = request.GET.get('marca')
    tipo_material = request.GET.get('tipo_material')
    estado = request.GET.get('estado')

    ordenar = request.GET.get('ordenar','nombre')
    direccion = request.GET.get('dir','asc')

    campos_validos = ['nombre','id_material']

    if ordenar in campos_validos:
        if direccion == 'desc':
            material_list = material_list.order_by(f'-{ordenar}')
        else:
            material_list = material_list.order_by(ordenar)

    if id_material:
        material_list = material_list.filter(id_material__icontains = id_material)
    if nombre:
        material_list = material_list.filter(nombre__icontains = nombre)
    if marca:
        material_list = material_list.filter(marca__icontains = marca)

    # ESTO ES ASI PORQUE TIPO DE MATERIAL, UNIDAD  MEDIDA Y ESTADO SON FK
    if tipo_material:
        try:
            tipo_material_obj = TipoMaterial.objects.get(nombre__iexact=tipo_material)
            material_list = material_list.filter(tipo_material = tipo_material_obj)
        except TipoMaterial.DoesNotExist:
            material_list= material_list.none()
    if estado:
        try:
            estado_obj = Estado.objects.get(nombre__iexact=estado)
            material_list = material_list.filter(estado = estado_obj)
        except Estado.DoesNotExist:
            material_list= material_list.none()

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type = 'text/csv')
        response['Content-Disposition'] = 'attachment; filename="materiales.csv"'

        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)

        writer.writerow(['ID material','Nombre','Marca','Descripcion','Cantidad','Unidad medida','Tipo material','Estado','Creador por','Creado el','Modificado el'])

        for material in material_list:
            writer.writerow([
                material.id_material,
                material.nombre,
                material.marca,
                material.descripcion,
                material.cantidad,
                material.unidad_medida,
                material.tipo_material,
                material.estado,
                material.creado_por.username if material.creado_por else 'N/A',
                material.creado_el.strftime('%Y-%m-%d %H:%M:%S'),
                material.modificado_el.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response

    paginator = Paginator(material_list,10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    try:
        total_estados = Estado.objects.all().order_by('nombre')
    except NameError:
        total_estados = []
    try:
        total_tipo_material = TipoMaterial.objects.all().order_by('nombre')
    except NameError:
        total_tipo_material = [] 
    try:
        total_unidades = Unidades.objects.all().order_by('nombre')
    except NameError:
        total_unidades = []

    context = {
        'page_obj': page_obj,
        'total_estados': total_estados,
        'total_tipo_material': total_tipo_material,
        'total_unidades': total_unidades,
        'material_list': material_list,
        'ordenar_actual': ordenar,
        'direccion_actual': direccion


    }

    return render(request, 'materiales/lista_materiales.html', context)

@login_required
def crear_material(request):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__materiales'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('materiales')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = MaterialForm(request.POST)
        print("POST recibido:", request.POST)
        print("Errores del form:", form.errors)

        if form.is_valid():

            material = form.save(commit=False)
            material.creado_por = request.user
            material.save()

            return redirect('materiales:lista_materiales')
    else:
        form = MaterialForm()

    return render(request, 'materiales/material_form.html', {'form':form})

@login_required
def material_edit(request,pk):

    material = get_object_or_404(Material, pk=pk)

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__materiales'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('materiales')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('materiales:lista_materiales')
    else:
        form = MaterialForm(instance=material)

    context = {
        'form': form,
        'material':material,
    }

    return render(request, 'materiales/material_form.html', context)
    
@login_required
def material_delete(request, pk):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__materiales'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('materiales:lista_materiales')
    
    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        material.delete()
        return redirect('materiales:lista_materiales')
    
    return redirect('materiales:lista_materiales')


@login_required
def crear_bulk_materiales(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__materiales'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('materiales:lista_materiales')
    
    if request.method == 'POST':
        form = CargarCsvForm(request.POST,request.FILES)

        if form.is_valid():
            csv_file = request.FILES['csv_file']

            estado_map = {
            estado.nombre.strip().lower(): estado
            for estado in Estado.objects.all()
            }

            unidad_map = {}

            for unidad in Unidades.objects.all():
                unidad_map[unidad.nombre.strip().lower()] = unidad
                unidad_map[unidad.simbolo.strip().lower()] = unidad
                unidad_map[str(unidad).strip().lower()] = unidad
            
            tipo_material_map = {}

            for tipo_material in TipoMaterial.objects.all():
                tipo_material_map[tipo_material.nombre.strip().lower()] = tipo_material
                tipo_material_map[tipo_material.simbolo.strip().lower()] = tipo_material
                tipo_material_map[str(tipo_material).strip().lower()] = tipo_material

            try:
                data_set = csv_file.read().decode('UTF-8') # trata decodificar en utf-8
            except UnicodeDecodeError:
                try:
                    csv_file.seek(0)
                    data_set = csv_file.read().decode('ISO-8859-1') # sino trata con decodificar con esto
                except Exception as e:
                    return render(request, 'materiales/cargar_bulk_materiales.html', {'form':form})

            # DETECTA AUTOMATICAMENTE EL SEPARADO
            sniffer = csv.Sniffer()
            dialect = sniffer.sniff(data_set[:1024])

            io_string = io.StringIO(data_set) # cargar los datos en memoria
            reader = csv.DictReader(io_string, dialect= dialect) # EN CHILE CSV SEPARA CON ; Y NO CON ,

            if reader.fieldnames: # elimina caracteres invisibles
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                    
                    # REPLACE " " POR "_" PORQUE EL ENCABEZADO VIENE COMO UNIDAD MEDIDA
                cleaned_fielnames = [key.strip().lower().replace(" ", "_") for key in reader.fieldnames]
                reader.fieldnames = cleaned_fielnames
                
            successful_records = []
            error_records = []
            suppliers_to_create = []

            for i, row in enumerate(reader):

                row_number = i + 2
                form_data = {}

                for key,value in row.items():
                    cleaned_value = value.strip() if isinstance(value,str) else value
                    form_data[key] = cleaned_value

                unidad_valor = form_data.get('unidad_medida','').strip().lower()
                unidad_obj = unidad_map.get(unidad_valor)


                if unidad_obj:
                    form_data['unidad_medida'] = unidad_obj.pk
                else:
                    error_records.append({
                        'row': row_number,
                        'data': row,
                        'errors': {'unidad': f'Unidad "{unidad_valor}" no encontrado'}
                    })
                    continue

                tipo_material_valor = form_data.get('tipo_material','').strip().lower()
                tipo_material_obj = tipo_material_map.get(tipo_material_valor)

                if tipo_material_obj:
                    form_data['tipo_material'] = tipo_material_obj.pk
                else:
                    error_records.append({
                        'row': row_number,
                        'data': row,
                        'errors': {'tipo material': f'Tipo material "{tipo_material_valor}" no encontrado'}
                    })
                    continue

                estado_valor = form_data.get('estado','').strip().lower()
                estado_obj = estado_map.get(estado_valor)

                if estado_obj:
                    form_data['estado'] = estado_obj.pk
                else:
                    error_records.append({
                        'row': row_number,
                        'data': row,
                        'errors': {'estado': f'Estado "{estado_valor}" no encontrado'}
                    })
                    continue


                form = MaterialForm(form_data)

                if form.is_valid():
                    supplier = form.save(commit=False)
                    supplier.creado_por = request.user
                    suppliers_to_create.append(supplier)
                    successful_records.append({'row':row_number,'data':form_data})
                else:
                    errors = {
                        field:','.join(err) 
                        for field,err in form.errors.items()
                    }
                    error_records.append({
                        'row':row_number,
                        'data': form_data,
                        'errors': errors
                    })
            if suppliers_to_create:
                Material.objects.bulk_create(suppliers_to_create)
                
            messages.success(request, f'Proceso finalizado. {len(successful_records)} materiales han sido creados')

            context = {
                'form': form,
                'successful_count': len(successful_records), 
                'error_count': len(error_records),
                'total_rows': len(successful_records) + len(error_records),
                'error_records': error_records,
                'successful_records': successful_records,
                'report_generated': True
            }

            return render(request, 'materiales/cargar_bulk_materiales.html', context)
        return render(request, 'materiales/cargar_bulk_materiales.html', {'form':form})
    
    else:
        form= CargarCsvForm()
        return render(request,'materiales/cargar_bulk_materiales.html', {'form':form})

@login_required
def descargar_template_materiales(request):

    header_fields = ['id_material','nombre','marca','descripcion','cantidad','unidad_medida', 'tipo_material','estado']
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="material_template.csv"'

    writer = csv.writer(response)
    writer.writerow(header_fields)

    return response