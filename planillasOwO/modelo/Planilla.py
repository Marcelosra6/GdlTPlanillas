from modelo.DbConfig import DBConfigMod

class PlanillaMod(DBConfigMod):
    def __init__(self, rol="admin"):
        super().__init__(rol)
        
    def registrar_pago(self, dni, sueldo_base, asig_familiar, afp_id, mes, anio):
        """
        Registra un pago de planilla
        CORREGIDO: Ahora incluye mes y año
        """
        # Validaciones básicas
        if sueldo_base < 1025:
            raise ValueError("El sueldo base no puede ser menor al mínimo vital (S/ 1025)")
        
        if mes < 1 or mes > 12:
            raise ValueError("El mes debe estar entre 1 y 12")
        
        if anio < 2000 or anio > 2100:
            raise ValueError("Año inválido")
        
        # NOTA: Tu procedimiento almacenado sp_registrar_planilla necesita ser actualizado
        # para aceptar mes y año. Por ahora, usamos una consulta INSERT directa
        # como alternativa mientras actualizas el procedimiento.
        """HAGAN ESO AMIGUITOS"""
        # Opción 1: Usar el procedimiento almacenado (si ya lo actualizaste)
        # params = (dni, sueldo_base, asig_familiar, afp_id, mes, anio)
        # return self.call_procedure("sp_registrar_planilla", params)
        
        # Opción 2: Insertar directamente (alternativa)
        query = """
            INSERT INTO remuneracion (dni_trabajador, sueldo_base, asig_familiar, dcto_afp, sueldo_neto, mes, anio)
            VALUES (%s, %s, %s, 
                    (SELECT comision FROM afp WHERE codigo = %s) * %s / 100,
                    (%s + %s) - ((SELECT comision FROM afp WHERE codigo = %s) * %s / 100),
                    %s, %s)
            RETURNING codigo;
        """
        
        params = (dni, sueldo_base, asig_familiar, afp_id, sueldo_base,
                 sueldo_base, asig_familiar, afp_id, sueldo_base, mes, anio)
        
        try:
            resultado = self.execute_query(query, params)
            return resultado is not None and len(resultado) > 0
        except Exception as e:
            print(f"Error al registrar pago: {e}")
            raise

    def reporte_por_sucursal(self):
        """Obtiene reporte de costos por sucursal"""
        try:
            query = "SELECT * FROM fn_reporte_por_sucursal();"
            return self.execute_query(query)
        except Exception as e:
            print(f"Error en reporte_por_sucursal: {e}")
            return []
    
    def ver_ranking_top3(self):
        """Obtiene ranking top 3 por sucursal"""
        try:
            query = "SELECT * FROM fn_ranking_top3_por_sucursal();"
            return self.execute_query(query)
        except Exception as e:
            print(f"Error en ver_ranking_top3: {e}")
            return []
    
    def obtener_planilla_por_periodo(self, mes, anio):
        """Obtiene todas las planillas de un período específico"""
        try:
            query = """
                SELECT r.*, t.nombre, t.apellido_p, t.cargo, s.nombre as sucursal
                FROM remuneracion r
                JOIN trabajador t ON r.dni_trabajador = t.dni
                LEFT JOIN sucursal s ON t.sucursal_id = s.id
                WHERE r.mes = %s AND r.anio = %s
                ORDER BY r.sueldo_neto DESC;
            """
            return self.execute_query(query, (mes, anio))
        except Exception as e:
            print(f"Error en obtener_planilla_por_periodo: {e}")
            return []