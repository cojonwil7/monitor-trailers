from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def inicio(request):
    return JsonResponse({
        "proyecto": "Sistema de Monitoreo de Trailers",
        "estado": "Funcionando",
        "version": "1.0",
        "api": "/api/trailers/"
    })

urlpatterns = [
    path("", inicio, name="inicio"),
    path("admin/", admin.site.urls),
    path(
        "api/trailers/",
        include("apps.trailers.urls")
    ),
]