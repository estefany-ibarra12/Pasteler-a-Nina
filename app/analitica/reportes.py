from app.repositorios.conexion import obtener_conexion


class Reportes:

    def gastos_mensuales(self):
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        DATE_TRUNC('month', m.fecha)::DATE,
                        i.categoria,
                        COUNT(*),
                        SUM(m.monto_total),
                        ROUND(AVG(m.monto_total), 2)
                    FROM movimiento_inventario m
                    JOIN insumo i ON m.id_insumo = i.id_insumo
                    WHERE m.tipo_movimiento = 'Entrada'
                    GROUP BY 1, 2
                    ORDER BY 1, 2;
                """)
                return cursor.fetchall()

    def insumos_mas_utilizados(self, inicio, fin):
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        i.nombre,
                        i.unidad_medida,
                        COUNT(*),
                        SUM(m.cantidad),
                        SUM(m.monto_total)
                    FROM movimiento_inventario m
                    JOIN insumo i ON m.id_insumo = i.id_insumo
                    WHERE m.tipo_movimiento = 'Salida'
                    AND m.fecha BETWEEN %s AND %s
                    GROUP BY i.id_insumo, i.nombre, i.unidad_medida
                    ORDER BY SUM(m.cantidad) DESC;
                """, (inicio, fin))
                return cursor.fetchall()

    def costo_promedio_por_pastel(self):
        with obtener_conexion() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute("""
                    WITH costo_por_pedido AS (
                        SELECT
                            p.id_pedido,
                            p.id_receta,
                            p.cantidad,
                            SUM(m.monto_total) AS costo_total
                        FROM pedido p
                        JOIN movimiento_inventario m
                            ON p.id_pedido = m.id_pedido
                        WHERE m.tipo_movimiento = 'Salida'
                        AND p.estado = 'Completado'
                        GROUP BY
                            p.id_pedido,
                            p.id_receta,
                            p.cantidad
                    )
                    SELECT
                        r.nombre,
                        COUNT(*),
                        ROUND(
                            AVG(c.costo_total / NULLIF(c.cantidad, 0)), 2
                        )
                    FROM costo_por_pedido c
                    JOIN receta r ON c.id_receta = r.id_receta
                    GROUP BY r.id_receta, r.nombre
                    ORDER BY r.id_receta;
                """)
                return cursor.fetchall()