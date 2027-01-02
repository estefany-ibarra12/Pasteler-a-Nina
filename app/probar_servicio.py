from decimal import Decimal

from app.servicios.insumo_servicio import InsumoServicio

from app.repositorios.insumo_repositorio_memoria import (
    InsumoRepositorioMemoria
)

from app.repositorios.insumo_repositorio_postgresql import (
    InsumoRepositorioPostgreSQL
)


def probar_servicio():

    # Creamos los datos para el repositorio en memoria.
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

    # Creamos los dos repositorios.
    repositorio_memoria = InsumoRepositorioMemoria(datos)
    repositorio_postgresql = InsumoRepositorioPostgreSQL()

    # Inyectamos cada repositorio en el servicio.
    servicio_memoria = InsumoServicio(repositorio_memoria)
    servicio_postgresql = InsumoServicio(repositorio_postgresql)

    print("CONSULTA UTILIZANDO MEMORIA")

    for insumo in servicio_memoria.obtener_insumos():
        print(insumo)

    print("\nCONSULTA UTILIZANDO POSTGRESQL")

    for insumo in servicio_postgresql.obtener_insumos():
        print(insumo)

    print("\nBUSCAR INSUMO EN POSTGRESQL")

    resultado = servicio_postgresql.obtener_insumo(3)
    print(resultado)


if __name__ == "__main__":
    probar_servicio()