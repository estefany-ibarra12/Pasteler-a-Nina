# Pastelería Nina

**Sistema de gestión de inventario y costeo para una pastelería bajo pedido.**

Proyecto final integrador de la asignatura Manejo de Datos, Facultad de Ciencias, UNAM.

## Equipo

- Jesús Emilio López Munive
- Estefany Ibarra de Santiago
- Samuel Emiliano Pérez Montiel

Repositorio: <https://github.com/estefany-ibarra12/Pasteler-a-Nina>

## Descripción

Pastelería Nina permite registrar pedidos de pasteles, consultar recetas e inventario, registrar entradas de materiales, completar pedidos mediante el consumo de los insumos de cada receta y consultar reportes de compras y consumo. La aplicación está desarrollada en Python y utiliza PostgreSQL como base de datos.

## Funcionalidades

1. Registrar pedidos asociados a una receta.
2. Completar pedidos y generar automáticamente los movimientos de salida de los insumos requeridos.
3. Registrar entradas de inventario y actualizar el costo unitario promedio.
4. Generar una lista de compras a partir del stock mínimo.
5. Consultar existencias y nivel de reabastecimiento.
6. Consultar pedidos pendientes.
7. Consultar gastos mensuales por categoría.
8. Consultar los insumos más utilizados en un intervalo de fechas.
9. Consultar el costo promedio por tipo de pastel.
10. Ejecutar un benchmark de búsqueda lineal y tabla hash implementada por el equipo.

## Tecnologías

- Python 3.14.3 (versión utilizada en las pruebas).
- PostgreSQL 18.7.
- Psycopg 3.3.11.
- python-dotenv.

## Estructura del repositorio

```text
Pasteler-a-Nina/
├── app/
│   ├── analitica/
│   │   ├── algoritmos.py
│   │   └── reportes.py
│   ├── modelos/
│   ├── repositorios/
│   ├── servicios/
│   ├── main.py
│   └── probar_*.py
├── docs/
│   ├── propuesta_economica.pdf
│   └── reporte_tecnico.pdf
├── sql/
│   ├── 01_esquema.sql
│   ├── 02_datos.sql
│   └── 03_consultas.sql
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Requisitos previos

- Python 3.14.3 o una versión compatible con las dependencias del proyecto.
- PostgreSQL instalado y en ejecución.
- Git para clonar el repositorio.

## Instalación en Windows PowerShell

1. Clonar el repositorio y entrar en la carpeta del proyecto:

```powershell
git clone https://github.com/estefany-ibarra12/Pasteler-a-Nina.git
cd Pasteler-a-Nina
```

2. Crear y activar un entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Instalar las dependencias:

```powershell
python -m pip install -r requirements.txt
```

4. Crear una base de datos vacía. El siguiente ejemplo usa el nombre configurado en `.env.example`:

```powershell
psql -h localhost -p 5432 -U postgres -c "CREATE DATABASE pasteleria_nina_prueba;"
```

5. Crear el archivo local `.env` a partir de la plantilla y editar sus credenciales:

```powershell
Copy-Item .env.example .env
code .env
```

Completar `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`. No subir el archivo `.env` a GitHub; contiene credenciales privadas.

6. Crear las tablas y cargar los datos de ejemplo, en este orden:

```powershell
psql -h localhost -p 5432 -U postgres -d pasteleria_nina_prueba -f sql/01_esquema.sql
psql -h localhost -p 5432 -U postgres -d pasteleria_nina_prueba -f sql/02_datos.sql
```

`01_esquema.sql` crea las tablas y restricciones. `02_datos.sql` carga los catálogos, 100 pedidos, 500 entradas y 500 salidas de inventario; en total crea 1,000 movimientos. El script deja como completados los pedidos que ya tienen movimientos de salida.

**Importante:** ejecutar estos dos scripts solamente sobre una base de datos vacía. No volver a ejecutar `02_datos.sql` en una base que ya tenga datos, porque insertaría nuevamente los registros de ejemplo.

7. Para ejecutar las consultas analíticas directamente desde PostgreSQL:

```powershell
psql -h localhost -p 5432 -U postgres -d pasteleria_nina_prueba -f sql/03_consultas.sql
```

## Ejecución

Desde la carpeta raíz del proyecto y con el entorno virtual activado:

```powershell
python -m app.probar_conexion
python -m app.main
```

El programa abre un menú interactivo. Para ejecutar la comparación de algoritmos:

```powershell
python -m app.analitica.algoritmos
```

## Modelo de datos

La base de datos contiene cinco tablas relacionadas:

- `insumo`: catálogo de ingredientes, empaques y decoraciones con existencia, unidad, costo y stock mínimo.
- `receta`: catálogo de pasteles y margen de utilidad.
- `detalle_receta`: relaciona recetas e insumos e indica la cantidad requerida.
- `pedido`: almacena cliente, temática, receta, fechas, número de personas, cantidad de pasteles y estado.
- `movimiento_inventario`: registra cada entrada o salida con fecha, cantidad, costo unitario y monto total. Las salidas se relacionan con un pedido.

## Arquitectura

- `modelos/`: entidades del dominio y jerarquía de insumos.
- `repositorios/`: acceso a datos, conexión PostgreSQL y repositorios en memoria y PostgreSQL para insumos.
- `servicios/`: coordinación de operaciones de negocio.
- `analitica/`: consultas de resumen y benchmark de algoritmos.
- `main.py`: menú de consola e integración de los componentes.
- `sql/`: definición del esquema, datos de prueba y consultas analíticas.

## Pruebas y análisis de algoritmos

El flujo de pedido se probó registrando el pedido 101, completándolo desde el menú y verificando en PostgreSQL sus cinco salidas, el estado `Completado` y el descuento de inventario. El costo total registrado para ese pedido fue de $118.76 MXN.

El benchmark compara una búsqueda secuencial en lista con una tabla hash propia que maneja colisiones mediante encadenamiento. La medición se repite 30 veces por tamaño. Los datos de 1,000, 10,000 y 100,000 elementos se construyen en memoria a partir de la estructura de pedidos obtenida de PostgreSQL; no se insertan como pedidos adicionales en la base.

Los tiempos dependen del equipo y del entorno de ejecución. La búsqueda lineal es O(n); la búsqueda hash es O(1) en promedio y O(n) en el peor caso; construir la tabla hash es O(n) en promedio.

## Documentación

Los entregables técnicos y económicos del proyecto se encuentran en la carpeta `docs/`.
