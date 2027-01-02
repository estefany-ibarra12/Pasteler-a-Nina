class PedidoServicio:

    def __init__(self, repositorio):
        self.repositorio = repositorio

    def obtener_recetas(self):
        return self.repositorio.obtener_recetas()

    def crear_pedido(
        self, cliente, tematica, id_receta,
        fecha_entrega, personas, cantidad=1
    ):
        return self.repositorio.crear_pedido(
            cliente, tematica, id_receta,
            fecha_entrega, personas, cantidad
        )

    def obtener_pendientes(self):
        return self.repositorio.obtener_pendientes()

    def completar_pedido(self, id_pedido):
        return self.repositorio.completar_pedido(id_pedido)