import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Obtenemos la ruta de la carpeta principal del proyecto.
RUTA_PROYECTO = Path(__file__).resolve().parents[2]

# Cargamos las variables de conexión del archivo .env.
load_dotenv(RUTA_PROYECTO / ".env")


def obtener_conexion():
    """Establece y devuelve una conexión con PostgreSQL."""

    host = os.getenv("DB_HOST")
    puerto = os.getenv("DB_PORT", "5432")
    base_datos = os.getenv("DB_NAME")
    usuario = os.getenv("DB_USER")
    contrasena = os.getenv("DB_PASSWORD")

    # Comprobamos que las variables necesarias existan.
    if not all([host, puerto, base_datos, usuario, contrasena]):
        raise RuntimeError(
            "Faltan variables de conexión en el archivo .env"
        )

    # Establecemos la conexión con PostgreSQL.
    conexion = psycopg.connect(
        host=host,
        port=int(puerto),
        dbname=base_datos,
        user=usuario,
        password=contrasena,
        connect_timeout=5
    )

    return conexion