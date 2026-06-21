from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Cliente
from .forms import ClienteForm, CargarCsvForm
from django.http import HttpResponse
import csv
import re
import io
from django.core.paginator import Paginator
from django.db import models
from users.models import UserRole
from django.contrib import messages

<<<<<<< HEAD

def _normalizar_header_csv(header):
    return header.strip().lower().replace(" ", "_")

=======
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
@login_required
def lista_clientes(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__clientes'))['max_permission'] or 0

    if max_permission == 0:
        return redirect('dashboard')
    
    cliente_list = Cliente.objects.all()

    id_cliente = request.GET.get('id_cliente')
    nombre = request.GET.get('nombre')
    rut_cliente = request.GET.get('rut_cliente')
    comuna = request.GET.get('comuna')
    estado = request.GET.get('estado')

    ordenar = request.GET.get('ordenar','nombre')
    direccion = request.GET.get('dir','asc')

    campos_validos = ['nombre','id_cliente']

    if ordenar in campos_validos:
        if direccion == 'desc':
            cliente_list = cliente_list.order_by(f'-{ordenar}')
        else:
            cliente_list = cliente_list.order_by(ordenar)

    if id_cliente:
        cliente_list = cliente_list.filter(id_cliente__icontains = id_cliente)
    if nombre:
        cliente_list = cliente_list.filter(nombre__icontains = nombre)
    if rut_cliente:
        cliente_list = cliente_list.filter(rut_cliente__icontains = rut_cliente)
    if comuna:
        cliente_list = cliente_list.filter(comuna__icontains = comuna)    

    if estado != '':
        if estado == 'Activo':
            cliente_list = cliente_list.filter(estado='Activo')
        elif estado == 'Inactivo':
            cliente_list = cliente_list.filter(estado='Inactivo')


    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type = 'text/csv')
        response['Content-Disposition'] = 'attachment; filename="clientes.csv"'

        response.write('\ufeff'.encode('utf-8'))
        writer = csv.writer(response)

        writer.writerow(['ID cliente','Nombre','Rut cliente','Region','Comuna','Direccion','Telefono','Telefono2','Email','Email2',
<<<<<<< HEAD
                         'Canal compra','Condiciones pago','Metodo pago','Estado',
=======
                         'Canal compra','Condiciones pago','Metodo pago','Estado'
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
                         'Creador por','Creado el','Modificado el'])

        for cliente in cliente_list:
            writer.writerow([
                cliente.id_cliente,
                cliente.nombre,
                cliente.rut_cliente,
                cliente.region,
                cliente.comuna,
                cliente.direccion,
                cliente.telefono,
                cliente.telefono2,
                cliente.email,
                cliente.email2,
                cliente.canal_compra,
                cliente.condiciones_pago,
                cliente.metodo_pago,
                cliente.estado,
                cliente.creado_por.username if cliente.creado_por else 'N/A',
                cliente.creado_el.strftime('%Y-%m-%d %H:%M:%S'),
                cliente.modificado_el.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response

    paginator = Paginator(cliente_list,10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context ={
        'page_obj': page_obj,
        'cliente_list': cliente_list,
        'ordenar_actual': ordenar,
        'direccion_actual': direccion
    }

    return render(request, 'clientes/lista_clientes.html', context)

@login_required
def crear_cliente(request):

    max_permission = UserRole.objects.filter(user_id = request.user).aggregate(max_permission=models.Max('role__clientes'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('clientes')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():

            cliente = form.save(commit=False)
            cliente.creado_por = request.user
            cliente.save()

            return redirect('clientes:crear_clientes')
    else:
        form = ClienteForm()

    return render(request, 'clientes/cliente_form.html', {'form':form})

@login_required
def cliente_edit(request,pk):

    cliente = get_object_or_404(Cliente, pk=pk)

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__clientes'))['max_permission'] or 0

    if max_permission == 1:
        return redirect('clientes')
    if max_permission == 0:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            return redirect('clientes:lista_clientes')
    else:
        form = ClienteForm(instance=cliente)

    context = {
        'form': form,
        'cliente':cliente,
    }

    return render(request, 'clientes/cliente_form.html', context)
    
@login_required
def cliente_delete(request, pk):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__clientes'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('clientes:lista_clientes')
    
    material = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        material.delete()
        return redirect('clientes:lista_clientes')
    
    return redirect('clientes:lista_clientes')

@login_required
def crear_bulk_clientes(request):

    max_permission = UserRole.objects.filter(user_id=request.user).aggregate(max_permission=models.Max('role__clientes'))['max_permission'] or 0

    if max_permission < 2:
        return redirect('clientes:lista_clientes')
    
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
                    return render(request, 'clientes/cargar_bulk_clientes.html', {'form':form})

<<<<<<< HEAD
            # DETECTA AUTOMATICAMENTE EL SEPARADOR
            try:
                delimiter = csv.Sniffer().sniff(data_set[:1024], delimiters=",;").delimiter
            except csv.Error:
                delimiter = ";" if ";" in data_set[:1024] else ","

            io_string = io.StringIO(data_set) # cargar los datos en memoria
            reader = csv.DictReader(io_string, delimiter=delimiter) # EN CHILE CSV SUELE SEPARAR CON ;
=======
            # DETECTA AUTOMATICAMENTE EL SEPARADO
            """sniffer = csv.Sniffer()
            dialect = sniffer.sniff(data_set[:1024])"""

            io_string = io.StringIO(data_set) # cargar los datos en memoria
            reader = csv.DictReader(io_string, delimiter=",") # EN CHILE CSV SEPARA CON ; Y NO CON ,
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247

            if reader.fieldnames: # elimina caracteres invisibles
                if reader.fieldnames[0].startswith('\ufeff'):
                    reader.fieldnames[0] = reader.fieldnames[0].lstrip('\ufeff')
                    
<<<<<<< HEAD
                cleaned_fieldnames = [_normalizar_header_csv(key) for key in reader.fieldnames]
                reader.fieldnames = cleaned_fieldnames
=======
                cleaned_fielnames = [key.strip().lower() for key in reader.fieldnames]
                reader.fieldnames = cleaned_fielnames
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
                
            successful_records = []
            error_records = []
            suppliers_to_create = []

            for i, row in enumerate(reader):

                row_number = i + 2
                form_data = {}

<<<<<<< HEAD
                if not any(row.values()):
                    continue

=======
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
                for key,value in row.items():
                    cleaned_value = value.strip() if isinstance(value,str) else value
                    form_data[key] = cleaned_value
                    
                form = ClienteForm(form_data)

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
                Cliente.objects.bulk_create(suppliers_to_create)
                
            messages.success(request, f'Proceso finalizado. {len(successful_records)} clientes han sido creados')

            context = {
                'form': form,
                'successful_count': len(successful_records), 
                'error_count': len(error_records),
                'total_rows': len(successful_records) + len(error_records),
                'error_records': error_records,
                'successful_records': successful_records,
                'report_generated': True
            }

            return render(request, 'clientes/cargar_bulk_clientes.html', context)
        return render(request, 'clientes/cargar_bulk_clientes.html', {'form':form})
    
    else:
        form= CargarCsvForm()
        return render(request,'clientes/cargar_bulk_clientes.html', {'form':form})

@login_required
def descargar_template_clientes(request):

    header_fields = ['id_cliente','nombre','rut_cliente','region','comuna','direccion','telefono','telefono2',
<<<<<<< HEAD
                     'email','email2','canal_compra','condiciones_pago', 'metodo_pago','estado']
=======
                     'email','email2','canal_compra','condiciones_pago','metodo_pago','estado']
>>>>>>> 87faf0acea1e8ae84645730ee7bb189b4e6d4247
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="cliente_template.csv"'

    writer = csv.writer(response)
    writer.writerow(header_fields)

    return response
