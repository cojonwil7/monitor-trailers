import time
import requests

HOST = "127.0.0.1"
PUERTO = "8000"
BASE_URL = f"http://{HOST}:{PUERTO}/api/trailers"
PLACA = "C456XYZ"

# 1. Crear un viaje internacional
viaje_data = {
    "placa": PLACA,
    "pais_origen": "Guatemala",
    "pais_destino": "Honduras",
    "ruta": "CA-1 -> Frontera La Hachadura -> San Salvador -> El Amatillo",
    "fecha_estimada_llegada": "2026-12-08T18:00:00Z"
}

res_viaje = requests.post(f"{BASE_URL}/viajes/", json=viaje_data)
print("Status viaje:", res_viaje.status_code)

if res_viaje.status_code == 201:
    print("Viaje creado:", res_viaje.json())
else:
    print("Error viaje:", res_viaje.text[:300])

# 2. Simular envío periódico de coordenadas GPS cruzando fronteras
puntos_ruta = [
    {"latitud": 14.4050, "longitud": -90.6980, "velocidad": 65.0},  # Palín, Guatemala
    {"latitud": 13.8580, "longitud": -90.1310, "velocidad": 50.0},  # Frontera Pedro de Alvarado (GT)
    {"latitud": 13.8350, "longitud": -90.1050, "velocidad": 45.0},  # Cruce a El Salvador
    {"latitud": 13.6929, "longitud": -89.2182, "velocidad": 70.0},  # San Salvador, El Salvador
    {"latitud": 13.6210, "longitud": -87.7250, "velocidad": 55.0},  # Frontera El Amatillo (Honduras)
    {"latitud": 14.0723, "longitud": -87.1921, "velocidad": 60.0},  # Tegucigalpa, Honduras
]

for punto in puntos_ruta:
    payload = {
        "placa": PLACA,
        "latitud": punto["latitud"],
        "longitud": punto["longitud"],
        "velocidad": punto["velocidad"]
    }
    r = requests.post(f"{BASE_URL}/telemetria/", json=payload)
    if r.status_code == 201:
        data = r.json()
        print(f"GPS OK -> País: {data.get('pais')} | Vel: {data.get('velocidad')} km/h")
    else:
        print(f"Error GPS ({r.status_code}):", r.text[:200])
    time.sleep(2)
