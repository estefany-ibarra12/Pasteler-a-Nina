from app.repositorios.pedido_repositorio_postgresql import (
    PedidoRepositorioPostgreSQL
)

from app.servicios.pedido_servicio import PedidoServicio


def probar_pedidos():

    repositorio = PedidoRepositorioPostgreSQL()
    servicio = PedidoServicio(repositorio)

    print("RECETAS DISPONIBLES")

    for receta in servicio.obtener_recetas():
        print(receta)

    print("\nPEDIDOS PENDIENTES")

    for pedido in servicio.obtener_pendientes():
        print(pedido)


if __name__ == "__main__":
    probar_pedidos()