from django.contrib import admin
from .models import Responsable, Incidencia, Adjunto, Bitacora

admin.site.register(Responsable)
admin.site.register(Incidencia)
admin.site.register(Adjunto)
admin.site.register(Bitacora)
