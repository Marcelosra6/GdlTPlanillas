



-- 1. Tabla AFP
CREATE TABLE afp (
    codigo SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    comision DECIMAL(5,2) NOT NULL CHECK (comision >= 0),
    tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('AFP', 'ONP'))
);

-- 2. Tabla Aportaciones
CREATE TABLE aportaciones (
    codigo SERIAL PRIMARY KEY,
    essalud DECIMAL(10,2) DEFAULT 0 CHECK (essalud >= 0),
    seguro_vida DECIMAL(10,2) DEFAULT 0 CHECK (seguro_vida >= 0),
    total DECIMAL(10,2) DEFAULT 0
);

-- 3. Tabla Trabajador
CREATE TABLE trabajador (
    dni CHAR(8) PRIMARY KEY CHECK (dni ~ '^[0-9]{8}$'),
    codigo VARCHAR(20) UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellido_p VARCHAR(100) NOT NULL,
    apellido_m VARCHAR(100) NOT NULL,
    fecha_ingreso DATE NOT NULL DEFAULT CURRENT_DATE,
    cargo VARCHAR(50) NOT NULL,
    tipo_trabajo VARCHAR(50) CHECK (tipo_trabajo IN ('Remoto', 'Presencial', 'Hibrido')),
    afp_id INT REFERENCES afp(codigo)
);

-- 4. Tabla Remuneracion
CREATE TABLE remuneracion (
    codigo SERIAL PRIMARY KEY,
    dni_trabajador CHAR(8) REFERENCES trabajador(dni) ON DELETE CASCADE,
    sueldo_base DECIMAL(10,2) NOT NULL CHECK (sueldo_base > 0),
    asig_familiar DECIMAL(10,2) DEFAULT 0 CHECK (asig_familiar >= 0),
    dcto_afp DECIMAL(10,2) DEFAULT 0,
    aportaciones_id INT REFERENCES aportaciones(codigo),
    sueldo_neto DECIMAL(10,2) DEFAULT 0
);

-- 1. Nueva tabla para sucursales
CREATE TABLE sucursal (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    ciudad VARCHAR(50) NOT NULL
);

-- 2. Modificar trabajador para ligarlo a una sucursal
ALTER TABLE trabajador ADD COLUMN sucursal_id INT REFERENCES sucursal(id);

-- 3. Mejorar remuneracion para manejar periodos y sucursales
ALTER TABLE remuneracion ADD COLUMN mes INT CHECK (mes BETWEEN 1 AND 12);
ALTER TABLE remuneracion ADD COLUMN anio INT;
ALTER TABLE remuneracion ADD COLUMN horas_extra_monto DECIMAL(10,2) DEFAULT 0;

-- 4. Constraint para no duplicar pagos en el mismo mes
ALTER TABLE remuneracion ADD CONSTRAINT pago_unico_periodo UNIQUE(dni_trabajador, mes, anio);
-- 4. Constraint para no duplicar pagos en el mismo
--********************************************************************************************--
--||||||||||||||||||||||||||||||||||||||Triggers |||||||||||||||||||||||||||||||||||||||||||||--
--********************************************************************************************--
-- Trigger para generar código automático: DNI + Año Ingreso
CREATE OR REPLACE FUNCTION funcion_generar_codigo()
RETURNS TRIGGER AS $$
BEGIN
    NEW.codigo := NEW.dni || '-' || TO_CHAR(NEW.fecha_ingreso, 'YYYY');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_generar_codigo
BEFORE INSERT ON trabajador
FOR EACH ROW EXECUTE FUNCTION funcion_generar_codigo();

-- Validar que el sueldo no sea ridículamente bajo o negativo
CREATE OR REPLACE FUNCTION fn_validar_sueldo() RETURNS TRIGGER AS $$
BEGIN
    IF NEW.sueldo_base < 1025 THEN -- Sueldo mínimo vital en Perú
        RAISE EXCEPTION 'El sueldo base no puede ser menor al mínimo vital';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tg_validar_sueldo
