from django import forms
from .models import Cliente

class ClienteForm(forms.ModelForm):

    class Meta:
        model = Cliente
        fields = ['id_cliente','nombre','rut_cliente','region','comuna','direccion','telefono','telefono2','email','email2',
                  'canal_compra','condiciones_pago','metodo_pago','estado']
        
class CargarCsvForm(forms.Form):

    csv_file=forms.FileField(
        label='Archivo CSV proveedores',
        help_text='El archivo debe tener headers que hagan match con el modelo'
    )