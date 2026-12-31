from app.modelos.insumo import Insumo


class Ingrediente(Insumo):
    """Representa un ingrediente utilizado en las recetas."""

    def calcular_costo_uso(self, cantidad):
        return self._calcular_costo(cantidad)

    def calcular_faltante(self, cantidad_necesaria):
        return self._calcular_faltante(cantidad_necesaria)