BEFORE INSERT OR UPDATE ON remuneracion
FOR EACH ROW EXECUTE FUNCTION fn_validar_sueldo();

CREATE TRIGGER tg_evitar_duplicado_real
BEFORE INSERT ON trabajador
FOR EACH ROW EXECUTE FUNCTION fn_evitar_duplicado_real();

CREATE OR REPLACE FUNCTION fn_evitar_duplicado_real() RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM trabajador WHERE dni = NEW.dni) THEN
        RAISE EXCEPTION 'Error: El trabajador con DNI % ya está registrado en el sistema central.', NEW.dni;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
--********************************************************************************************--
--|||||||||||||||||||||||||||||||||||Procedimientos ||||||||||||||||||||||||||||||||||||||||||--
--********************************************************************************************--
--- PROCEDIMIENTO PARA INSERTAR REMUNERACIÓN ---

CREATE OR REPLACE PROCEDURE sp_registrar_planilla(
    p_dni CHAR(8),
    p_sueldo_base DECIMAL,
    p_asig_fam DECIMAL,
    p_afp_id INT
)
LANGUAGE plpgsql AS $$
DECLARE
    v_comision DECIMAL;
    v_dcto_afp DECIMAL;
    v_neto DECIMAL;
BEGIN
    -- Obtener la comisión de la AFP
    SELECT comision INTO v_comision FROM afp WHERE codigo = p_afp_id;
    
    v_dcto_afp := p_sueldo_base * (v_comision / 100);
    v_neto := (p_sueldo_base + p_asig_fam) - v_dcto_afp;

    INSERT INTO remuneracion (dni_trabajador, sueldo_base, asig_familiar, dcto_afp, sueldo_neto)
    VALUES (p_dni, p_sueldo_base, p_asig_fam, v_dcto_afp, v_neto);
END;
$$;

CREATE OR REPLACE FUNCTION fn_auditoria_planillas() RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO logs_auditoria (tabla_afectada, operacion, dato_anterior, dato_nuevo)
    VALUES (TG_TABLE_NAME, TG_OP, to_jsonb(OLD), to_jsonb(NEW));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Aplicar a la tabla de remuneraciones
CREATE TRIGGER tg_audit_sueldos
AFTER UPDATE OR DELETE ON remuneracion
FOR EACH ROW EXECUTE FUNCTION fn_auditoria_planillas();

--********************************************************************************************--
--||||||||||||||||||||||||||||||||||||||| Vistas |||||||||||||||||||||||||||||||||||||||||||||--
--********************************************************************************************--
CREATE VIEW vista_empleados_publica AS
SELECT 
    codigo, 
    nombre, 
    apellido_p, 
    cargo,
    '********'::text as sueldo_confidencial
FROM trabajador;

-- Solo el rol admin puede ver la tabla real
REVOKE ALL ON remuneracion FROM PUBLIC;
GRANT SELECT ON remuneracion TO admin, RRHH;
--********************************************************************************************--
--||||||||||||||||||||||||||||||||||| Transacciones ||||||||||||||||||||||||||||||||||||||||||--
--********************************************************************************************--
--Consultas
-- 1. Ver todos los empleados (con sucursal y AFP)
BEGIN;
SELECT t.*, s.nombre as sucursal, a.nombre as afp 
FROM trabajador t 
JOIN sucursal s ON t.sucursal_id = s.id
JOIN afp a ON t.afp_id = a.codigo;
COMMIT;

-- 4. Ver solo 1 empleado (por DNI)
BEGIN;
SELECT * FROM trabajador WHERE dni = '71234567';
COMMIT;

-- 5. Ver empleados por rango de fecha de ingreso
BEGIN;
SELECT * FROM trabajador 
WHERE fecha_ingreso BETWEEN '2024-01-01' AND '2025-12-31';
COMMIT;

-- 6. Ver empleados por tipo de trabajo
BEGIN;
SELECT * FROM trabajador WHERE tipo_trabajo = 'Remoto';
COMMIT;

-- 7. Ver empleados por cargo
BEGIN;
SELECT * FROM trabajador WHERE cargo = 'Vendedor';
COMMIT;

