from rest_framework import serializers


ESTADOS_TRAILER = [
    "disponible",
    "asignado",
    "en_servicio",
    "en_transito",
    "detenido",
    "en_mantenimiento",
    "fuera_de_servicio"
]


TIPOS_TRAILER = [
    "contenedor",
    "plataforma",
    "refrigerado",
    "cisterna",
    "cama_baja",
    "otro"
]


ESTADOS_VIAJE = [
    "programado",
    "en_curso",
    "detenido",
    "finalizado",
    "cancelado"
]


class TrailerSerializer(serializers.Serializer):

    placa = serializers.CharField(
        max_length=20
    )

    pais_registro = serializers.CharField(
        max_length=60
    )

    tipo_trailer = serializers.ChoiceField(
        choices=TIPOS_TRAILER
    )

    capacidad = serializers.FloatField(
        min_value=0.01
    )

    descripcion = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )

    estado_actual = serializers.ChoiceField(
        choices=ESTADOS_TRAILER,
        required=False,
        default="disponible"
    )

    ubicacion_actual = serializers.DictField(
        required=False,
        allow_null=True,
        default=None
    )

    ultimo_reporte = serializers.DateTimeField(
        required=False,
        allow_null=True,
        default=None
    )

    activo = serializers.BooleanField(
        required=False,
        default=True
    )

    def validate_placa(self, value):
        return value.strip().upper()

    def validate_pais_registro(self, value):
        return value.strip()


class ViajeSerializer(serializers.Serializer):

    placa = serializers.CharField(
        max_length=20
    )

    pais_origen = serializers.CharField(
        max_length=60
    )

    pais_destino = serializers.CharField(
        max_length=60
    )

    ruta = serializers.CharField(
        required=False,
        allow_blank=True,
        default=""
    )

    fecha_salida = serializers.DateTimeField(
        required=False,
        allow_null=True,
        default=None
    )

    fecha_estimada_llegada = serializers.DateTimeField()

    def validate_placa(self, value):
        return value.strip().upper()


class UbicacionGPSSerializer(serializers.Serializer):

    placa = serializers.CharField(
        max_length=20
    )

    latitud = serializers.FloatField(
        min_value=-90.0,
        max_value=90.0
    )

    longitud = serializers.FloatField(
        min_value=-180.0,
        max_value=180.0
    )

    velocidad = serializers.FloatField(
        required=False,
        min_value=0.0,
        default=0.0
    )

    def validate_placa(self, value):
        return value.strip().upper()
