from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Proveedor
from .forms import ProveedorForm, CargarCsvForm
from django.http import HttpResponse
import csv
import re
import io
from django.core.paginator import Paginator
from django.db import models
from users.models import UserRole
from django.contrib import messages

def lista_proveedores(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    
    proveedor_list = Proveedor.objects.all()

    id_proveedor = request.GET.get('id_proveedor')
    nombre = request.GET.get('nombre')
    nombre_legal = request.GET.get('nombre_legal')
    nombre_contacto = request.GET.get('nombre_contacto')
    comuna = request.GET.get('comuna')
    estado = request.GET.get('estado')

    ordenar = request.GET.get('ordenar','nombre')
    direccion = request.GET.get('dir','asc')

    campos_validos = ['nombre','id_proveedor','nombre_legal']

    if ordenar in campos_validos:
        if direccion == 'desc':
            proveedor_list = proveedor_list.order_by(f'-{ordenar}')
        else:
            proveedor_list = proveedor_list.order_by(ordenar)

    if id_proveedor:
        proveedor_list = proveedor_list.filter(id_proveedor__icontains = id_proveedor)
    if nombre:
        proveedor_list = proveedor_list.filter(nombre__icontains = nombre)
    if nombre_legal:
        proveedor_list = proveedor_list.filter(nombre_legal__icontains=nombre_legal)
    if nombre_contacto:
        proveedor_list = proveedor_list.filter(nombre_contacto__icontains=nombre_contacto)
    if comuna:
        proveedor_list = proveedor_list.filter(comuna__icontains = comuna)    

    if estado != '':
        if estado == 'Activo':
            proveedor_list = proveedor_list.filter(estado='Activo')
        elif estado == 'Inactivo':
            proveedor_list = proveedor_list.filter(estado='Inactivo')

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type = 'text/csv')
        response['Content-Disposition'] = 'attachment; filename="proveedores.csv"'

        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)

        writer.writerow(['ID proveedor','Nombre legal','Nombre','Rut empresa','Region','Comuna','Direccion','Telefono','Telefono2','Email','Email2',
                         'Nombre contacto','Cargo contacto','Categoria','Condiciones pago','Metodo pago','Banco', 'Tipo cuenta','N cuenta','Estado'
                         'Creador por','Creado el','Modificado el'])

        for proveedor in proveedor_list:
            writer.writerow([
                proveedor.id_proveedor,
                proveedor.nombre_legal,
                proveedor.nombre,
                proveedor.rut_empresa,
                proveedor.region,
                proveedor.comuna,
                proveedor.direccion,
                proveedor.telefono,
                proveedor.telefono2,
                proveedor.email,
                proveedor.email2,
                proveedor.nombre_contacto,
                proveedor.cargo_contacto,
                proveedor.categoria,
                proveedor.condiciones_pago,
                proveedor.metodo_pago,
                proveedor.banco,
                proveedor.tipo_cuenta,
                proveedor.n_cuenta,
                proveedor.estado,
                proveedor.creado_por.username if proveedor.creado_por else 'N/A',
                proveedor.creado_el.strftime('%Y-%m-%d %H:%M:%S'),
                proveedor.modificado_el.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response

    paginator = Paginator(proveedor_list,10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj':page_obj,
        'proveedor_list': proveedor_list,
        'ordenar_actual': ordenar,
        'direccion_actual': direccion
    }    

    return render(request, 'proveedores/lista_proveedores.html', context)


@login_required
def crear_proveedor(request):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('proveedores')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():

            proveedor = form.save(commit=False)
            proveedor.creado_por = request.user
            proveedor.save()

            return redirect('proveedores:crear_proveedores')
    else:
        form = ProveedorForm()

    return render(request, 'proveedores/proveedor_form.html', {'form':form})

@login_required
def proveedor_edit(request,pk):

    proveedor = get_object_or_404(Proveedor, pk=pk)

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('proveedores')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            return redirect('proveedores:lista_proveedores')
    else:
        form = ProveedorForm(instance=proveedor)

    context = {
        'form': form,
        'proveedor':proveedor,
    }

    return render(request, 'proveedores/proveedor_form.html', context)
    
@login_required
def proveedor_delete(request, pk):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('proveedores:lista_proveedores')
    
    material = get_object_or_404(Proveedor, pk=pk)

    if request.method == 'POST':
        material.delete()
        return redirect('proveedores:lista_proveedores')
    
    return redirect('proveedores:lista_proveedores')

@login_required
def crear_bulk_proveedores(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__proveedores'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('proveedores:lista_proveedores')
    
    if request.method == 'POST':
        form = CargarCsvForm(request.POST,request.FILES)

        if form.is_valid():
            csv_file = request.FILES['csv_file']

            try:
                data_set = csv_file.read().decode('UTF-8') # trata decodificar en utf-8
            except UnicodeDecodeError:
                try:
                    csv_file.seek(0)
                    data_set = csv_file.read().decode('ISO-8859-1') # sino trata con decodificar con esto
                except Exception as e:
                    return render(request, 'proveedores/cargar_bulk_proveedores.html', {'form':form})

            # DETECTA AUTOMATICAMENTE EL SEPARADO
            """sniffer = csv.Sniffer()
            dialect = sniffer.sniff(data_set[:1024])"""

            io_string = io.StringIO(data_set) # cargar los datos en memoria
            reader = csv.DictReader(io_string, delimiter=";") # EN CHILE CSV SEPARA CON ; Y NO CON ,

            if reader.fieldnames: # elimina caracteres invisibles
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                    
                cleaned_fielnames = [key.strip().lower().replace(' ','_') for key in reader.fieldnames]
                reader.fieldnames = cleaned_fielnames
                
            successful_records = []
            error_records = []
            suppliers_to_create = []

            for i, row in enumerate(reader):
                print(row)

                row_number = i + 2
                form_data = {}

                for key,value in row.items():

                    cleaned_value = value.strip() if isinstance(value,str) else value
                    form_data[key] = cleaned_value

                    
                form = ProveedorForm(form_data)
          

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
                Proveedor.objects.bulk_create(suppliers_to_create)
                
            messages.success(request, f'Proceso finalizado. {len(successful_records)} proveedores han sido creados')

            context = {
                'form': form,
                'successful_count': len(successful_records), 
                'error_count': len(error_records),
                'total_rows': len(successful_records) + len(error_records),
                'error_records': error_records,
                'successful_records': successful_records,
                'report_generated': True
            }

            return render(request, 'proveedores/cargar_bulk_proveedores.html', context)
        return render(request, 'proveedores/cargar_bulk_proveedores.html', {'form':form})
    
    else:
        form= CargarCsvForm()
        return render(request,'proveedores/cargar_bulk_proveedores.html', {'form':form})

@login_required
def descargar_template_proveedores(request):

    header_fields = ['id_proveedor','nombre_legal','nombre','rut_empresa','region','comuna','direccion','telefono','telefono2','email','email2',
                  'nombre_contacto','cargo_contacto','categoria','condiciones_pago','metodo_pago','banco','tipo_cuenta','n_cuenta','estado']
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="proveedor_template.csv"'

    writer = csv.writer(response)
    writer.writerow(header_fields)

    return response
