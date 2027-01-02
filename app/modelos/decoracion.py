from app.modelos.insumo import Insumo


class Decoracion(Insumo):
    """Representa los materiales decorativos de los pasteles."""

    def _validar_cantidad(self, cantidad):
        cantidad = super()._validar_cantidad(cantidad)

        unidades_enteras = (
            "pieza", "piezas", "unidad", "unidades"
        )

        if self.unidad_medida.lower() in unidades_enteras:
            if cantidad != cantidad.to_integral_value():
                raise ValueError(
                    "La cantidad debe expresarse en unidades enteras."
                )

        return cantidad

    def calcular_costo_uso(self, cantidad):
        return self._calcular_costo(cantidad)

    def calcular_faltante(self, cantidad_necesaria):
        return self._calcular_faltante(cantidad_necesaria)