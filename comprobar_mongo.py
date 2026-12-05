from pymongo import MongoClient

try:
    cliente = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    cliente.admin.command("ping")

    print("================================")
    print(" CONEXION EXITOSA A MONGODB")
    print("================================")

    base_datos = cliente["monitor_trailers"]

    print("Base de datos:", base_datos.name)

    cliente.close()

except Exception as error:
    print("ERROR DE CONEXION:")
    print(error)