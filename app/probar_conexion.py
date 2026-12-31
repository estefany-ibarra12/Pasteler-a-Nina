from app.repositorios.conexion import obtener_conexion


def probar_conexion():
    """Comprueba la conexión con la base de datos."""

    try:
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT current_database(), current_user;
                """)

                resultado = cursor.fetchone()

                print("¡Conexión exitosa!")
                print("Base de datos:", resultado[0])
                print("Usuario:", resultado[1])

    except Exception as error:
        print("No se pudo establecer la conexión.")
        print("Error:", error)


if __name__ == "__main__":
    probar_conexion()