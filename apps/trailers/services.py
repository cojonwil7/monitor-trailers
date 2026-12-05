from services.mongo import db
from datetime import datetime, timezone, timedelta
from bson import ObjectId
from geopy.geocoders import Nominatim
import requests

coleccion = db["trailers"]
coleccion_flota = db["flota_actual"]
coleccion_eventos = db["eventos_estado"]
coleccion_viajes = db["viajes"]
coleccion_fronteras = db["cruces_frontera"]
coleccion_alertas = db["alertas"]
coleccion_paises = db["paises"]

if "ubicaciones" not in db.list_collection_names():
    db.create_collection(
        "ubicaciones",
        timeseries={
            "timeField": "timestamp",
            "metaField": "metadata",
            "granularity": "seconds"
        }
    )
coleccion_ubicaciones = db["ubicaciones"]

POWER_BI_PUSH_URL = ""
geolocator = Nominatim(user_agent="monitor_trailers_app")

def registrar_trailer(datos):
    placa = datos["placa"].strip().upper()
    ahora = datetime.now(timezone.utc)

    trailer = {
        "placa": placa,
        "pais_registro": datos["pais_registro"],
        "tipo_trailer": datos["tipo_trailer"],
        "capacidad": datos["capacidad"],
        "descripcion": datos.get("descripcion", ""),
        "estado_actual": "disponible",
        "ubicacion_actual": None,
        "pais_actual": datos["pais_registro"],
        "ultimo_reporte": ahora,
        "activo": True,
        "fecha_creacion": ahora
    }

    resultado = coleccion.insert_one(trailer)
    trailer["_id"] = str(resultado.inserted_id)

    coleccion_flota.update_one(
        {"placa": placa},
        {"$set": {
            "placa": placa,
            "tipo_trailer": datos["tipo_trailer"],
            "estado_actual": "disponible",
            "pais_actual": datos["pais_registro"],
            "latitud": None,
            "longitud": None,
            "velocidad": 0.0,
            "ultimo_reporte": ahora
        }},
        upsert=True
    )

    return trailer

def listar_trailers():
    trailers = list(coleccion.find({"activo": True}))
    for trailer in trailers:
        trailer["_id"] = str(trailer["_id"])
    return trailers

def buscar_por_placa(placa):
    placa_limpia = placa.strip().upper()
    trailer = coleccion.find_one({"placa": placa_limpia, "activo": True})

    if trailer:
        trailer["_id"] = str(trailer["_id"])
        trailer["eventos_estado"] = list(
            coleccion_eventos.find({"placa": placa_limpia}, {"_id": 0}).sort("fecha", -1)
        )
        trailer["viajes"] = list(
            coleccion_viajes.find({"placa": placa_limpia}, {"_id": 0}).sort("fecha_creacion", -1)
        )
        trailer["cruces_frontera"] = list(
            coleccion_fronteras.find({"placa": placa_limpia}, {"_id": 0}).sort("fecha_cruce", -1)
        )
        trailer["alertas"] = list(
            coleccion_alertas.find({"placa": placa_limpia}, {"_id": 0}).sort("fecha", -1)
        )

    return trailer

def actualizar_estado(placa, nuevo_estado):
    placa_limpia = placa.strip().upper()
    trailer_actual = coleccion.find_one({"placa": placa_limpia, "activo": True})
    estado_anterior = trailer_actual.get("estado_actual") if trailer_actual else None
    ahora = datetime.now(timezone.utc)

    resultado = coleccion.update_one(
        {"placa": placa_limpia, "activo": True},
        {"$set": {"estado_actual": nuevo_estado, "fecha_actualizacion": ahora}}
    )

    if resultado.modified_count > 0:
        coleccion_flota.update_one(
            {"placa": placa_limpia},
            {"$set": {"estado_actual": nuevo_estado, "ultimo_reporte": ahora}}
        )
        coleccion_eventos.insert_one({
            "placa": placa_limpia,
            "estado_anterior": estado_anterior,
            "estado_nuevo": nuevo_estado,
            "fecha": ahora
        })
        if nuevo_estado == "detenido":
            coleccion_alertas.insert_one({
                "placa": placa_limpia,
                "tipo_alerta": "TRAILER_DETENIDO",
                "descripcion": "Unidad reportada como detenida",
                "estado_alerta": "activa",
                "fecha": ahora
            })

    return resultado.modified_count > 0

