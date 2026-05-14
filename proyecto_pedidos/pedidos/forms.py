from django import forms
from django.forms import BaseModelFormSet, modelformset_factory
from .models import Cliente, DetallePedido, Pedido, Producto


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'correo', 'direccion', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
        }
        error_messages = {
            'nombre': {'required': 'El nombre es obligatorio.'},
            'correo': {
                'required': 'El correo es obligatorio.',
                'invalid': 'Ingresa un correo valido.',
                'unique': 'Ya existe un cliente con ese correo.',
            },
            'direccion': {'required': 'La direccion es obligatoria.'},
            'telefono': {'required': 'El telefono es obligatorio.'},
        }


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'precio', 'stock']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.001', 'min': 0}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }
        error_messages = {
            'nombre': {'required': 'El nombre es obligatorio.'},
            'precio': {
                'required': 'El precio es obligatorio.',
                'invalid': 'Ingresa un precio valido.',
                'max_digits': 'El precio es demasiado grande.',
                'max_whole_digits': 'El precio tiene demasiados digitos enteros.',
            },
            'stock': {
                'required': 'El stock es obligatorio.',
                'invalid': 'Ingresa un stock valido.',
            },
        }


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['cliente', 'fecha', 'estado']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }
        error_messages = {
            'cliente': {'required': 'El cliente es obligatorio.'},
            'fecha': {
                'required': 'La fecha es obligatoria.',
                'invalid': 'Ingresa una fecha valida.',
            },
            'estado': {'required': 'El estado es obligatorio.'},
        }


class DetallePedidoForm(forms.ModelForm):
    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }
        error_messages = {
            'producto': {'required': 'Selecciona un producto.'},
            'cantidad': {
                'required': 'La cantidad es obligatoria.',
                'invalid': 'Ingresa una cantidad valida.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['producto'].queryset = Producto.objects.all().order_by(
            'nombre')


class BaseDetallePedidoFormSet(BaseModelFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        activos = 0
        for form in self.forms:
            if not hasattr(form, 'cleaned_data'):
                continue
            if form.cleaned_data.get('DELETE'):
                continue
            if form.cleaned_data.get('producto') and form.cleaned_data.get('cantidad'):
                activos += 1

        if activos == 0:
            raise forms.ValidationError(
                'Debes agregar al menos un producto al pedido.')


DetallePedidoFormSet = modelformset_factory(
    DetallePedido,
    form=DetallePedidoForm,
    formset=BaseDetallePedidoFormSet,
    extra=3,
    can_delete=False,
)


class LoginForm(forms.Form):
    username = forms.CharField(max_length=100, label='usuario',
                               widget=forms.TextInput(attrs={'class': "form-control"}))

    password = forms.CharField(max_length=100, label='Contraseña',
                               widget=forms.PasswordInput(attrs={'class': "form-control"}))
