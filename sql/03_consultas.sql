
-- ============================================
-- PASTELERIA NINA
-- Archivo: 03_consultas.sql
-- Descripcion: Consultas analiticas del negocio
-- ============================================


-- ============================================
-- CONSULTA 1:
-- GASTOS MENSUALES POR CATEGORIA
-- ============================================

SELECT
    DATE_TRUNC('month', m.fecha)::DATE AS mes,
    i.categoria,
    COUNT(*) AS numero_compras,
    SUM(m.monto_total) AS gasto_total,
    ROUND(AVG(m.monto_total), 2) AS gasto_promedio

FROM movimiento_inventario m

JOIN insumo i
    ON m.id_insumo = i.id_insumo

WHERE m.tipo_movimiento = 'Entrada'

GROUP BY
    DATE_TRUNC('month', m.fecha)::DATE,
    i.categoria

ORDER BY
    mes,
    i.categoria;


-- ============================================
-- CONSULTA 2:
-- INSUMOS MAS UTILIZADOS
-- ============================================

SELECT
    i.nombre AS insumo,
    i.unidad_medida,
    COUNT(*) AS numero_salidas,
    SUM(m.cantidad) AS cantidad_consumida,
    SUM(m.monto_total) AS costo_consumo

FROM movimiento_inventario m

JOIN insumo i
    ON m.id_insumo = i.id_insumo

WHERE m.tipo_movimiento = 'Salida'

GROUP BY
    i.id_insumo,
    i.nombre,
    i.unidad_medida

ORDER BY
    i.unidad_medida,
    cantidad_consumida DESC;


-- ============================================
-- CONSULTA 3:
-- COSTO PROMEDIO POR TIPO DE PASTEL
-- ============================================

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
    r.nombre AS tipo_pastel,

    COUNT(*) AS numero_pedidos,

    ROUND(
        AVG(c.costo_total / NULLIF(c.cantidad, 0)),
        2
    ) AS costo_promedio_por_pastel

FROM costo_por_pedido c

JOIN receta r
    ON c.id_receta = r.id_receta

GROUP BY
    r.id_receta,
    r.nombre

ORDER BY
    r.id_receta;