def detectar_pais(lat, lon):
    try:
        ubicacion = geolocator.reverse((lat, lon), language="es", timeout=3)
        if ubicacion and "country" in ubicacion.raw.get("address", {}):
            return ubicacion.raw["address"]["country"]
    except Exception:
        pass

    if 13.7 <= lat <= 17.8 and -92.3 <= lon <= -88.2:
        return "Guatemala"
    elif 13.1 <= lat <= 14.45 and -90.15 <= lon <= -87.68:
        return "El Salvador"
    elif 12.9 <= lat <= 16.5 and -89.4 <= lon <= -83.1:
        return "Honduras"
    elif 10.7 <= lat <= 15.0 and -87.7 <= lon <= -82.5:
        return "Nicaragua"
    elif 8.0 <= lat <= 11.2 and -85.9 <= lon <= -82.5:
        return "Costa Rica"
    elif 7.2 <= lat <= 9.6 and -83.0 <= lon <= -77.1:
        return "Panamá"
    elif 14.5 <= lat <= 32.7 and -118.4 <= lon <= -86.7:
        return "México"

    return "En tránsito"

def registrar_viaje(datos):
    placa = datos["placa"].strip().upper()
    ahora = datetime.now(timezone.utc)
    pais_origen = datos["pais_origen"].strip()

    # Finalizar viajes previos activos de esta placa para evitar duplicados
    coleccion_viajes.update_many(
        {"placa": placa, "estado_viaje": "en_curso"},
        {"$set": {"estado_viaje": "finalizado", "fecha_llegada_real": ahora}}
    )

    viaje = {
        "placa": placa,
        "pais_origen": pais_origen,
        "pais_destino": datos["pais_destino"].strip(),
        "ruta": datos.get("ruta", ""),
        "fecha_salida": datos.get("fecha_salida") or ahora,
        "fecha_estimada_llegada": datos["fecha_estimada_llegada"],
        "fecha_llegada_real": None,
        "pais_actual": pais_origen,
        "estado_viaje": "en_curso",
        "fecha_creacion": ahora
    }

    resultado = coleccion_viajes.insert_one(viaje)
    viaje_id = str(resultado.inserted_id)
    viaje["_id"] = viaje_id

    coleccion_fronteras.insert_one({
        "viaje_id": viaje_id,
        "placa": placa,
        "pais_salida": pais_origen,
        "pais_entrada": pais_origen,
        "tipo_evento": "INICIO_VIAJE",
        "fecha_cruce": ahora
    })

    actualizar_estado(placa, "en_transito")
    coleccion.update_one({"placa": placa}, {"$set": {"pais_actual": pais_origen}})
    coleccion_flota.update_one({"placa": placa}, {"$set": {"pais_actual": pais_origen}})

    viaje["cruces_frontera"] = list(
        coleccion_fronteras.find({"viaje_id": viaje_id}, {"_id": 0}).sort("fecha_cruce", 1)
    )

    return viaje

def listar_viajes(placa=None):
    filtro = {"placa": placa.strip().upper()} if placa else dict()
    viajes = list(coleccion_viajes.find(filtro).sort("fecha_creacion", -1))
    for v in viajes:
        viaje_id = str(v["_id"])
        v["_id"] = viaje_id
        if "cruces_frontera" not in v:
            v["cruces_frontera"] = list(
                coleccion_fronteras.find({"viaje_id": viaje_id}, {"_id": 0}).sort("fecha_cruce", 1)
            )
    return viajes

def finalizar_viaje(viaje_id):
    try:
        oid = ObjectId(viaje_id)
    except Exception:
        return False

    viaje = coleccion_viajes.find_one({"_id": oid})
    if not viaje:
        return False

    ahora = datetime.now(timezone.utc)
    coleccion_viajes.update_one(
        {"_id": oid},
        {"$set": {"estado_viaje": "finalizado", "fecha_llegada_real": ahora}}
    )
    actualizar_estado(viaje["placa"], "disponible")
    return True

