from django.urls import path
from .views import (
    CalcularView, CalcularAgrupadoView, SistemasView, OpcionesView,
)

urlpatterns = [
    path('calcular/', CalcularView.as_view(), name='calcular'),
    path('calcular/agrupado/', CalcularAgrupadoView.as_view(),
         name='calcular_agrupado'),
    path('sistemas/', SistemasView.as_view(), name='sistemas'),
    path('opciones/', OpcionesView.as_view(), name='opciones'),
]