-- 8. Ordenamientos
BEGIN;
SELECT * FROM trabajador ORDER BY codigo ASC;
COMMIT;

BEGIN;
SELECT * FROM trabajador ORDER BY nombre ASC;
COMMIT;

BEGIN;
SELECT * FROM trabajador ORDER BY apellido_p ASC;
COMMIT;

-- 9 y 10. Por tipo de previsión (AFP u ONP)
BEGIN;
SELECT t.* FROM trabajador t JOIN afp a ON t.afp_id = a.codigo WHERE a.tipo = 'AFP';
COMMIT;

BEGIN;
SELECT t.* FROM trabajador t JOIN afp a ON t.afp_id = a.codigo WHERE a.tipo = 'ONP';
COMMIT;

-- 11. Ordenados por sueldo neto (Mayor a menor)
BEGIN;
SELECT t.nombre, t.apellido_p, r.sueldo_neto 
FROM trabajador t
JOIN remuneracion r ON t.dni = r.dni_trabajador
ORDER BY r.sueldo_neto DESC;
COMMIT;
--CRUD
CREATE OR REPLACE PROCEDURE sp_crear_trabajador_completo(
    p_dni CHAR(8),
    p_nombre VARCHAR,
    p_ap_p VARCHAR,
    p_ap_m VARCHAR,
    p_cargo VARCHAR,
    p_tipo_trabajo VARCHAR,
    p_afp_id INT, -- Puede ser NULL
    p_sueldo_base DECIMAL,
    p_asig_fam DECIMAL,
    p_sucursal_id INT
)
LANGUAGE plpgsql AS $$
BEGIN
    -- La transacción inicia automáticamente con el CALL del procedimiento
    
    -- 1. Insertar en tabla Trabajador
    INSERT INTO trabajador (dni, nombre, apellido_p, apellido_m, cargo, tipo_trabajo, afp_id, sucursal_id)
    VALUES (p_dni, p_nombre, p_ap_p, p_ap_m, p_cargo, p_tipo_trabajo, p_afp_id, p_sucursal_id);

    -- 2. Insertar en tabla Remuneración (usando la lógica de cálculo básica)
    -- El dcto_afp se calcula si hay AFP, sino es 0
    INSERT INTO remuneracion (dni_trabajador, sueldo_base, asig_familiar, dcto_afp, sueldo_neto)
    VALUES (
        p_dni, 
        p_sueldo_base, 
        p_asig_fam, 
        (p_sueldo_base * (SELECT COALESCE(comision, 0) / 100 FROM afp WHERE codigo = p_afp_id)),
        (p_sueldo_base + p_asig_fam) - (p_sueldo_base * (SELECT COALESCE(comision, 0) / 100 FROM afp WHERE codigo = p_afp_id))
    );

    -- Si algo falla aquí, se hace un ROLLBACK automático. 
    -- Si todo sale bien, se hace COMMIT al terminar.
END;
$$;

CREATE OR REPLACE PROCEDURE sp_editar_trabajador(
    p_id_busqueda VARCHAR, -- Puede ser el DNI o el Código autogenerado
    p_nuevo_cargo VARCHAR,
    p_nuevo_tipo VARCHAR,
    p_nueva_sucursal INT
)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE trabajador 
    SET cargo = p_nuevo_cargo, 
        tipo_trabajo = p_nuevo_tipo,
        sucursal_id = p_nueva_sucursal
    WHERE dni = p_id_busqueda OR codigo = p_id_busqueda;
    
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No se encontró al trabajador con el ID: %', p_id_busqueda;
    END IF;
END;
$$;

CREATE OR REPLACE PROCEDURE sp_eliminar_trabajador(
    p_id_busqueda VARCHAR
)
LANGUAGE plpgsql AS $$
BEGIN
    DELETE FROM trabajador 
    WHERE dni = p_id_busqueda OR codigo = p_id_busqueda;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'No se pudo eliminar: ID % inexistente', p_id_busqueda;
    END IF;
END;
$$;


