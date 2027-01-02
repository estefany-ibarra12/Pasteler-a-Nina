from time import perf_counter

from app.repositorios.conexion import obtener_conexion


TAMANOS = [1000, 10000, 100000]
REPETICIONES = 30


class TablaHash:
    """Implementa una tabla hash mediante listas y manejo de colisiones."""

    def __init__(self, capacidad):
        if capacidad <= 0:
            raise ValueError("La capacidad debe ser positiva.")

        self.cubetas = [[] for _ in range(capacidad)]

    def _obtener_indice(self, clave):
        return hash(clave) % len(self.cubetas)

    def insertar(self, clave, valor):
        indice = self._obtener_indice(clave)
        cubeta = self.cubetas[indice]

        # Si la clave ya existe, actualizamos su valor.
        for posicion, elemento in enumerate(cubeta):
            clave_guardada = elemento[0]

            if clave_guardada == clave:
                cubeta[posicion] = (clave, valor)
                return

        # Si no existe, agregamos el nuevo elemento.
        # Las colisiones se almacenan en la misma cubeta.
        cubeta.append((clave, valor))

    def buscar(self, clave):
        indice = self._obtener_indice(clave)
        cubeta = self.cubetas[indice]

        for clave_guardada, valor in cubeta:
            if clave_guardada == clave:
                return valor

        return None


def obtener_pedidos():
    """Obtiene los pedidos reales almacenados en PostgreSQL."""

    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT
                    id_pedido,
                    nombre_cliente,
                    tematica,
                    id_receta,
                    fecha_entrega,
                    personas,
                    cantidad,
                    estado
                FROM pedido
                ORDER BY id_pedido;
            """)

            return cursor.fetchall()


def buscar_pedido_lista(pedidos, id_pedido):
    """Busca un pedido recorriendo una lista."""

    for pedido in pedidos:
        if pedido[0] == id_pedido:
            return pedido

    return None


def construir_tabla_hash(pedidos):
    """Construye una tabla hash con los pedidos de PostgreSQL."""

    capacidad = max(1, len(pedidos) // 2)
    tabla = TablaHash(capacidad)

    for pedido in pedidos:
        tabla.insertar(pedido[0], pedido)

    return tabla


def buscar_pedido_hash(tabla, id_pedido):
    """Busca un pedido utilizando nuestra tabla hash."""

    return tabla.buscar(id_pedido)


def generar_datos_prueba(pedidos, tamano):
    """Genera conjuntos de distintos tamaños a partir de pedidos reales."""

    datos = []

    for indice in range(tamano):
        pedido_original = pedidos[indice % len(pedidos)]

        registro = (indice + 1,) + tuple(pedido_original[1:])
        datos.append(registro)

    return datos


def medir_busqueda(funcion, estructura, id_pedido):
    """Calcula el tiempo promedio de búsqueda en milisegundos."""

    inicio = perf_counter()

    for _ in range(REPETICIONES):
        funcion(estructura, id_pedido)

    fin = perf_counter()

    tiempo_promedio = (
        (fin - inicio) / REPETICIONES
    ) * 1000

    return tiempo_promedio


def comprobar_colisiones():
    """Comprueba que la tabla maneje correctamente las colisiones."""

    tabla = TablaHash(1)

    tabla.insertar(1, "Primer pedido")
    tabla.insertar(2, "Segundo pedido")

    return (
        tabla.buscar(1) == "Primer pedido"
        and tabla.buscar(2) == "Segundo pedido"
    )


def ejecutar_benchmark():

    pedidos = obtener_pedidos()

    if not pedidos:
        print("No existen pedidos para realizar las pruebas.")
        return

    print("\nCOMPROBACIÓN CON DATOS REALES")

    tabla_real = construir_tabla_hash(pedidos)
    id_real = pedidos[-1][0]

    resultado_lista = buscar_pedido_lista(pedidos, id_real)
    resultado_hash = buscar_pedido_hash(tabla_real, id_real)

    print(f"Pedidos obtenidos de PostgreSQL: {len(pedidos)}")
    print(f"Búsqueda mediante lista: {resultado_lista is not None}")
    print(f"Búsqueda mediante tabla hash: {resultado_hash is not None}")
    print(f"Manejo de colisiones: {comprobar_colisiones()}")

    print("\nBENCHMARK DE BÚSQUEDA")
    print("Las mediciones se realizan en memoria.")
    print(f"Cada búsqueda se repite {REPETICIONES} veces.\n")

    print(
        f"{'Registros':>12} | "
        f"{'Lista O(n)':>15} | "
        f"{'Hash O(1)':>15} | "
        f"{'Construcción hash':>20}"
    )

    print("-" * 75)

    for tamano in TAMANOS:

        datos = generar_datos_prueba(pedidos, tamano)
        id_buscado = datos[-1][0]

        inicio = perf_counter()
        tabla_hash = construir_tabla_hash(datos)
        fin = perf_counter()

        tiempo_construccion = (fin - inicio) * 1000

        tiempo_lista = medir_busqueda(
            buscar_pedido_lista,
            datos,
            id_buscado
        )

        tiempo_hash = medir_busqueda(
            buscar_pedido_hash,
            tabla_hash,
            id_buscado
        )

        print(
            f"{tamano:>12} | "
            f"{tiempo_lista:>15.6f} | "
            f"{tiempo_hash:>15.6f} | "
            f"{tiempo_construccion:>20.6f}"
        )


if __name__ == "__main__":
    ejecutar_benchmark()
