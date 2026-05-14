# controlador/planillaDAO.py
from util.conexionDB import ConexionDB
from modelo import Planilla

class PlanillaDAO:
    def __init__(self, conexion: ConexionDB):
        self.conexion = conexion

    def listar_detalle_pagos(self):
        """Usa la función fn_listar_detalle_pagos()"""
        query = "SELECT * FROM fn_listar_detalle_pagos()"
        return self.conexion.ejecutar_query(query, fetchall=True)

    def actualizar_sueldo_base(self, dni, nuevo_sueldo):
        """Usa sp_actualizar_sueldo_base"""
        query = "CALL sp_actualizar_sueldo_base(%s, %s)"
        self.conexion.ejecutar_query(query, (dni, nuevo_sueldo), commit=True)

    def obtener_remuneracion_actual(self, dni, mes, anio):
        query = """
            SELECT codigo, dni_trabajador, sueldo_base, asig_familiar,
                   dcto_afp, aportaciones_id, sueldo_neto, mes, anio, horas_extra_monto
            FROM remuneracion
            WHERE dni_trabajador = %s AND mes = %s AND anio = %s
        """
        res = self.conexion.ejecutar_query(query, (dni, mes, anio), fetchone=True)
        if res:
            return Planilla(**res)
        return None