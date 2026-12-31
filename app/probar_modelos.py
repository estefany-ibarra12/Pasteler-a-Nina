from app.modelos.ingrediente import Ingrediente
from app.modelos.empaque import Empaque
from app.modelos.decoracion import Decoracion


def probar_modelos():

    harina = Ingrediente(
        1, "Harina de trigo", 168, "kg", 28.50, 5
    )

    caja = Empaque(
        6, "Caja para pastel", 113, "pieza", 12, 5
    )

    chispas = Decoracion(
        7, "Chispas decorativas", 210, "kg", 140, 0.50
    )

    insumos = [harina, caja, chispas]

    for insumo in insumos:

        print("\nInsumo:", insumo.nombre)

        print(
            "Costo de uso:",
            insumo.calcular_costo_uso(2)
        )

        print(
            "Faltante:",
            insumo.calcular_faltante(200)
        )


if __name__ == "__main__":
    probar_modelos()