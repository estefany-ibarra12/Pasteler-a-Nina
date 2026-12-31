from decimal import Decimal

from app.repositorios.insumo_repositorio_memoria import (
    InsumoRepositorioMemoria
)


def probar_repositorio():

    datos = [
        (
            1,
            "Harina de trigo",
            "Ingrediente",
            Decimal("168.00"),
            "kg",
            Decimal("28.50"),
            Decimal("5.00")
        ),
        (
            2,
            "Azucar refinada",
            "Ingrediente",
            Decimal("200.40"),
            "kg",
            Decimal("32.00"),
            Decimal("2.00")
        )
    ]

    repositorio = InsumoRepositorioMemoria(datos)

    print("INSUMOS EN MEMORIA")

    for insumo in repositorio.obtener_todos():
        print(insumo)

    print("\nCONSULTA POR IDENTIFICADOR")

    print(repositorio.obtener_por_id(2))


if __name__ == "__main__":
    probar_repositorio()