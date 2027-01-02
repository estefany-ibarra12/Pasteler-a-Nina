from app.modelos.insumo import Insumo
from app.modelos.fabrica_insumos import crear_insumo
from app.repositorios.insumo_repositorio import InsumoRepositorio


class InsumoRepositorioMemoria(InsumoRepositorio):
    """Implementa las operaciones de insumos en memoria."""

    def __init__(self, insumos=None):

        if insumos is None:
            self.insumos = []
        else:
            self.insumos = [
                insumo if isinstance(insumo, Insumo)
                else crear_insumo(insumo)
                for insumo in insumos
            ]

    def obtener_todos(self):
        return self.insumos.copy()

    def obtener_por_id(self, id_insumo):

        for insumo in self.insumos:
            if insumo.id_insumo == id_insumo:
                return insumo

        return None

    def registrar_entrada(self, id_insumo, cantidad, costo_unitario):

        from decimal import Decimal, ROUND_HALF_UP

        cantidad = Decimal(str(cantidad))
        costo_unitario = Decimal(str(costo_unitario))

        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if not costo_unitario.is_finite() or costo_unitario < 0:
            raise ValueError("El costo no puede ser negativo.")

        insumo = self.obtener_por_id(id_insumo)

        if insumo is None:
            raise ValueError("El insumo no existe.")

        existencia_actual = insumo.existencia
        costo_actual = insumo.costo_unitario

        nueva_existencia = existencia_actual + cantidad

        nuevo_costo = (
            (existencia_actual * costo_actual)
            + (cantidad * costo_unitario)
        ) / nueva_existencia

        insumo.existencia = nueva_existencia

        insumo.costo_unitario = nuevo_costo.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        return insumo

    def registrar_salida(self, id_insumo, id_pedido, cantidad):

        from decimal import Decimal

        cantidad = Decimal(str(cantidad))

        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if id_pedido is None:
            raise ValueError("Debes indicar el pedido.")

        insumo = self.obtener_por_id(id_insumo)

        if insumo is None:
            raise ValueError("El insumo no existe.")

        if cantidad > insumo.existencia:
            raise ValueError("Existencia insuficiente.")

        insumo.existencia -= cantidad

        return insumo