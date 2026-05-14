# controlador/sucursalDAO.py
from util.conexionDB import ConexionDB
from modelo import Sucursal

class SucursalDAO:
    def __init__(self, conexion: ConexionDB):
        self.conexion = conexion

    def listar_todas(self):
        query = "SELECT id, nombre, ciudad FROM sucursal ORDER BY id"
        resultados = self.conexion.ejecutar_query(query, fetchall=True)
        return [Sucursal(r['id'], r['nombre'], r['ciudad']) for r in resultados]