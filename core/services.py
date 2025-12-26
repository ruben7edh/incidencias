from django.db.models import Count, Q
from django.utils import timezone
from .models import Responsable, Incidencia, Bitacora
from django.core.mail import send_mail
from django.conf import settings

SUPERVISOR_EMAIL = 'ruben7dh@gmail.com'  # para prueba


def asignar_responsable(incidencia):
    responsables = Responsable.objects.filter(
        categoria=incidencia.categoria
    ).annotate(
        abiertas=Count(
            'incidencias',
            filter=Q(incidencias__estado__in=['NUEVO', 'PROCESO'])
        )
    ).order_by('abiertas')

    if responsables.exists():
        resp = responsables.first()
        incidencia.responsable = resp
        incidencia.fecha_asignacion = timezone.now()
        incidencia.save()

        Bitacora.objects.create(
            incidencia=incidencia,
            accion=f'Asignación automática a {resp.nombre}',
            estado_nuevo=incidencia.estado
        )

        notificar_responsable(incidencia)  # correo


def notificar_responsable(incidencia, tipo='nueva'):
    if not incidencia.responsable:
        return

    if tipo == 'recordatorio':
        subject = f"Recordatorio SLA 50% - Incidencia #{incidencia.id}"
        mensaje = (
            f"La incidencia '{incidencia.titulo}' sigue en estado NUEVO "
            f"y ya alcanzó el 50% del SLA."
        )
    else:
        subject = f"Nueva incidencia asignada: #{incidencia.id}"
        mensaje = f"""
Hola {incidencia.responsable.nombre},

Se te ha asignado una nueva incidencia.

Título: {incidencia.titulo}
Categoría: {incidencia.get_categoria_display()}
Prioridad: {incidencia.get_prioridad_display()}
Estado: {incidencia.get_estado_display()}

Por favor ingresa al sistema para gestionarla.

Saludos,
Sistema de Incidencias
"""

    send_mail(
        subject,
        mensaje,
        settings.DEFAULT_FROM_EMAIL,
        ['ruben7dh@gmail.com'],  # prueba
        fail_silently=False
    )


def notificar_supervisor(incidencia):
    subject = f"ESCALAMIENTO: Incidencia #{incidencia.id} venció SLA"
    mensaje = f"""
La incidencia '{incidencia.titulo}' ha vencido su SLA y sigue EN PROCESO.

Responsable: {incidencia.responsable}
Prioridad: {incidencia.get_prioridad_display()}
"""

    send_mail(
        subject,
        mensaje,
        settings.DEFAULT_FROM_EMAIL,
        [SUPERVISOR_EMAIL],
        fail_silently=False
    )
