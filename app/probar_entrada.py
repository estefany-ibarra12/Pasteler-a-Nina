from app.repositorios.insumo_repositorio_postgresql import (
    InsumoRepositorioPostgreSQL
)

from app.servicios.insumo_servicio import InsumoServicio


def probar_entrada():

    repositorio = InsumoRepositorioPostgreSQL()
    servicio = InsumoServicio(repositorio)

    print("EXISTENCIA ANTERIOR")

    insumo = servicio.obtener_insumo(1)
    print(insumo)

    print("\nREGISTRANDO ENTRADA")

    actualizado = servicio.registrar_entrada(
        1,
        1,
        30.00
    )

    print(actualizado)


if __name__ == "__main__":
    probar_entrada()