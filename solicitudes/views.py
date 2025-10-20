from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Solicitud, Categoria, Comentario
from .forms import SolicitudForm, ComentarioForm
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods

@login_required
@require_http_methods(["GET"])
@csrf_protect
def lista_solicitudes(request):
    # Obtener parámetros de filtro
    estado_filter = request.GET.get('estado', '')
    categoria_filter = request.GET.get('categoria', '')
    search_query = request.GET.get('q', '')
    
    # Filtrar solicitudes del usuario actual
    solicitudes = Solicitud.objects.filter(creador=request.user)
    
    # Aplicar filtros
    if estado_filter:
        solicitudes = solicitudes.filter(estado=estado_filter)
    if categoria_filter:
        solicitudes = solicitudes.filter(categoria_id=categoria_filter)
    if search_query:
        solicitudes = solicitudes.filter(
            Q(titulo__icontains=search_query) | 
            Q(descripcion__icontains=search_query)
        )
    
    # Paginación
    paginator = Paginator(solicitudes, 10)  # 10 solicitudes por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Obtener categorías para el filtro
    categorias = Categoria.objects.all()
    
    # Guardar filtros en sesión
    request.session['filtros_solicitudes'] = {
        'estado': estado_filter,
        'categoria': categoria_filter,
        'search': search_query
    }
    
    context = {
        'page_obj': page_obj,
        'categorias': categorias,
        'estado_filter': estado_filter,
        'categoria_filter': categoria_filter,
        'search_query': search_query,
    }
    return render(request, 'solicitudes/lista_solicitudes.html', context)

@login_required
@require_http_methods(["GET", "POST"])
@csrf_protect
def crear_solicitud(request):
    if request.method == 'POST':
        form = SolicitudForm(request.POST)
        if form.is_valid():
            solicitud = form.save(commit=False)
            solicitud.creador = request.user
            solicitud.save()
            messages.success(request, '¡Solicitud creada exitosamente!')
            return redirect('solicitudes:lista_solicitudes')
    else:
        form = SolicitudForm()
    
    return render(request, 'solicitudes/crear_solicitud.html', {'form': form})

@login_required
@require_http_methods(["GET", "POST"])
@csrf_protect
def detalle_solicitud(request, pk):
    solicitud = get_object_or_404(Solicitud, pk=pk)
    
    if solicitud.creador != request.user:
        messages.error(request, 'No tienes permiso para ver esta solicitud.')
        return redirect('solicitudes:lista_solicitudes')
    
    if request.method == 'POST':
        comentario_form = ComentarioForm(request.POST)
        if comentario_form.is_valid():
            comentario = comentario_form.save(commit=False)
            comentario.solicitud = solicitud
            comentario.autor = request.user
            comentario.save()
            messages.success(request, 'Comentario agregado.')
            return redirect('solicitudes:detalle_solicitud', pk=pk)
    else:
        comentario_form = ComentarioForm()
    
    comentarios = solicitud.comentarios.all()
    
    context = {
        'solicitud': solicitud,
        'comentario_form': comentario_form,
        'comentarios': comentarios,
    }
    return render(request, 'solicitudes/detalle_solicitud.html', context)

@login_required
@require_http_methods(["GET", "POST"])
@csrf_protect
def editar_solicitud(request, pk):
    solicitud = get_object_or_404(Solicitud, pk=pk)
    
    if solicitud.creador != request.user:
        messages.error(request, 'No tienes permiso para editar esta solicitud.')
        return redirect('solicitudes:lista_solicitudes')
    
    if request.method == 'POST':
        form = SolicitudForm(request.POST, instance=solicitud)
        if form.is_valid():
            form.save()
            messages.success(request, 'Solicitud actualizada exitosamente.')
            return redirect('solicitudes:detalle_solicitud', pk=pk)
    else:
        form = SolicitudForm(instance=solicitud)
    
    return render(request, 'solicitudes/editar_solicitud.html', {'form': form, 'solicitud': solicitud})

@login_required
@require_http_methods(["POST"])
@csrf_protect
def cerrar_solicitud(request, pk):
    solicitud = get_object_or_404(Solicitud, pk=pk)
    
    if solicitud.creador != request.user:
        messages.error(request, 'No tienes permiso para cerrar esta solicitud.')
        return redirect('solicitudes:lista_solicitudes')
    
    if solicitud.estado != 'cerrada':
        solicitud.estado = 'cerrada'
        solicitud.save()
        messages.success(request, 'Solicitud cerrada exitosamente.')
    else:
        messages.warning(request, 'La solicitud ya estaba cerrada.')
    
    return redirect('solicitudes:lista_solicitudes')

@login_required
@require_http_methods(["GET", "POST"])
@csrf_protect
def eliminar_solicitud(request, pk):
    solicitud = get_object_or_404(Solicitud, pk=pk)
    
    if solicitud.creador != request.user:
        messages.error(request, 'No tienes permiso para eliminar esta solicitud.')
        return redirect('solicitudes:lista_solicitudes')
    
    if request.method == 'POST':
        solicitud.delete()
        messages.success(request, 'Solicitud eliminada exitosamente.')
        return redirect('solicitudes:lista_solicitudes')

    return render(request, 'solicitudes/eliminar_solicitud.html', {'solicitud': solicitud})
