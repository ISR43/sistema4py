from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from . import services
from .serializers import CalcularSerializer


class CalcularView(APIView):
    """POST /api/calcular/ - Cálculo principal de materiales."""

    def post(self, request):
        serializer = CalcularSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            resultado = services.calcular(
                medidas_input=data['medidas'],
                modo=data.get('modo', 'separate'),
                opciones=data.get('opciones') or {},
            )
        except ValueError as e:
            return Response({'error': str(e)},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(resultado, status=status.HTTP_200_OK)


class CalcularAgrupadoView(APIView):
    """POST /api/calcular/agrupado/ - Fuerza modo=grouped."""

    def post(self, request):
        data_in = dict(request.data)
        data_in['modo'] = 'grouped'
        serializer = CalcularSerializer(data=data_in)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            resultado = services.calcular(
                medidas_input=data['medidas'],
                modo='grouped',
                opciones=data.get('opciones') or {},
            )
        except ValueError as e:
            return Response({'error': str(e)},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(resultado, status=status.HTTP_200_OK)


class SistemasView(APIView):
    """GET /api/sistemas/ - Lista de sistemas Knauf válidos."""

    def get(self, request):
        return Response({
            'sistemas': services.catalogo_sistemas(),
            'alturas_maximas': {
                'Tabique Común': '3.00 m',
                'W111': '3.33 m',
                'W112': '3.99 m',
                'W115': '6.08 m',
                'W116': '9.90 m',
            },
        }, status=status.HTTP_200_OK)


class OpcionesView(APIView):
    """GET /api/opciones/ - Catálogo de opciones personalizables."""

    def get(self, request):
        return Response({
            'opciones': services.catalogo_opciones(),
            'defaults': services.DEFAULT_OPCIONES,
        }, status=status.HTTP_200_OK)
