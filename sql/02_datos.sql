
-- ============================================
-- PASTELERIA NINA
-- Archivo: 02_datos.sql
-- Descripcion: Datos iniciales y movimientos
-- ============================================

BEGIN;


-- 1. REGISTRO DE INSUMOS

INSERT INTO insumo (
    nombre,
    categoria,
    existencia,
    unidad_medida,
    costo_unitario,
    stock_minimo
)
VALUES
    ('Harina de trigo', 'Ingrediente', 0, 'kg', 28.50, 5.00),
    ('Azucar refinada', 'Ingrediente', 0, 'kg', 32.00, 2.00),
    ('Chocolate semiamargo', 'Ingrediente', 0, 'kg', 185.00, 1.00),
    ('Mantequilla sin sal', 'Ingrediente', 0, 'kg', 98.00, 1.00),
    ('Fresas', 'Ingrediente', 0, 'kg', 120.00, 1.00),
    ('Caja para pastel', 'Empaque', 0, 'pieza', 12.00, 5.00),
    ('Chispas decorativas', 'Decoracion', 0, 'kg', 140.00, 0.50);


-- 2. REGISTRO DE RECETAS

INSERT INTO receta (
    nombre,
    margen_utilidad
)
VALUES
    ('Pastel de chocolate con fresas', 0.3000),
    ('Pastel basico de azucar', 0.3500),
    ('Pastel de fresas', 0.3200),
    ('Pastel marmoleado', 0.3000),
    ('Pastel doble chocolate', 0.3500);


-- 3. DETALLES DE LAS RECETAS

INSERT INTO detalle_receta (
    id_receta,
    id_insumo,
    cantidad
)
VALUES
    -- Receta 1: Chocolate con fresas
    (1, 1, 0.500),
    (1, 3, 0.300),
    (1, 5, 0.250),
    (1, 6, 1.000),
    (1, 7, 0.050),

    -- Receta 2: Pastel basico
    (2, 1, 0.400),
    (2, 2, 0.150),
    (2, 4, 0.120),
    (2, 6, 1.000),
    (2, 7, 0.020),

    -- Receta 3: Pastel de fresas
    (3, 1, 0.450),
    (3, 2, 0.180),
    (3, 5, 0.300),
    (3, 4, 0.150),
    (3, 6, 1.000),

    -- Receta 4: Pastel marmoleado
    (4, 1, 0.500),
    (4, 2, 0.200),
    (4, 3, 0.150),
    (4, 4, 0.100),
    (4, 6, 1.000),

    -- Receta 5: Doble chocolate
    (5, 1, 0.550),
    (5, 2, 0.250),
    (5, 3, 0.400),
    (5, 6, 1.000),
    (5, 7, 0.080);


-- 4. GENERACION DE 100 PEDIDOS

WITH datos_pedido AS (
    SELECT
        n,
        CURRENT_DATE - ((n - 1) % 60) AS fecha_pedido
    FROM generate_series(1, 100) AS serie(n)
)
INSERT INTO pedido (
    nombre_cliente,
    tematica,
    id_receta,
    fecha_pedido,
    fecha_entrega,
    personas,
    cantidad
)
SELECT
    'Cliente de prueba ' || LPAD(n::TEXT, 3, '0'),

    CASE ((n - 1) % 5)
        WHEN 0 THEN 'Chocolate y fresas'
        WHEN 1 THEN 'Decoracion clasica'
        WHEN 2 THEN 'Fresas con crema'
        WHEN 3 THEN 'Chocolate marmoleado'
        ELSE 'Doble chocolate'
    END,

    ((n - 1) % 5) + 1,
    fecha_pedido,
    fecha_pedido + 7,
    10 + (n % 21),
    1

FROM datos_pedido;


-- 5. GENERACION DE 500 ENTRADAS DE INVENTARIO

INSERT INTO movimiento_inventario (
    fecha,
    tipo_movimiento,
    id_insumo,
    id_pedido,
    cantidad,
    costo_unitario
)
SELECT
    CURRENT_DATE - ((serie.n - 1) % 60),
    'Entrada',
    ((serie.n - 1) % 7) + 1,
    NULL,
    3.000,
    i.costo_unitario

FROM generate_series(1, 500) AS serie(n)

JOIN insumo i
    ON i.id_insumo = ((serie.n - 1) % 7) + 1;


-- 6. GENERACION DE 500 SALIDAS DE INVENTARIO

INSERT INTO movimiento_inventario (
    fecha,
    tipo_movimiento,
    id_insumo,
    id_pedido,
    cantidad,
    costo_unitario
)
SELECT
    p.fecha_pedido,
    'Salida',
    dr.id_insumo,
    p.id_pedido,
    dr.cantidad * p.cantidad,
    i.costo_unitario
FROM pedido p
JOIN detalle_receta dr
    ON p.id_receta = dr.id_receta
JOIN insumo i
    ON dr.id_insumo = i.id_insumo;


-- 6.1. MARCAR COMO COMPLETADOS LOS PEDIDOS
-- QUE YA TIENEN SALIDAS DE INVENTARIO

UPDATE pedido p
SET estado = 'Completado'
WHERE EXISTS (
    SELECT 1
    FROM movimiento_inventario m
    WHERE m.id_pedido = p.id_pedido
    AND m.tipo_movimiento = 'Salida'
);


-- 7. ACTUALIZAR EXISTENCIAS

UPDATE insumo i
SET existencia = COALESCE(
    (
        SELECT SUM(
            CASE
                WHEN m.tipo_movimiento = 'Entrada'
                    THEN m.cantidad
                ELSE -m.cantidad
            END
        )
        FROM movimiento_inventario m
        WHERE m.id_insumo = i.id_insumo
    ),
    0
);


-- CONFIRMAR TODAS LAS OPERACIONES

COMMIT;


-- 8. COMPROBACION DE MOVIMIENTOS

SELECT
    tipo_movimiento,
    COUNT(*) AS total
FROM movimiento_inventario
GROUP BY tipo_movimiento
ORDER BY tipo_movimiento;


-- TOTAL GENERAL

SELECT COUNT(*) AS total_movimientos
FROM movimiento_inventario;


-- EXISTENCIAS FINALES

SELECT
    nombre,
    existencia,
    unidad_medida
FROM insumo
ORDER BY id_insumo;
