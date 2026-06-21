from django import forms
from .models import Material

class MaterialForm(forms.ModelForm):

    class Meta:
        model = Material
        fields = ['id_material','nombre','marca','descripcion','precio','cantidad', 'unidad_medida', 'tipo_material',
            'estado']
        
    def clean_cantidad(self):
        cantidad = self.cleaned_data.get('cantidad')

        if cantidad == 0:
            raise forms.ValidationError("La cantidad no puede ser 0.")

        return cantidad

class CargarCsvForm(forms.Form):

    csv_file=forms.FileField(
        label='Archivo CSV materiales',
        help_text='El archivo debe tener headers que hagan match con el modelo'
    )