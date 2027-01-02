from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP


class Insumo(ABC):
    """Clase abstracta que representa un insumo."""

    def __init__(
        self,
        id_insumo,
        nombre,
        existencia,
        unidad_medida,
        costo_unitario,
        stock_minimo,
        categoria=None
    ):
        self.id_insumo = id_insumo
        self.nombre = nombre
        self.existencia = Decimal(str(existencia))
        self.unidad_medida = unidad_medida
        self.costo_unitario = Decimal(str(costo_unitario))
        self.stock_minimo = Decimal(str(stock_minimo))

        self.categoria = (
            categoria if categoria is not None
            else self.__class__.__name__
        )

    def __str__(self):
        return (
            f"{self.id_insumo} - {self.nombre} "
            f"({self.categoria}) | "
            f"Existencia: {self.existencia} {self.unidad_medida} | "
            f"Costo unitario: ${self.costo_unitario} | "
            f"Stock mínimo: {self.stock_minimo}"
        )

    def _validar_cantidad(self, cantidad):
        cantidad = Decimal(str(cantidad))

        if not cantidad.is_finite() or cantidad < 0:
            raise ValueError(
                "La cantidad debe ser un número no negativo."
            )

        return cantidad

    def _calcular_costo(self, cantidad):
        cantidad = self._validar_cantidad(cantidad)

        costo = cantidad * self.costo_unitario

        return costo.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    def _calcular_faltante(self, cantidad_necesaria):
        cantidad_necesaria = self._validar_cantidad(
            cantidad_necesaria
        )

        faltante = cantidad_necesaria - self.existencia

        return max(faltante, Decimal("0"))

    @abstractmethod
    def calcular_costo_uso(self, cantidad):
        pass

    @abstractmethod
    def calcular_faltante(self, cantidad_necesaria):
        pass