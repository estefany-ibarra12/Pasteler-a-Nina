from decimal import Decimal, ROUND_HALF_UP

from app.modelos.fabrica_insumos import crear_insumo
from app.repositorios.conexion import obtener_conexion
from app.repositorios.insumo_repositorio import InsumoRepositorio


class InsumoRepositorioPostgreSQL(InsumoRepositorio):
    """Implementa las operaciones de insumos con PostgreSQL."""

    def obtener_todos(self):

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        id_insumo,
                        nombre,
                        categoria,
                        existencia,
                        unidad_medida,
                        costo_unitario,
                        stock_minimo
                    FROM insumo
                    ORDER BY id_insumo;
                """)

                registros = cursor.fetchall()

                return [
                    crear_insumo(registro)
                    for registro in registros
                ]

    def obtener_por_id(self, id_insumo):

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        id_insumo,
                        nombre,
                        categoria,
                        existencia,
                        unidad_medida,
                        costo_unitario,
                        stock_minimo
                    FROM insumo
                    WHERE id_insumo = %s;
                """, (id_insumo,))

                registro = cursor.fetchone()

                if registro is None:
                    return None

                return crear_insumo(registro)

    def registrar_entrada(self, id_insumo, cantidad, costo_unitario):

        cantidad = Decimal(str(cantidad))
        costo_unitario = Decimal(str(costo_unitario))

        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if not costo_unitario.is_finite() or costo_unitario < 0:
            raise ValueError("El costo no puede ser negativo.")

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        id_insumo,
                        nombre,
                        categoria,
                        existencia,
                        unidad_medida,
                        costo_unitario,
                        stock_minimo
                    FROM insumo
                    WHERE id_insumo = %s
                    FOR UPDATE;
                """, (id_insumo,))

                registro = cursor.fetchone()

                if registro is None:
                    raise ValueError("El insumo no existe.")

                existencia_actual = Decimal(str(registro[3]))
                costo_actual = Decimal(str(registro[5]))

                nueva_existencia = existencia_actual + cantidad

                nuevo_costo = (
                    (existencia_actual * costo_actual)
                    + (cantidad * costo_unitario)
                ) / nueva_existencia

                nuevo_costo = nuevo_costo.quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                cursor.execute("""
                    INSERT INTO movimiento_inventario (
                        tipo_movimiento,
                        id_insumo,
                        id_pedido,
                        cantidad,
                        costo_unitario
                    )
                    VALUES ('Entrada', %s, NULL, %s, %s);
                """, (id_insumo, cantidad, costo_unitario))

                cursor.execute("""
                    UPDATE insumo
                    SET existencia = %s,
                        costo_unitario = %s
                    WHERE id_insumo = %s;
                """, (nueva_existencia, nuevo_costo, id_insumo))

                cursor.execute("""
                    SELECT
                        id_insumo,
                        nombre,
                        categoria,
                        existencia,
                        unidad_medida,
                        costo_unitario,
                        stock_minimo
                    FROM insumo
                    WHERE id_insumo = %s;
                """, (id_insumo,))

                registro_actualizado = cursor.fetchone()

                insumo_actualizado = crear_insumo(
                    registro_actualizado
                )

        return insumo_actualizado

    def registrar_salida(self, id_insumo, id_pedido, cantidad):

        cantidad = Decimal(str(cantidad))

        if not cantidad.is_finite() or cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        if id_pedido is None:
            raise ValueError("Debes indicar el pedido.")

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    SELECT existencia, costo_unitario
                    FROM insumo
                    WHERE id_insumo = %s
                    FOR UPDATE;
                """, (id_insumo,))

                registro = cursor.fetchone()

                if registro is None:
                    raise ValueError("El insumo no existe.")

                existencia = Decimal(str(registro[0]))
                costo = Decimal(str(registro[1]))

                if cantidad > existencia:
                    raise ValueError("Existencia insuficiente.")

                cursor.execute("""
                    INSERT INTO movimiento_inventario (
                        tipo_movimiento, id_insumo, id_pedido,
                        cantidad, costo_unitario
                    )
                    VALUES ('Salida', %s, %s, %s, %s);
                """, (id_insumo, id_pedido, cantidad, costo))

                cursor.execute("""
                    UPDATE insumo
                    SET existencia = existencia - %s
                    WHERE id_insumo = %s;
                """, (cantidad, id_insumo))

                cursor.execute("""
                    SELECT id_insumo, nombre, categoria, existencia,
                        unidad_medida, costo_unitario, stock_minimo
                    FROM insumo
                    WHERE id_insumo = %s;
                """, (id_insumo,))

                actualizado = crear_insumo(cursor.fetchone())

        return actualizado