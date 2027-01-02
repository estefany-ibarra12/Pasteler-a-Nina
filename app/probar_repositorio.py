from app.repositorios.insumo_repositorio_postgresql import (
    InsumoRepositorioPostgreSQL
)


def probar_repositorio():

    repositorio = InsumoRepositorioPostgreSQL()

    print("LISTA DE INSUMOS")

    insumos = repositorio.obtener_todos()

    for insumo in insumos:
        print(insumo)

    print("\nCONSULTA POR IDENTIFICADOR")

    insumo = repositorio.obtener_por_id(1)

    print(insumo)


if __name__ == "__main__":
    probar_repositorio()