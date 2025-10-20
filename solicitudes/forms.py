from django import forms
from django.core.exceptions import ValidationError
from .models import Solicitud, Comentario, Categoria

class SolicitudForm(forms.ModelForm):
    class Meta:
        model = Solicitud
        fields = ['titulo', 'descripcion', 'categoria', 'prioridad']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingresa el título de tu solicitud'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe detalladamente tu solicitud'}),
            'categoria': forms.Select(attrs={'class': 'form-control'}),
            'prioridad': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'titulo': 'Título',
            'descripcion': 'Descripción',
            'categoria': 'Categoría',
            'prioridad': 'Prioridad',
        }

    def clean_titulo(self):
        titulo = self.cleaned_data.get('titulo')
        if len(titulo) < 5:
            raise ValidationError('El título debe tener al menos 5 caracteres.')
        if len(titulo) > 200:
            raise ValidationError('El título no puede exceder los 200 caracteres.')
        return titulo

    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion')
        if len(descripcion) < 10:
            raise ValidationError('La descripción debe tener al menos 10 caracteres.')
        return descripcion

class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['cuerpo']
        widgets = {
            'cuerpo': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3, 
                'placeholder': 'Escribe tu comentario aquí...'
            }),
        }
        labels = {
            'cuerpo': 'Comentario',
        }

    def clean_cuerpo(self):
        cuerpo = self.cleaned_data.get('cuerpo')
        if len(cuerpo) < 2:
            raise ValidationError('El comentario debe tener al menos 2 caracteres.')
        if len(cuerpo) > 1000:
            raise ValidationError('El comentario no puede exceder los 1000 caracteres.')
        return cuerpo