# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
# from django.contrib.auth.decorators import login_required
from .forms import IncidenciaForm
from .models import Incidencia, Bitacora, Adjunto
from .utils import obtener_sla, formatear_fecha_local
from .services import asignar_responsable
import csv
from django.http import HttpResponse
from django.utils import timezone
from .utils import sla_info

# @login_required
def crear_incidencia(request):
    if request.method == 'POST':
        form = IncidenciaForm(request.POST, request.FILES)
        if form.is_valid():
            inc = form.save(commit=False)
            inc.sla_horas = obtener_sla(inc.prioridad)
            inc.save()

            # Adjuntos
            for f in request.FILES.getlist('adjuntos'):
                Adjunto.objects.create(
                    incidencia=inc,
                    archivo=f
                )

            asignar_responsable(inc)

            return redirect('lista_incidencias')
    else:
        form = IncidenciaForm()

    return render(request, 'core/crear.html', {'form': form})

# @login_required
def exportar_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="incidencias.csv"'
    writer = csv.writer(response)

    writer.writerow([
        'ID', 'Titulo', 'Categoria', 'Prioridad', 'Estado',
        'Responsable', 'Creado', 'Asignado', 'Resuelto'
    ])

    for i in Incidencia.objects.all():
        responsable = i.responsable.nombre if i.responsable else 'Sin asignar'
        fecha_creacion_str = formatear_fecha_local(i.fecha_creacion)
        fecha_asignacion_str = formatear_fecha_local(i.fecha_asignacion)
        fecha_resolucion_str = formatear_fecha_local(i.fecha_resolucion)
        writer.writerow([
            i.id,
            i.titulo,
            i.get_categoria_display(),
            i.get_prioridad_display(),
            i.get_estado_display(),
            responsable,
            fecha_creacion_str,
            fecha_asignacion_str,
            fecha_resolucion_str
            # i.fecha_creacion.strftime('%d/%m/%Y %H:%M') if i.fecha_creacion else '',
            # i.fecha_asignacion.strftime('%d/%m/%Y %H:%M') if i.fecha_asignacion else '',
            # i.fecha_resolucion.strftime('%d/%m/%Y %H:%M') if i.fecha_resolucion else '',
        ])

    return response

# @login_required
# def lista_incidencias(request):
#     incidencias = Incidencia.objects.all().order_by('-fecha_creacion')
#     return render(request, 'core/lista.html', {'incidencias': incidencias})

def lista_incidencias(request):
    incidencias = Incidencia.objects.all().order_by('-fecha_creacion')

    data = []
    for i in incidencias:
        info = sla_info(i)

        restante = info['restante']
        if restante.total_seconds() > 0:
            horas = restante.seconds // 3600
            minutos = (restante.seconds % 3600) // 60
            sla_txt = f"{horas}h {minutos}m"
        else:
            sla_txt = "VENCIDO"

        i.sla_restante_txt = sla_txt
        i.sla_porcentaje = round(info['porcentaje'], 1)
        data.append(i)

    return render(request, 'core/lista.html', {'incidencias': data})

# @login_required
def cambiar_estado(request, id, estado):
    inc = get_object_or_404(Incidencia, id=id)
    estado_anterior = inc.estado
    inc.estado = estado

    if estado == 'RESUELTO':
        inc.fecha_resolucion = timezone.now()

    inc.save()

    Bitacora.objects.create(
        incidencia=inc,
        accion='Cambio de estado manual',
        estado_anterior=estado_anterior,
        estado_nuevo=estado,
        # usuario=request.user
    )

    return redirect('lista_incidencias')
