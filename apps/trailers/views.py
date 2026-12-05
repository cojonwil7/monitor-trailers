from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from bson import ObjectId

from .serializers import (
    TrailerSerializer,
    ViajeSerializer,
    UbicacionGPSSerializer,
    ESTADOS_TRAILER
)

from .services import (
    registrar_trailer,
    listar_trailers,
    buscar_por_placa,
    actualizar_estado,
    registrar_viaje,
    listar_viajes,
    finalizar_viaje,
    registrar_ubicacion_gps,
    obtener_recorrido_por_placa,
    obtener_alertas_flota,
    coleccion
)


class TrailerListAPIView(APIView):

    def get(self, request):
        trailers = listar_trailers()
        return Response(trailers, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = TrailerSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data
        placa = datos["placa"].strip().upper()
        datos["placa"] = placa

        existente = buscar_por_placa(placa)
        if existente:
            return Response(
                {"error": "La placa ya está registrada"},
                status=status.HTTP_409_CONFLICT
            )

        trailer = registrar_trailer(datos)
        return Response(trailer, status=status.HTTP_201_CREATED)


class TrailerDetailAPIView(APIView):

    def get(self, request, placa):
        trailer = buscar_por_placa(placa)
        if not trailer:
            return Response(
                {"error": "Trailer no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(trailer, status=status.HTTP_200_OK)

    def put(self, request, placa):
        trailer = buscar_por_placa(placa)
        if not trailer:
            return Response(
                {"error": "Trailer no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = TrailerSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data
        nueva_placa = datos["placa"].strip().upper()
        datos["placa"] = nueva_placa

        otra_placa = buscar_por_placa(nueva_placa)
        if otra_placa and otra_placa["_id"] != trailer["_id"]:
            return Response(
                {"error": "La placa ya pertenece a otro trailer"},
                status=status.HTTP_409_CONFLICT
            )

        try:
            trailer_id = ObjectId(trailer["_id"])
        except Exception:
            return Response(
                {"error": "Identificador del trailer no válido"},
                status=status.HTTP_400_BAD_REQUEST
            )

        resultado = coleccion.update_one(
            {"_id": trailer_id, "activo": True},
            {"$set": datos}
        )

        if resultado.matched_count == 0:
            return Response(
                {"error": "No se encontró el trailer en MongoDB"},
                status=status.HTTP_404_NOT_FOUND
            )

        trailer_actualizado = buscar_por_placa(nueva_placa)
        return Response(
            {
                "mensaje": "Trailer actualizado correctamente",
                "trailer": trailer_actualizado
            },
            status=status.HTTP_200_OK
        )


class TrailerEstadoAPIView(APIView):

    def patch(self, request, placa):
        nuevo_estado = request.data.get("estado_actual")

        if nuevo_estado not in ESTADOS_TRAILER:
            return Response(
                {"error": "Estado no válido"},
                status=status.HTTP_400_BAD_REQUEST
            )

        actualizado = actualizar_estado(placa, nuevo_estado)
        if not actualizado:
            return Response(
                {"error": "Trailer no encontrado o sin cambios"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {"mensaje": "Estado actualizado correctamente"},
            status=status.HTTP_200_OK
        )


class ViajeListCreateAPIView(APIView):

    def get(self, request):
        placa = request.query_params.get("placa")
        viajes = listar_viajes(placa)
        return Response(viajes, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ViajeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        datos = serializer.validated_data
        trailer = buscar_por_placa(datos["placa"])

        if not trailer:
            return Response(
                {"error": "El trailer no existe o está inactivo"},
                status=status.HTTP_404_NOT_FOUND
            )

        viaje = registrar_viaje(datos)
        return Response(viaje, status=status.HTTP_201_CREATED)


class ViajeFinalizarAPIView(APIView):

    def patch(self, request, viaje_id):
        finalizado = finalizar_viaje(viaje_id)
        if not finalizado:
            return Response(
                {"error": "Viaje no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(
            {"mensaje": "Viaje finalizado correctamente"},
            status=status.HTTP_200_OK
        )


class UbicacionGPSAPIView(APIView):

    def post(self, request):
        serializer = UbicacionGPSSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        registro = registrar_ubicacion_gps(serializer.validated_data)
        if not registro:
            return Response(
                {"error": "Trailer no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(registro, status=status.HTTP_201_CREATED)


class TrailerRecorridoAPIView(APIView):

    def get(self, request, placa):
        trailer = buscar_por_placa(placa)
        if not trailer:
            return Response(
                {"error": "Trailer no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        recorrido = obtener_recorrido_por_placa(placa)
        return Response(recorrido, status=status.HTTP_200_OK)


class FlotaAlertasAPIView(APIView):

    def get(self, request):
        alertas = obtener_alertas_flota()
        return Response(alertas, status=status.HTTP_200_OK)
