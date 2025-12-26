from django.conf import settings
from datetime import timedelta
from django.utils import timezone


def formatear_fecha_local(fecha, formato='%d/%m/%Y %H:%M'):
    """
    Convierte cualquier fecha aware (UTC) a la zona local y la formatea como string.
    """
    if not fecha:
        return ''
    return timezone.localtime(fecha).strftime(formato)


def obtener_sla(prioridad, modo='normal'):
    if modo == 'demo':
        mapping = {'ALTA': 1, 'MEDIA': 2, 'BAJA': 3}  # minutos
        return mapping.get(prioridad, 2)  # devolvemos minutos
    else:
        mapping = {'ALTA': 4, 'MEDIA': 24, 'BAJA': 72}  # horas
        return mapping.get(prioridad, 24)


def sla_info(inc):
    ahora = timezone.now()
    vencimiento = inc.fecha_creacion + timedelta(hours=inc.sla_horas)
    restante = vencimiento - ahora
    transcurrido = ahora - inc.fecha_creacion
    total = timedelta(hours=inc.sla_horas)

    porcentaje = transcurrido / total if total.total_seconds() > 0 else 0

    return {
        'vencimiento': vencimiento,
        'restante': restante,
        'porcentaje': porcentaje * 100
    }
