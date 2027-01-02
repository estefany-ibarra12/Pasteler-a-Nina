from app.repositorios.insumo_repositorio import InsumoRepositorio


class InsumoServicio:
    """Contiene las operaciones relacionadas con los insumos."""

    def __init__(self, repositorio: InsumoRepositorio):
        self.repositorio = repositorio

    def obtener_insumos(self):
        return self.repositorio.obtener_todos()

    def obtener_insumo(self, id_insumo):
        return self.repositorio.obtener_por_id(id_insumo)

    def registrar_entrada(self, id_insumo, cantidad, costo_unitario):
        return self.repositorio.registrar_entrada(
            id_insumo,
            cantidad,
            costo_unitario
        )

    def registrar_salida(self, id_insumo, id_pedido, cantidad):
        return self.repositorio.registrar_salida(
            id_insumo, id_pedido, cantidad
        )