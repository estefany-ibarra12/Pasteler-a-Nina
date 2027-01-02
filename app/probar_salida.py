from app.repositorios.insumo_repositorio_postgresql import (
    InsumoRepositorioPostgreSQL
)

from app.servicios.insumo_servicio import InsumoServicio


repositorio = InsumoRepositorioPostgreSQL()
servicio = InsumoServicio(repositorio)

print(servicio.registrar_salida(1, 1, 0.5))