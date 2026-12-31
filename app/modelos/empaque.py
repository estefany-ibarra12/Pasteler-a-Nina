from app.modelos.insumo import Insumo


class Empaque(Insumo):
    """Representa los empaques utilizados en los pedidos."""

    def _validar_cantidad(self, cantidad):
        cantidad = super()._validar_cantidad(cantidad)

        if cantidad != cantidad.to_integral_value():
            raise ValueError(
                "La cantidad de empaques debe ser un número entero."
            )

        return cantidad

    def calcular_costo_uso(self, cantidad):
        return self._calcular_costo(cantidad)

    def calcular_faltante(self, cantidad_necesaria):
        return self._calcular_faltante(cantidad_necesaria)