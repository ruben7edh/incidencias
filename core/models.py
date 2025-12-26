from django.db import models


CATEGORIAS = [
    ('MEC', 'Mecánica'),
    ('ELE', 'Eléctrica'),
    ('SW', 'Software'),
]


class Responsable(models.Model):


    nombre = models.CharField(max_length=100)
    email = models.EmailField()
    categoria = models.CharField(max_length=3, choices=CATEGORIAS)

    def __str__(self):
        return f'{self.nombre} ({self.get_categoria_display()})'


class Incidencia(models.Model):

    PRIORIDADES = [
        ('ALTA', 'Alta'),
        ('MEDIA', 'Media'),
        ('BAJA', 'Baja'),
    ]

    ESTADOS = [
        ('NUEVO', 'Nuevo'),
        ('PROCESO', 'En proceso'),
        ('RESUELTO', 'Resuelto'),
        ('ESCALADO', 'Escalado'),
    ]

    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    categoria = models.CharField(max_length=3, choices=CATEGORIAS)
    prioridad = models.CharField(max_length=10, choices=PRIORIDADES)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='NUEVO')

    responsable = models.ForeignKey(
        Responsable,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='incidencias'
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_asignacion = models.DateTimeField(null=True, blank=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)

    sla_horas = models.IntegerField(default=24)
    recordatorio_enviado = models.BooleanField(default=False)
    escalado = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo
    
    class Meta:
        indexes = [
            models.Index(fields=['estado']),
            models.Index(fields=['categoria']),
            models.Index(fields=['prioridad']),
        ]


class Adjunto(models.Model):
    incidencia = models.ForeignKey(
        Incidencia,
        on_delete=models.CASCADE,
        related_name='adjuntos'
    )
    archivo = models.FileField(upload_to='adjuntos/')
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Adjunto #{self.incidencia.id} - {self.fecha:%d/%m/%Y %H:%M}'


class Bitacora(models.Model):
    incidencia = models.ForeignKey(
        Incidencia,
        on_delete=models.CASCADE,
        related_name='eventos'
    )
    accion = models.CharField(max_length=200)
    estado_anterior = models.CharField(max_length=20, null=True, blank=True)
    estado_nuevo = models.CharField(max_length=20, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    origen = models.CharField(max_length=50, default='sistema')

    # def __str__(self):
    #     return f'Incidencia #{self.incidencia.id} - {self.accion}'
    def __str__(self):
        return f'#{self.id} - {self.accion} - {self.fecha:%d/%m/%Y %H:%M}'
    # def __str__(self):
    #     return f'Inc {self.incidencia.id}: {self.estado_anterior} → {self.estado_nuevo}'
