from django.urls import path
from . import views

app_name = 'usuarios'  # ¡IMPORTANTE! Esto define el namespace

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('perfil/', views.perfil, name='perfil'),
]