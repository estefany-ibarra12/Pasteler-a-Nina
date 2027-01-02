from decimal import Decimal

from app.repositorios.conexion import obtener_conexion


class PedidoRepositorioPostgreSQL:

    def obtener_recetas(self):
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT id_receta, nombre, margen_utilidad
                    FROM receta
                    ORDER BY id_receta;
                """)
                return cursor.fetchall()

    def crear_pedido(
        self, cliente, tematica, id_receta,
        fecha_entrega, personas, cantidad=1
    ):
        if not cliente.strip() or not tematica.strip():
            raise ValueError("El cliente y la temática son obligatorios.")

        if personas <= 0 or cantidad <= 0:
            raise ValueError("Personas y cantidad deben ser positivas.")

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO pedido (
                        nombre_cliente, tematica, id_receta,
                        fecha_entrega, personas, cantidad
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id_pedido;
                """, (
                    cliente, tematica, id_receta,
                    fecha_entrega, personas, cantidad
                ))

                return cursor.fetchone()[0]

    def obtener_pendientes(self):
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT p.id_pedido, p.nombre_cliente,
                        p.tematica, r.nombre, p.fecha_entrega,
                        p.personas, p.cantidad
                    FROM pedido p
                    JOIN receta r ON p.id_receta = r.id_receta
                    WHERE p.estado = 'Pendiente'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM movimiento_inventario m
                        WHERE m.id_pedido = p.id_pedido
                        AND m.tipo_movimiento = 'Salida'
                    )
                    ORDER BY p.fecha_entrega;
                """)
                return cursor.fetchall()
        
    def completar_pedido(self, id_pedido):

        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:

                # Buscamos el pedido y bloqueamos su registro.
                cursor.execute("""
                    SELECT id_receta, cantidad, estado
                    FROM pedido
                    WHERE id_pedido = %s
                    FOR UPDATE;
                """, (id_pedido,))

                pedido = cursor.fetchone()

                if pedido is None:
                    raise ValueError("El pedido no existe.")

                id_receta, cantidad_pedidos, estado = pedido

                if estado != "Pendiente":
                    raise ValueError("El pedido no está pendiente.")

                # Comprobamos que no tenga salidas anteriores.
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT 1
                        FROM movimiento_inventario
                        WHERE id_pedido = %s
                        AND tipo_movimiento = 'Salida'
                    );
                """, (id_pedido,))

                if cursor.fetchone()[0]:
                    raise ValueError(
                        "El pedido ya tiene salidas registradas."
                    )

                # Consultamos los ingredientes de la receta.
                cursor.execute("""
                    SELECT
                        d.id_insumo,
                        d.cantidad,
                        i.existencia,
                        i.costo_unitario,
                        i.nombre
                    FROM detalle_receta d
                    JOIN insumo i
                        ON d.id_insumo = i.id_insumo
                    WHERE d.id_receta = %s
                    ORDER BY d.id_insumo
                    FOR UPDATE OF i;
                """, (id_receta,))

                detalles = cursor.fetchall()

                if not detalles:
                    raise ValueError("La receta no tiene insumos.")

                consumos = []

                # Verificamos que exista suficiente inventario.
                for detalle in detalles:

                    id_insumo = detalle[0]
                    cantidad_receta = Decimal(str(detalle[1]))
                    existencia = Decimal(str(detalle[2]))
                    costo = Decimal(str(detalle[3]))
                    nombre = detalle[4]

                    consumo = cantidad_receta * cantidad_pedidos

                    if consumo > existencia:
                        raise ValueError(
                            f"Existencia insuficiente de {nombre}."
                        )

                    consumos.append((id_insumo, consumo, costo))

                # Registramos las salidas y descontamos el inventario.
                for id_insumo, consumo, costo in consumos:

                    cursor.execute("""
                        INSERT INTO movimiento_inventario (
                            tipo_movimiento,
                            id_insumo,
                            id_pedido,
                            cantidad,
                            costo_unitario
                        )
                        VALUES ('Salida', %s, %s, %s, %s);
                    """, (
                        id_insumo,
                        id_pedido,
                        consumo,
                        costo
                    ))

                    cursor.execute("""
                        UPDATE insumo
                        SET existencia = existencia - %s
                        WHERE id_insumo = %s;
                    """, (consumo, id_insumo))

                # Marcamos el pedido como completado.
                cursor.execute("""
                    UPDATE pedido
                    SET estado = 'Completado'
                    WHERE id_pedido = %s;
                """, (id_pedido,))

        return True