from app.modelos.ingrediente import Ingrediente
from app.modelos.empaque import Empaque
from app.modelos.decoracion import Decoracion


CLASES_INSUMO = {
    "Ingrediente": Ingrediente,
    "Empaque": Empaque,
    "Decoracion": Decoracion
}


def crear_insumo(registro):
    """Crea un objeto de insumo a partir de un registro de la BD."""

    (
        id_insumo,
        nombre,
        categoria,
        existencia,
        unidad_medida,
        costo_unitario,
        stock_minimo
    ) = registro

    clase_insumo = CLASES_INSUMO.get(categoria)

    if clase_insumo is None:
        raise ValueError(f"Categoría de insumo desconocida: {categoria}")

    return clase_insumo(
        id_insumo,
        nombre,
        existencia,
        unidad_medida,
        costo_unitario,
        stock_minimo,
        categoria=categoria
    )