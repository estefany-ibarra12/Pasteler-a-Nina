
-- ============================================
-- PASTELERIA NINA
-- Archivo: 01_esquema.sql
-- Descripcion: Creacion de la base relacional
-- ============================================

-- 1. TABLA INSUMO

CREATE TABLE insumo (
    id_insumo INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    existencia NUMERIC(10,2) NOT NULL,
    unidad_medida VARCHAR(20) NOT NULL,
    costo_unitario NUMERIC(10,2) NOT NULL,
    stock_minimo NUMERIC(10,2) NOT NULL DEFAULT 0,

    CONSTRAINT chk_existencia_no_negativa
        CHECK (existencia >= 0),

    CHECK (costo_unitario >= 0),
    CHECK (stock_minimo >= 0)
);

-- 2. TABLA RECETA

CREATE TABLE receta (
    id_receta INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    margen_utilidad NUMERIC(5,4) NOT NULL,

    CHECK (margen_utilidad >= 0 AND margen_utilidad < 1)
);

-- 3. TABLA DETALLE_RECETA

CREATE TABLE detalle_receta (
    id_receta INTEGER NOT NULL,
    id_insumo INTEGER NOT NULL,
    cantidad NUMERIC(10,3) NOT NULL,

    CONSTRAINT pk_detalle_receta
        PRIMARY KEY (id_receta, id_insumo),

    CHECK (cantidad > 0),

    CONSTRAINT fk_detalle_receta_receta
        FOREIGN KEY (id_receta)
        REFERENCES receta(id_receta)
        ON DELETE CASCADE,

    CONSTRAINT fk_detalle_receta_insumo
        FOREIGN KEY (id_insumo)
        REFERENCES insumo(id_insumo)
        ON DELETE RESTRICT
);

-- 4. TABLA PEDIDO

CREATE TABLE pedido (
    id_pedido INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre_cliente VARCHAR(100) NOT NULL,
    tematica VARCHAR(150) NOT NULL,
    id_receta INTEGER NOT NULL,
    fecha_pedido DATE NOT NULL DEFAULT CURRENT_DATE,
    fecha_entrega DATE NOT NULL,
    personas INTEGER NOT NULL,
    cantidad INTEGER NOT NULL DEFAULT 1,
    estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',

    CHECK (personas > 0),
    CHECK (cantidad > 0),

    CHECK (
        estado IN ('Pendiente', 'Completado', 'Cancelado')
    ),

    CONSTRAINT fk_pedido_receta
        FOREIGN KEY (id_receta)
        REFERENCES receta(id_receta)
        ON DELETE RESTRICT,

    CONSTRAINT chk_fecha_entrega
        CHECK (fecha_entrega >= fecha_pedido)
);

-- 5. TABLA MOVIMIENTO_INVENTARIO

CREATE TABLE movimiento_inventario (
    id_movimiento INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,

    tipo_movimiento VARCHAR(10) NOT NULL,

    id_insumo INTEGER NOT NULL,
    id_pedido INTEGER,

    cantidad NUMERIC(10,3) NOT NULL,
    costo_unitario NUMERIC(10,2) NOT NULL,

    monto_total NUMERIC(12,2)
        GENERATED ALWAYS AS (
            ROUND(cantidad * costo_unitario, 2)
        ) STORED,

    CHECK (tipo_movimiento IN ('Entrada', 'Salida')),
    CHECK (cantidad > 0),
    CHECK (costo_unitario >= 0),

    CONSTRAINT fk_movimiento_insumo
        FOREIGN KEY (id_insumo)
        REFERENCES insumo(id_insumo)
        ON DELETE RESTRICT,

    CONSTRAINT fk_movimiento_pedido
        FOREIGN KEY (id_pedido)
        REFERENCES pedido(id_pedido)
        ON DELETE RESTRICT,

    CONSTRAINT chk_movimiento_pedido
        CHECK (
            (tipo_movimiento = 'Entrada' AND id_pedido IS NULL)
            OR
            (tipo_movimiento = 'Salida' AND id_pedido IS NOT NULL)
        )
);