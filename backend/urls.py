from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('api/', include('calculadora.urls')),
    path('', TemplateView.as_view(template_name='test.html'), name='test'),
]
