from datetime import date
from decimal import Decimal, InvalidOperation

from app.repositorios.insumo_repositorio_postgresql import (
    InsumoRepositorioPostgreSQL
)
from app.repositorios.pedido_repositorio_postgresql import (
    PedidoRepositorioPostgreSQL
)
from app.servicios.insumo_servicio import InsumoServicio
from app.servicios.pedido_servicio import PedidoServicio
from app.analitica.reportes import Reportes


def leer_entero(mensaje):
    while True:
        try:
            numero = int(input(mensaje))
            if numero > 0:
                return numero
            print("Introduce un número mayor que cero.")
        except ValueError:
            print("Introduce un número entero válido.")


def leer_decimal(mensaje, permitir_cero=False):
    while True:
        try:
            numero = Decimal(input(mensaje))

            if not numero.is_finite() or numero < 0:
                print("Introduce una cantidad válida.")
            elif numero == 0 and not permitir_cero:
                print("La cantidad debe ser mayor que cero.")
            else:
                return numero

        except InvalidOperation:
            print("Introduce un número válido.")


def mostrar_insumos(servicio):
    insumos = servicio.obtener_insumos()

    for insumo in insumos:
        estado = (
            "REABASTECER"
            if insumo.existencia <= insumo.stock_minimo
            else "Disponible"
        )
        print(f"{insumo} | {estado}")

    return insumos


def mostrar_pedidos(servicio):
    pedidos = servicio.obtener_pendientes()

    if not pedidos:
        print("No hay pedidos pendientes.")
        return []

    for pedido in pedidos:
        print(
            f"ID: {pedido[0]} | Cliente: {pedido[1]} | "
            f"Pastel: {pedido[3]} | Entrega: {pedido[4]}"
        )

    return pedidos


def main():

    repositorio_insumos = InsumoRepositorioPostgreSQL()
    servicio_insumos = InsumoServicio(repositorio_insumos)

    repositorio_pedidos = PedidoRepositorioPostgreSQL()
    servicio_pedidos = PedidoServicio(repositorio_pedidos)

    reportes = Reportes()

    while True:

        print("\n========== PASTELERÍA NINA ==========")
        print("1. Registrar pedido")
        print("2. Completar pedido")
        print("3. Registrar entrada de inventario")
        print("4. Generar lista de compras")
        print("5. Consultar inventario")
        print("6. Consultar pedidos pendientes")
        print("7. Salir")
        print("8. Reporte de gastos mensuales")
        print("9. Reporte de insumos utilizados")
        print("10. Costo promedio por pastel")

        opcion = input("Selecciona una opción: ")

        try:

            if opcion == "1":

                print("\nRECETAS DISPONIBLES")

                recetas = servicio_pedidos.obtener_recetas()

                for receta in recetas:
                    print(f"{receta[0]}. {receta[1]}")

                id_receta = leer_entero("ID de la receta: ")

                if not any(r[0] == id_receta for r in recetas):
                    print("La receta no existe.")
                    continue

                cliente = input("Nombre del cliente: ").strip()
                tematica = input("Temática del pastel: ").strip()

                fecha_entrega = date.fromisoformat(
                    input("Fecha de entrega (AAAA-MM-DD): ")
                )

                if fecha_entrega < date.today():
                    print("La fecha de entrega no puede ser pasada.")
                    continue

                personas = leer_entero("Número de personas: ")
                cantidad = leer_entero("Cantidad de pasteles: ")

                id_pedido = servicio_pedidos.crear_pedido(
                    cliente,
                    tematica,
                    id_receta,
                    fecha_entrega,
                    personas,
                    cantidad
                )

                print(f"Pedido registrado. Número: {id_pedido}")

            elif opcion == "2":

                pedidos = mostrar_pedidos(servicio_pedidos)

                if not pedidos:
                    continue

                id_pedido = leer_entero(
                    "ID del pedido que deseas completar: "
                )

                if not any(p[0] == id_pedido for p in pedidos):
                    print("El pedido no está disponible.")
                    continue

                confirmar = input(
                    "¿Confirmas el consumo de materiales? (s/n): "
                ).lower()

                if confirmar == "s":
                    servicio_pedidos.completar_pedido(id_pedido)
                    print("Pedido completado e inventario actualizado.")
                else:
                    print("Operación cancelada.")

            elif opcion == "3":

                insumos = mostrar_insumos(servicio_insumos)

                id_insumo = leer_entero("ID del insumo: ")

                if not any(i.id_insumo == id_insumo for i in insumos):
                    print("El insumo no existe.")
                    continue

                cantidad = leer_decimal("Cantidad comprada: ")
                costo = leer_decimal(
                    "Costo por unidad: ",
                    permitir_cero=True
                )

                actualizado = servicio_insumos.registrar_entrada(
                    id_insumo,
                    cantidad,
                    costo
                )

                print("Entrada registrada.")
                print(actualizado)

            elif opcion == "4":

                insumos = servicio_insumos.obtener_insumos()

                faltantes = [
                    i for i in insumos
                    if i.existencia < i.stock_minimo
                ]

                print("\nLISTA DE COMPRAS")

                if not faltantes:
                    print("No hay insumos por reabastecer.")
                else:
                    for insumo in faltantes:
                        cantidad = (
                            insumo.stock_minimo - insumo.existencia
                        )
                        print(
                            f"{insumo.nombre}: comprar al menos "
                            f"{cantidad} {insumo.unidad_medida}"
                        )

            elif opcion == "5":

                print("\nINVENTARIO ACTUAL")
                mostrar_insumos(servicio_insumos)

            elif opcion == "6":

                print("\nPEDIDOS PENDIENTES")
                mostrar_pedidos(servicio_pedidos)

            elif opcion == "7":

                print("Gracias por utilizar Pastelería Nina.")
                break

            elif opcion == "8":

                print("\nGASTOS MENSUALES POR CATEGORÍA")

                for fila in reportes.gastos_mensuales():
                    print(
                        f"Mes: {fila[0]} | Categoría: {fila[1]} | "
                        f"Compras: {fila[2]} | Gasto: ${fila[3]} | "
                        f"Promedio: ${fila[4]}"
                    )

            elif opcion == "9":

                inicio = date.fromisoformat(
                    input("Fecha inicial (AAAA-MM-DD): ")
                )

                fin = date.fromisoformat(
                    input("Fecha final (AAAA-MM-DD): ")
                )

                if inicio > fin:
                    print("El periodo no es válido.")
                    continue

                print("\nINSUMOS MÁS UTILIZADOS")

                for fila in reportes.insumos_mas_utilizados(
                    inicio, fin
                ):
                    print(
                        f"{fila[0]} | Salidas: {fila[2]} | "
                        f"Cantidad: {fila[3]} {fila[1]} | "
                        f"Costo: ${fila[4]}"
                    )

            elif opcion == "10":

                print("\nCOSTO PROMEDIO POR TIPO DE PASTEL")

                for fila in reportes.costo_promedio_por_pastel():
                    print(
                        f"Pastel: {fila[0]} | "
                        f"Pedidos: {fila[1]} | "
                        f"Costo promedio: ${fila[2]}"
                    )

            else:
                print("Opción no válida.")

        except Exception as error:
            print("No se pudo completar la operación:", error)


if __name__ == "__main__":
    main()