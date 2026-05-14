# controlador/trabajadorDAO.py
from util.conexionDB import ConexionDB
from modelo import Trabajador

class TrabajadorDAO:
    def __init__(self, conexion: ConexionDB):
        self.conexion = conexion

    def crear_completo(self, dni, nombre, apellido_p, apellido_m, cargo, tipo_trabajo,
                       afp_id, sueldo_base, asig_familiar, sucursal_id):
        """Usa el procedimiento sp_crear_trabajador_completo"""
        query = """
            CALL sp_crear_trabajador_completo(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        self.conexion.ejecutar_query(query, (dni, nombre, apellido_p, apellido_m, cargo,
                                             tipo_trabajo, afp_id, sueldo_base,
                                             asig_familiar, sucursal_id), commit=True)

    def editar(self, identificador, nuevo_cargo, nuevo_tipo, nueva_sucursal_id):
        """Usa sp_editar_trabajador (identificador puede ser dni o código)"""
        query = "CALL sp_editar_trabajador(%s, %s, %s, %s)"
        self.conexion.ejecutar_query(query, (identificador, nuevo_cargo, nuevo_tipo, nueva_sucursal_id), commit=True)

    def eliminar(self, identificador):
        """Usa sp_eliminar_trabajador"""
        query = "CALL sp_eliminar_trabajador(%s)"
        self.conexion.ejecutar_query(query, (identificador,), commit=True)

    def buscar(self, identificador):
        """Usa fn_buscar_trabajador"""
        query = "SELECT * FROM fn_buscar_trabajador(%s)"
        resultado = self.conexion.ejecutar_query(query, (identificador,), fetchone=True)
        return resultado

    def listar_todos(self):
        query = """
            SELECT dni, codigo, nombre, apellido_p, apellido_m, fecha_ingreso,
                   cargo, tipo_trabajo, afp_id, sucursal_id
            FROM trabajador
            ORDER BY apellido_p, apellido_m
        """
        resultados = self.conexion.ejecutar_query(query, fetchall=True)
        return [Trabajador(**r) for r in resultados]