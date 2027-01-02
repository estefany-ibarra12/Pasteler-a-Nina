from abc import ABC, abstractmethod


class InsumoRepositorio(ABC):
    """Define las operaciones para acceder a los insumos."""

    @abstractmethod
    def obtener_todos(self):
        pass

    @abstractmethod
    def obtener_por_id(self, id_insumo):
        pass

    @abstractmethod
    def registrar_entrada(self, id_insumo, cantidad, costo_unitario):
        pass

    @abstractmethod
    def registrar_salida(self, id_insumo, id_pedido, cantidad):
        pass