def registrar_ubicacion_gps(datos):
    placa = datos["placa"].strip().upper()
    lat = float(datos["latitud"])
    lon = float(datos["longitud"])
    velocidad = float(datos.get("velocidad", 0.0))
    ahora = datetime.now(timezone.utc)

    trailer = coleccion.find_one({"placa": placa, "activo": True})
    if not trailer:
        return None

    pais_detectado = detectar_pais(lat, lon)
    estado_actual = trailer.get("estado_actual", "en_transito")

    doc_timeseries = {
        "timestamp": ahora,
        "metadata": {
            "placa": placa,
            "pais": pais_detectado,
            "estado": estado_actual
        },
        "latitud": lat,
        "longitud": lon,
        "velocidad": velocidad
    }
    res = coleccion_ubicaciones.insert_one(doc_timeseries)

    coleccion.update_one(
        {"placa": placa, "activo": True},
        {"$set": {
            "ubicacion_actual": {"latitud": lat, "longitud": lon},
            "pais_actual": pais_detectado,
            "velocidad_actual": velocidad,
            "ultimo_reporte": ahora
        }}
    )
    coleccion_flota.update_one(
        {"placa": placa},
        {"$set": {
            "latitud": lat,
            "longitud": lon,
            "pais_actual": pais_detectado,
            "velocidad": velocidad,
            "estado_actual": estado_actual,
            "ultimo_reporte": ahora
        }},
        upsert=True
    )

    viaje_activo = coleccion_viajes.find_one({"placa": placa, "estado_viaje": "en_curso"})
    if viaje_activo and viaje_activo.get("pais_actual") != pais_detectado:
        pais_anterior = viaje_activo.get("pais_actual")
        coleccion_viajes.update_one(
            {"_id": viaje_activo["_id"]},
            {"$set": {"pais_actual": pais_detectado}}
        )
        coleccion_fronteras.insert_one({
            "viaje_id": str(viaje_activo["_id"]),
            "placa": placa,
            "pais_salida": pais_anterior,
            "pais_entrada": pais_detectado,
            "latitud": lat,
            "longitud": lon,
            "tipo_evento": "CRUCE_FRONTERA",
            "fecha_cruce": ahora
        })

    if estado_actual == "en_transito" and velocidad == 0:
        coleccion_alertas.insert_one({
            "placa": placa,
            "tipo_alerta": "DETENIDO_EN_RUTA",
            "pais": pais_detectado,
            "latitud": lat,
            "longitud": lon,
            "estado_alerta": "activa",
            "fecha": ahora
        })

    if POWER_BI_PUSH_URL:
        try:
            payload_pbi = [{
                "placa": placa,
                "latitud": lat,
                "longitud": lon,
                "pais": pais_detectado,
                "estado": estado_actual,
                "velocidad": velocidad,
                "timestamp": ahora.isoformat()
            }]
            requests.post(POWER_BI_PUSH_URL, json=payload_pbi, timeout=2)
        except requests.exceptions.RequestException:
            pass

    return {
        "_id": str(res.inserted_id),
        "placa": placa,
        "latitud": lat,
        "longitud": lon,
        "pais": pais_detectado,
        "velocidad": velocidad,
        "timestamp": ahora
    }

def obtener_recorrido_por_placa(placa):
    placa_limpia = placa.strip().upper()
    docs = list(coleccion_ubicaciones.find({"metadata.placa": placa_limpia}, {"_id": 0}).sort("timestamp", 1))
    resultado = list()
    for d in docs:
        meta = d.get("metadata", {})
        resultado.append({
            "placa": meta.get("placa"),
            "pais": meta.get("pais"),
            "estado": meta.get("estado"),
            "latitud": d.get("latitud"),
            "longitud": d.get("longitud"),
            "velocidad": d.get("velocidad"),
            "timestamp": d.get("timestamp")
        })
    return resultado

def obtener_alertas_flota(minutos_sin_reporte=15):
    limite = datetime.now(timezone.utc) - timedelta(minutes=minutos_sin_reporte)
    sin_senal = list(coleccion.find({
        "activo": True,
        "estado_actual": {"$in": ["en_transito", "en_servicio"]},
        "ultimo_reporte": {"$lt": limite}
    }))
    for t in sin_senal:
        existe = coleccion_alertas.find_one({
            "placa": t["placa"],
            "tipo_alerta": "SIN_ACTUALIZACION_GPS",
            "estado_alerta": "activa"
        })
        if not existe:
            coleccion_alertas.insert_one({
                "placa": t["placa"],
                "tipo_alerta": "SIN_ACTUALIZACION_GPS",
                "pais": t.get("pais_actual", "Desconocido"),
                "estado_alerta": "activa",
                "fecha": datetime.now(timezone.utc)
            })

    alertas = list(coleccion_alertas.find({"estado_alerta": "activa"}).sort("fecha", -1))
    for a in alertas:
        a["_id"] = str(a["_id"])
    return alertas