--********************************************************************************************--
--||||||||||||||||||||||||||||||||||||||Seccion 5|||||||||||||||||||||||||||||||||||||||||||||--
--********************************************************************************************--
-- Extension para encriptar contraseñas
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Tabla de Usuarios con contraseñas hasheadas
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    rol VARCHAR(20) CHECK (rol IN ('admin', 'RRHH', 'empleado')),
    dni_asociado CHAR(8) REFERENCES trabajador(dni)
);

CREATE TABLE logs_auditoria (
    id SERIAL PRIMARY KEY,
    tabla_afectada VARCHAR(50),
    operacion TEXT, -- INSERT, UPDATE, DELETE
    usuario_db VARCHAR(50) DEFAULT current_user,
    fecha_cambio TIMESTAMP DEFAULT NOW(),
    dato_anterior JSONB,
    dato_nuevo JSONB
);
INSERT INTO trabajador (dni, nombre, apellido_p, apellido_m, fecha_ingreso, cargo, tipo_trabajo, afp_id, sucursal_id) 
VALUES (
    '72569231', 
    'Marcelo', 
    'Ramos', 
    'Aro', 
    CURRENT_DATE, 
    'Administrador del Sistema', 
    'Presencial', 
    1,  -- AFP Integra
    1   -- Sede Central
);

-- Insertar trabajador para tamara (admin)
INSERT INTO trabajador (dni, nombre, apellido_p, apellido_m, fecha_ingreso, cargo, tipo_trabajo, afp_id, sucursal_id) 
VALUES (
    '20232453', 
    'Tamara', 
    'Martínez', 
    'Bellido', 
    CURRENT_DATE, 
    'Administradora del Sistema', 
    'Hibrido', 
    2,  -- AFP Prima
    1   -- Sede Central
);

-- Insertar trabajador para regy (admin)
INSERT INTO trabajador (dni, nombre, apellido_p, apellido_m, fecha_ingreso, cargo, tipo_trabajo, afp_id, sucursal_id) 
VALUES (
    '20222061', 
    'Regy', 
    'Sarmiento', 
    'Cari', 
    CURRENT_DATE, 
    'Administrador del Sistema', 
    'Remoto', 
    3,  -- AFP Profuturo
    1   -- Sede Central
);
INSERT INTO usuarios (username, password_hash, rol, dni_asociado) 
VALUES (
    'marcelo',
    crypt('nigga123', gen_salt('bf')),
    'admin',
    '72569231'
);
INSERT INTO usuarios (username, password_hash, rol, dni_asociado) 
VALUES (
    'tamara',
    crypt('tamara.martinez', gen_salt('bf')),
    'admin',
    '20232453'
);
INSERT INTO usuarios (username, password_hash, rol, dni_asociado) 
VALUES (
    'regy',
    crypt('regy.sarmiento', gen_salt('bf')),
    'admin',
    '20222061'
);

SELECT * FROM usuarios;
--********************************************************************************************--
--|||||||||||||||||||||||||||||| Procedimientos para REPORTES |||||||||||||||||||||||||||||||||--
--********************************************************************************************--

