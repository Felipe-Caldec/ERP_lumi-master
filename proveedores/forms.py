from django import forms
from .models import Proveedor

class ProveedorForm(forms.ModelForm):

    class Meta:
        model = Proveedor
        fields = ['id_proveedor','nombre_legal','nombre','rut_empresa','region','comuna','direccion','telefono','telefono2','email','email2',
                  'nombre_contacto','cargo_contacto','categoria','condiciones_pago','metodo_pago','banco','tipo_cuenta','n_cuenta','estado']
        
class CargarCsvForm(forms.Form):

    csv_file=forms.FileField(
        label='Archivo CSV proveedores',
        help_text='El archivo debe tener headers que hagan match con el modelo'
    )