from rest_framework import serializers
from . import services


class PinturaSerializer(serializers.Serializer):
    linea = serializers.ChoiceField(
        choices=['premium', 'econove'], default='premium')


class OpcionesSerializer(serializers.Serializer):
    cinta = serializers.ChoiceField(
        choices=['papel', 'fibra'], required=False, default='papel')
    tarugo = serializers.ChoiceField(
        choices=services.OPCIONES_CATALOGO['tarugo'],
        required=False, default='1157')
    placa = serializers.ChoiceField(
        choices=services.OPCIONES_CATALOGO['placa'],
        required=False, default='std240')
    perf99 = serializers.BooleanField(required=False, default=False)
    aislacion = serializers.BooleanField(required=False, default=False)
    pintura = PinturaSerializer(required=False, allow_null=True, default=None)


class CalcularSerializer(serializers.Serializer):
    medidas = serializers.CharField(
        required=True,
        help_text='Medidas en metros. Ej: 8x3, 8*3, 8/3, o múltiples 8x3+5x2.6')
    modo = serializers.ChoiceField(
        choices=['separate', 'grouped'], required=False, default='separate')
    opciones = OpcionesSerializer(required=False)

    def validate_medidas(self, value):
        parsed = services.parsear_medidas(value)
        if not parsed:
            raise serializers.ValidationError(
                'No se reconocen medidas válidas. '
                'Formatos: 8x3, 8*3, 8/3, o múltiples 8x3+5x2.6 '
                '(cada lado entre 0 y 50 m).')
        return value

    def validate(self, attrs):
        # normalizar opciones con defaults
        attrs.setdefault('modo', 'separate')
        attrs.setdefault('opciones', {})
        return attrs
