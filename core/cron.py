from django.utils import timezone
from datetime import timedelta
from .models import Incidencia, Bitacora
from .utils import sla_info
from .services import notificar_responsable, notificar_supervisor

def revisar_sla():
    ahora = timezone.now()

    incidencias = Incidencia.objects.filter(
        estado__in=['NUEVO', 'PROCESO']
    )

    for inc in incidencias:
        info = sla_info(inc)

        # 1) Recordatorio al 50% si sigue NUEVO
        if (
            inc.estado == 'NUEVO'
            and not inc.recordatorio_enviado
            and info['porcentaje'] >= 50
        ):
            notificar_responsable(inc, tipo='recordatorio')
            inc.recordatorio_enviado = True
            inc.save()

            Bitacora.objects.create(
                incidencia=inc,
                accion='Recordatorio 50% SLA enviado',
                estado_nuevo=inc.estado
            )

        # 2) Escalamiento si venció y sigue EN PROCESO
        if (
            inc.estado == 'PROCESO'
            and not inc.escalado
            and info['restante'].total_seconds() <= 0
        ):
            notificar_supervisor(inc)
            inc.escalado = True
            inc.save()

            Bitacora.objects.create(
                incidencia=inc,
                accion='Incidencia escalada por vencimiento de SLA',
                estado_nuevo=inc.estado
            )
