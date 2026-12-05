import requests
from services.mongo import db

HOST = "127.0.0.1"
PUERTO = "8000"
BASE_URL = f"http://{HOST}:{PUERTO}/api/trailers"

# 0. Poblar catálogo de países en MongoDB
paises_catalogo = [
    {"codigo": "GT", "nombre": "Guatemala", "region": "Centroamérica"},
    {"codigo": "SV", "nombre": "El Salvador", "region": "Centroamérica"},
    {"codigo": "HN", "nombre": "Honduras", "region": "Centroamérica"},
    {"codigo": "NI", "nombre": "Nicaragua", "region": "Centroamérica"},
    {"codigo": "CR", "nombre": "Costa Rica", "region": "Centroamérica"},
    {"codigo": "PA", "nombre": "Panamá", "region": "Centroamérica"},
    {"codigo": "MX", "nombre": "México", "region": "Norteamérica"}
]
for p in paises_catalogo:
    db["paises"].update_one({"codigo": p["codigo"]}, {"$set": p}, upsert=True)

# 1. Registrar 8 trailers en distintos países
flota_inicial = [
    {"placa": "GT-101AAA", "pais_registro": "Guatemala", "tipo_trailer": "refrigerado", "capacidad": 25.0, "descripcion": "Furgón refrigerado"},
    {"placa": "GT-202BBB", "pais_registro": "Guatemala", "tipo_trailer": "contenedor", "capacidad": 28.0, "descripcion": "Portacontenedor 40 pies"},
    {"placa": "SV-303CCC", "pais_registro": "El Salvador", "tipo_trailer": "plataforma", "capacidad": 30.0, "descripcion": "Plataforma carga pesada"},
    {"placa": "HN-404DDD", "pais_registro": "Honduras", "tipo_trailer": "cisterna", "capacidad": 22.0, "descripcion": "Tanque acero inoxidable"},
    {"placa": "CR-505EEE", "pais_registro": "Costa Rica", "tipo_trailer": "refrigerado", "capacidad": 24.5, "descripcion": "Unidad exportación"},
    {"placa": "MX-606FFF", "pais_registro": "México", "tipo_trailer": "cama_baja", "capacidad": 35.0, "descripcion": "Lowboy maquinaria"},
    {"placa": "NI-707GGG", "pais_registro": "Nicaragua", "tipo_trailer": "contenedor", "capacidad": 26.0, "descripcion": "Furgón seco 53 pies"},
    {"placa": "PA-808HHH", "pais_registro": "Panamá", "tipo_trailer": "otro", "capacidad": 20.0, "descripcion": "Unidad multipropósito"}
]

print("--- 1. Registrando flota ---")
for t in flota_inicial:
    r = requests.post(f"{BASE_URL}/", json=t)
    print(t["placa"], "->", r.status_code)

# 2. Crear viajes internacionales
viajes = [
    {"placa": "GT-101AAA", "pais_origen": "Guatemala", "pais_destino": "Costa Rica", "ruta": "Corredor Pacífico CA-1", "fecha_estimada_llegada": "2026-12-08T18:00:00Z"},
    {"placa": "SV-303CCC", "pais_origen": "El Salvador", "pais_destino": "Guatemala", "ruta": "La Hachadura -> Palín", "fecha_estimada_llegada": "2026-12-06T12:00:00Z"},
    {"placa": "MX-606FFF", "pais_origen": "México", "pais_destino": "Guatemala", "ruta": "Ciudad Hidalgo -> Tecún Umán", "fecha_estimada_llegada": "2026-12-07T15:00:00Z"},
    {"placa": "CR-505EEE", "pais_origen": "Costa Rica", "pais_destino": "Nicaragua", "ruta": "Peñas Blancas -> Managua", "fecha_estimada_llegada": "2026-12-06T20:00:00Z"}
]

print("\n--- 2. Creando viajes ---")
for v in viajes:
    r = requests.post(f"{BASE_URL}/viajes/", json=v)
    print(v["placa"], "->", r.status_code)

# 3. Enviar ubicaciones GPS (genera cruces de frontera y alertas)
ubicaciones = [
    {"placa": "GT-101AAA", "latitud": 13.6929, "longitud": -89.2182, "velocidad": 68.0},
    {"placa": "GT-202BBB", "latitud": 14.4050, "longitud": -90.6980, "velocidad": 0.0},
    {"placa": "SV-303CCC", "latitud": 13.9946, "longitud": -89.5597, "velocidad": 0.0},
    {"placa": "HN-404DDD", "latitud": 14.0723, "longitud": -87.1921, "velocidad": 0.0},
    {"placa": "CR-505EEE", "latitud": 12.1150, "longitud": -86.2362, "velocidad": 62.0},
    {"placa": "MX-606FFF", "latitud": 14.6780, "longitud": -92.1480, "velocidad": 55.0},
    {"placa": "NI-707GGG", "latitud": 12.4340, "longitud": -86.8780, "velocidad": 0.0},
    {"placa": "PA-808HHH", "latitud": 8.9824, "longitud": -79.5199, "velocidad": 0.0}
]

print("\n--- 3. Enviando GPS ---")
for u in ubicaciones:
    r = requests.post(f"{BASE_URL}/telemetria/", json=u)
    print(u["placa"], "->", r.status_code)

# 4. Variar estados operativos
estados_extra = [
    ("GT-202BBB", "asignado"),
    ("HN-404DDD", "en_mantenimiento"),
    ("SV-303CCC", "detenido"),
    ("PA-808HHH", "en_servicio")
]

print("\n--- 4. Actualizando estados ---")
for placa, est in estados_extra:
    r = requests.patch(f"{BASE_URL}/{placa}/estado/", json={"estado_actual": est})
    print(placa, "->", est, r.status_code)

print("\n¡Base de datos poblada con las 8 colecciones!")
