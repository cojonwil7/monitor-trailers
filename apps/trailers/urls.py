from django.urls import path

from .views import (
    TrailerListAPIView,
    TrailerDetailAPIView,
    TrailerEstadoAPIView,
    ViajeListCreateAPIView,
    ViajeFinalizarAPIView,
    UbicacionGPSAPIView,
    TrailerRecorridoAPIView,
    FlotaAlertasAPIView
)

urlpatterns = [
    path(
        "",
        TrailerListAPIView.as_view(),
        name="trailers"
    ),

    path(
        "viajes/",
        ViajeListCreateAPIView.as_view(),
        name="trailer_viajes"
    ),

    path(
        "viajes/<str:viaje_id>/finalizar/",
        ViajeFinalizarAPIView.as_view(),
        name="viaje_finalizar"
    ),

    path(
        "telemetria/",
        UbicacionGPSAPIView.as_view(),
        name="trailer_telemetria"
    ),

    path(
        "alertas/",
        FlotaAlertasAPIView.as_view(),
        name="trailer_alertas"
    ),

    path(
        "<str:placa>/",
        TrailerDetailAPIView.as_view(),
        name="trailer_detalle"
    ),

    path(
        "<str:placa>/estado/",
        TrailerEstadoAPIView.as_view(),
        name="trailer_estado"
    ),

    path(
        "<str:placa>/recorrido/",
        TrailerRecorridoAPIView.as_view(),
        name="trailer_recorrido"
    ),
]
