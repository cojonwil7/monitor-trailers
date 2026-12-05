from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

MONGO_URI = "mongodb://localhost:27017/"

cliente = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = cliente["monitor_trailers"]

def verificar_conexion():
    try:
        cliente.admin.command("ping")
        return True
    except ServerSelectionTimeoutError:
        return False