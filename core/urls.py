from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_incidencias, name='lista_incidencias'),
    path('nueva/', views.crear_incidencia, name='crear_incidencia'),
    path('exportar/csv/', views.exportar_csv, name='exportar_csv'),
    path('estado/<int:id>/<str:estado>/', views.cambiar_estado, name='cambiar_estado'),
]