-- 1. Procedimiento para listar sucursales (reemplaza query directo)
CREATE OR REPLACE FUNCTION fn_listar_sucursales()
RETURNS TABLE(
    id INT,
    nombre VARCHAR,
    ciudad VARCHAR
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT s.id, s.nombre, s.ciudad
    FROM sucursal s
    ORDER BY s.nombre ASC;
END;
$$;

-- 2. Procedimiento para obtener AFPs
CREATE OR REPLACE FUNCTION fn_obtener_afps()
RETURNS TABLE(
    codigo INT,
    nombre VARCHAR,
    tipo VARCHAR
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT a.codigo, a.nombre, a.tipo
    FROM afp a;
END;
$$;

-- 3. Procedimiento para reporte por sucursal
CREATE OR REPLACE FUNCTION fn_reporte_por_sucursal()
RETURNS TABLE(
    ciudad VARCHAR,
    sucursal VARCHAR,
    total_empleados BIGINT,
    costo_total_planilla NUMERIC
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.ciudad,
        s.nombre AS sucursal,
        COUNT(t.dni) AS total_empleados,
        COALESCE(SUM(r.sueldo_neto), 0) AS costo_total_planilla
    FROM sucursal s
    LEFT JOIN trabajador t ON s.id = t.sucursal_id
    LEFT JOIN remuneracion r ON t.dni = r.dni_trabajador
    GROUP BY s.ciudad, s.nombre
    ORDER BY costo_total_planilla DESC;
END;
$$;

-- 4. Procedimiento para ranking top 3 por sucursal
CREATE OR REPLACE FUNCTION fn_ranking_top3_por_sucursal()
RETURNS TABLE(
    nombre VARCHAR,
    apellido_p VARCHAR,
    sucursal VARCHAR,
    sueldo_neto NUMERIC,
    ranking BIGINT
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT * FROM (
        SELECT 
            t.nombre, 
            t.apellido_p, 
            s.nombre as sucursal,
            r.sueldo_neto,
            RANK() OVER (PARTITION BY t.sucursal_id ORDER BY r.sueldo_neto DESC) as ranking
        FROM trabajador t
        JOIN remuneracion r ON t.dni = r.dni_trabajador
        JOIN sucursal s ON t.sucursal_id = s.id
    ) as sub
    WHERE ranking <= 3
    ORDER BY sucursal, ranking;
END;
$$;

-- 5. Procedimiento para listar todos los trabajadores con sus datos
CREATE OR REPLACE FUNCTION fn_listar_todos_trabajadores()
RETURNS TABLE(
    dni CHAR(8),
    codigo VARCHAR,
    nombre VARCHAR,
    apellido_p VARCHAR,
    cargo VARCHAR,
    sucursal VARCHAR,
    afp VARCHAR
) LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.dni,
        t.codigo,
        t.nombre,
        t.apellido_p,
        t.cargo,
        s.nombre as sucursal,
        a.nombre as afp
    FROM trabajador t 
    JOIN sucursal s ON t.sucursal_id = s.id
    JOIN afp a ON t.afp_id = a.codigo
    ORDER BY t.apellido_p ASC;
END;
$$;

-- 6. Función para buscar trabajador por DNI o código (para operaciones CRUD)
CREATE OR REPLACE FUNCTION fn_buscar_trabajador(p_identificador VARCHAR)
RETURNS TABLE(
    dni CHAR(8),
    codigo VARCHAR,
    nombre VARCHAR,
    apellido_p VARCHAR,
    apellido_m VARCHAR,
    cargo VARCHAR,
    tipo_trabajo VARCHAR,
    sucursal_id INT,
    sucursal_nombre VARCHAR,
    afp_id INT,
    afp_nombre VARCHAR
) LANGUAGE plpgsQL AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.dni,
        t.codigo,
        t.nombre,
        t.apellido_p,
        t.apellido_m,
        t.cargo,
        t.tipo_trabajo,
        t.sucursal_id,
        s.nombre as sucursal_nombre,
        t.afp_id,
        a.nombre as afp_nombre
    FROM trabajador t
    LEFT JOIN sucursal s ON t.sucursal_id = s.id
    LEFT JOIN afp a ON t.afp_id = a.codigo
    WHERE t.dni = p_identificador OR t.codigo = p_identificador;
END;
$$;

GRANT ALL PRIVILEGES ON TABLE usuarios TO admin;
GRANT SELECT ON TABLE usuarios TO rrhh;
GRANT SELECT ON TABLE usuarios TO empleado;

-- También dar permisos sobre la secuencia (si aplica)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO admin, rrhh, empleado;
GRANT EXECUTE ON FUNCTION fn_listar_todos_trabajadores() TO admin, RRHH, empleado;
GRANT SELECT ON trabajador, sucursal, afp TO admin, RRHH, empleado;

CREATE INDEX idx_trabajador_dni ON trabajador(dni);
CREATE INDEX idx_trabajador_sucursal ON trabajador(sucursal_id);
CREATE INDEX idx_remuneracion_periodo ON remuneracion(anio, mes);